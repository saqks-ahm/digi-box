"""Small synchronous interface to KiCad's ngspice shared library (stdlib only).

API: https://ngspice.sourceforge.io/docs/ngspice-manual.pdf, chapter 15.
No schematic writes, background threads or global simulator settings.
"""
import ctypes as C
import ctypes.util
import os
import sys
from pathlib import Path


class Complex(C.Structure):
    _fields_ = [("real", C.c_double), ("imag", C.c_double)]


class Vector(C.Structure):
    _fields_ = [("name", C.c_char_p), ("type", C.c_int),
                ("flags", C.c_short), ("real", C.POINTER(C.c_double)),
                ("complex", C.POINTER(Complex)), ("length", C.c_int)]


class NgSpice:
    def __init__(self, library=None):
        if library is None:
            library = os.environ.get('DIGIBOX_NGSPICE_LIBRARY')
            if not library and os.name == 'nt':
                bundled = Path(sys.executable).with_name('ngspice.dll')
                library = str(bundled) if bundled.is_file() else C.util.find_library('ngspice')
            elif not library:
                library = C.util.find_library('ngspice')
        if not library:
            raise RuntimeError("No shared ngspice library found")
        self.library = str(library)
        if os.name == "nt":
            self._dll_dir = os.add_dll_directory(str(Path(library).parent))
        self.dll = C.CDLL(self.library)
        self.log = []
        self.exits = []
        self.run_diagnostics = []
        self.run_index = 0
        output_type = C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p)
        exit_type = C.CFUNCTYPE(C.c_int, C.c_int, C.c_bool, C.c_bool,
                               C.c_int, C.c_void_p)

        def output(message, ident, user):
            self.log.append(message.decode("utf-8", errors="replace"))
            return 0

        def controlled_exit(status, immediate, quit_exit, ident, user):
            self.exits.append(status)
            return 0

        self._output = output_type(output)
        self._exit = exit_type(controlled_exit)
        self.dll.ngSpice_Init.argtypes = [C.c_void_p] * 7
        self.dll.ngSpice_Init.restype = C.c_int
        self.dll.ngSpice_Command.argtypes = [C.c_char_p]
        self.dll.ngSpice_Command.restype = C.c_int
        self.dll.ngSpice_Circ.argtypes = [C.POINTER(C.c_char_p)]
        self.dll.ngSpice_Circ.restype = C.c_int
        self.dll.ngGet_Vec_Info.argtypes = [C.c_char_p]
        self.dll.ngGet_Vec_Info.restype = C.POINTER(Vector)
        # Use only the C API. Do not invoke KiCad or write its configuration.
        self.dll.ngSpice_Init(self._output, None, self._exit, None, None, None, None)
        self.command("version")
        self.version_log = list(self.log)

    def command(self, command):
        result = self.dll.ngSpice_Command(command.encode("utf-8"))
        if result or self.exits:
            raise RuntimeError("ngspice command failed: " + command + "\n" + "\n".join(self.log))

    def run(self, deck, analysis, vectors):
        self.run_index += 1
        self.command("destroy all")
        self.log.clear()
        lines = [line.encode("utf-8") for line in deck.splitlines()]
        array = (C.c_char_p * (len(lines) + 1))(*lines, None)
        if self.dll.ngSpice_Circ(array):
            raise RuntimeError("Circuit loading failed:\n" + "\n".join(self.log))
        self.command(analysis)
        messages = [line for line in self.log
                    if line.startswith("stderr") or "warning" in line.lower()
                    or "singular" in line.lower()]
        if messages:
            self.run_diagnostics.append({"run_index": self.run_index,
                                         "title": deck.splitlines()[0],
                                         "analysis": analysis, "messages": messages})
        result = {}
        for index, name in enumerate(vectors):
            # The C API looks up stored vectors; differential-voltage expressions
            # must be evaluated into a plot vector before querying them.
            lookup_name = name
            if name.startswith("v(") and "," in name and name.endswith(")"):
                lookup_name = f"measured_differential_{index}"
                positive, negative = [part.strip() for part in name[2:-1].split(",")]
                expression = (f"v({positive})" if negative == "0" else
                              f"-v({negative})" if positive == "0" else name)
                self.command(f"let {lookup_name} = {expression}")
            pointer = self.dll.ngGet_Vec_Info(lookup_name.encode("ascii"))
            if not pointer:
                raise RuntimeError("Missing vector " + name + "\n" + "\n".join(self.log))
            vector = pointer.contents
            if vector.complex:
                result[name] = [complex(vector.complex[i].real, vector.complex[i].imag)
                                for i in range(vector.length)]
            else:
                result[name] = [vector.real[i] for i in range(vector.length)]
        # ngspice can recover from an unsuccessful gmin/source-stepping attempt
        # using its next operating-point strategy. Keep these warnings in the
        # diagnostics; valid vectors and completed transient time are still
        # required. They are not a terminal analysis failure by themselves.
        recovered_attempts = ("Warning: Dynamic gmin stepping failed",
                              "Warning: True gmin stepping failed",
                              "Warning: source stepping failed")
        errors = [x for x in self.log if not any(w in x for w in recovered_attempts) and
                  (x.startswith("stderr Error") or
                  any(term in x.lower() for term in
                      ["failed", "timestep too small", "simulation aborted", "simulation(s) aborted"]))]
        if errors:
            raise RuntimeError("\n".join(errors))
        if analysis.lower().startswith("tran ") and "time" in result:
            import re
            target = analysis.split()[2]
            match = re.fullmatch(r"([\d.eE+-]+)([a-zA-Z]*)", target)
            if match:
                scale = {"":1,"s":1,"m":1e-3,"u":1e-6,"n":1e-9,"p":1e-12}
                expected = float(match[1]) * scale[match[2].lower()]
                if result["time"][-1] < expected * (1 - 1e-8):
                    raise RuntimeError(f"Transient stopped at {result['time'][-1]} s before {expected} s")
        return result


if __name__ == "__main__":
    simulator = NgSpice()
    data = simulator.run("API self-check\nV1 in 0 1\nR1 in out 1k\nR2 out 0 1k\n.end",
                         "op", ["v(out)", "i(v1)"])
    assert abs(data["v(out)"][0] - 0.5) < 1e-10
    print("\n".join(simulator.version_log))
    print("Shared-library check:", data)
