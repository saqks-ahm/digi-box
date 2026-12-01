#!/usr/bin/env python3
"""Export the current schematic as one A4 landscape PDF and refresh its checks."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True
import tempfile

from project_paths import HARDWARE as BASE, find_kicad_cli, native_path as convert_native_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kicad-cli', help='Optional path to the KiCad CLI executable')
    args = parser.parse_args()
    try:
        cli = find_kicad_cli(args.kicad_cli)
    except RuntimeError as error:
        parser.error(str(error))

    schematic = BASE / 'digi_box.kicad_sch'
    source_hash = hashlib.sha256(schematic.read_bytes()).hexdigest()
    # Page size comes from the schematic; never silently export another format.
    if '(paper "A4")' not in schematic.read_text(encoding='utf-8'):
        parser.error('Set the schematic page to A4 landscape before exporting')
    checks = BASE / 'checks'
    checks.mkdir(exist_ok=True)

    def native_path(path):
        return convert_native_path(path, cli)

    def run(*command):
        subprocess.run([cli, *command], check=True)

    print("Exporting the schematic and A4 landscape PDF...", flush=True)
    src = native_path(schematic)
    run('sch', 'erc', '--format', 'json', '--severity-all', '--exit-code-violations',
        '-o', native_path(checks / 'erc.json'), src)
    run('sch', 'export', 'netlist', '--format', 'kicadxml',
        '-o', native_path(checks / 'netlist.xml'), src)
    # Review rendered text without keeping an extra exports folder or SVG copy.
    with tempfile.TemporaryDirectory(prefix='digibox-page-') as temporary:
        review = Path(temporary)
        run('sch', 'export', 'svg', '--black-and-white', '--draw-hop-over',
            '-o', native_path(review) + ('\\' if cli.lower().endswith('.exe') else os.sep), src)
        subprocess.run([sys.executable, str(BASE / 'tools/check_page_margins.py'),
                        str(review / 'digi_box.svg'), '--output',
                        str(checks / 'page_margins.json')], check=True)
    run('sch', 'export', 'pdf', '--black-and-white', '--exclude-pdf-property-popups',
        '--draw-hop-over', '-o', native_path(BASE / 'digi_box_schematic.pdf'), src)
    if hashlib.sha256(schematic.read_bytes()).hexdigest() != source_hash:
        raise RuntimeError('The schematic changed during export; save it and export again')
    outputs = [BASE / 'digi_box_schematic.pdf', checks / 'erc.json',
               checks / 'netlist.xml', checks / 'page_margins.json']
    receipt = {'source_of_truth': 'hardware/digi_box.kicad_sch',
               'schematic_sha256': source_hash,
               'schematic_modified_by_export': False,
               'outputs_sha256': {str(p.relative_to(BASE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in outputs}}
    (checks / 'export_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    subprocess.run([sys.executable, str(BASE / 'tools/check_schematic.py')], check=True)


if __name__ == '__main__':
    main()
