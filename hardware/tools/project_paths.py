"""Shared project paths and native KiCad CLI discovery; no CAD writes."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess

HARDWARE = Path(__file__).resolve().parents[1]
ROOT = HARDWARE.parent
CHECKS = HARDWARE / 'checks'
SCHEMATIC = HARDWARE / 'digi_box.kicad_sch'
PCB = HARDWARE / 'digi_box.kicad_pcb'
PROJECT = HARDWARE / 'digi_box.kicad_pro'


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def find_kicad_cli(explicit=None):
    candidates = [explicit, os.environ.get('KICAD_CLI'), shutil.which('kicad-cli'),
                  r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe',
                  '/mnt/c/Program Files/KiCad/10.0/bin/kicad-cli.exe']
    for item in candidates:
        if item and Path(item).is_file():
            return str(item)
    raise RuntimeError('KiCad CLI not found; set KICAD_CLI or pass --kicad-cli PATH')


def native_path(path, cli):
    path = Path(path).resolve()
    if os.name != 'nt' and str(cli).lower().endswith('.exe'):
        return subprocess.check_output(['wslpath', '-w', str(path)], text=True).strip()
    return str(path)
