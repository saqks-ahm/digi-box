#!/usr/bin/env python3
"""Export native front/back copper pages into one A4 landscape PCB PDF.

Requires pypdfium2 for lossless page concatenation. No CAD or project writes.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import sys
sys.dont_write_bytecode = True
from project_paths import HARDWARE, CHECKS, PCB, PROJECT, SCHEMATIC, find_kicad_cli, native_path, sha256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kicad-cli')
    args = parser.parse_args()
    try:
        import pypdfium2 as pdf
    except ImportError:
        parser.error('Install hardware/tools/requirements.txt in this Python environment')
    cli = find_kicad_cli(args.kicad_cli)
    sources = {p.name: sha256(p) for p in [PCB, PROJECT, SCHEMATIC]}
    if '(paper "A4")' not in PCB.read_text(encoding='utf-8'):
        parser.error('The saved board must use A4 landscape')
    output = HARDWARE / 'digi_box_pcb_layout.pdf'
    with tempfile.TemporaryDirectory(prefix='digibox-pcb-') as temporary:
        combined = pdf.PdfDocument.new()
        for side, layers in [('front', 'F.Cu,F.SilkS,Edge.Cuts'),
                             ('back', 'B.Cu,B.SilkS,Edge.Cuts')]:
            target = Path(temporary) / (side+'.pdf')
            command = [cli, 'pcb', 'export', 'pdf', '--layers', layers,
                       '--mode-single', '--exclude-value', '--include-border-title',
                       '--no-property-popups', '--scale', '1.25']
            if side == 'back':
                command.append('--mirror')
            command += ['-o', native_path(target, cli), native_path(PCB, cli)]
            subprocess.run(command, check=True)
            source = pdf.PdfDocument(str(target))
            assert len(source) == 1
            w, h = source[0].get_size()
            assert abs(w*25.4/72-297) < .1 and abs(h*25.4/72-210) < .1
            combined.import_pages(source)
            source.close()
        assert len(combined) == 2
        combined.save(str(output))
        combined.close()
    assert sources == {p.name: sha256(p) for p in [PCB, PROJECT, SCHEMATIC]}, 'Export changed CAD'
    receipt = dict(source_sha256=sources, output='hardware/'+output.name,
                   output_sha256=sha256(output), pages=2, paper_mm=[297,210],
                   back_mirrored=True, native_CAD_modified=False)
    (CHECKS/'pcb_export_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('Exported '+str(output))


if __name__ == '__main__':
    main()
