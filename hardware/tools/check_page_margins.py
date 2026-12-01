#!/usr/bin/env python3
"""Check rendered KiCad text against the A4 landscape drawing frame."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SVG = '{http://www.w3.org/2000/svg}'
IDENTITY = [1, 0, 0, 1, 0, 0]
NUMBER = r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?'


def multiply(a, b):
    return [a[0]*b[0]+a[2]*b[1], a[1]*b[0]+a[3]*b[1],
            a[0]*b[2]+a[2]*b[3], a[1]*b[2]+a[3]*b[3],
            a[0]*b[4]+a[2]*b[5]+a[4], a[1]*b[4]+a[3]*b[5]+a[5]]


def transform(value):
    matrix = IDENTITY[:]
    for operation, args in re.findall(r'(\w+)\(([^)]+)\)', value):
        v = [float(x) for x in re.findall(NUMBER, args)]
        if operation == 'translate':
            local = [1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0]
        elif operation == 'scale':
            local = [v[0], 0, 0, v[-1], 0, 0]
        elif operation == 'rotate':
            radians = math.radians(v[0])
            c, s = math.cos(radians), math.sin(radians)
            x, y = v[1:] if len(v) > 1 else (0, 0)
            local = [c, s, -s, c, x-c*x+s*y, y-s*x-c*y]
        elif operation == 'matrix':
            local = v
        else:
            raise ValueError('Unsupported SVG transform: ' + operation)
        matrix = multiply(matrix, local)
    return matrix


def check(svg_path):
    rows = []

    def visit(node, matrix, stroke=0.1524):
        matrix = multiply(matrix, transform(node.get('transform', '')))
        width = re.search(r'(?:^|;)\s*stroke-width\s*:\s*(' + NUMBER + ')', node.get('style', ''))
        if width:
            stroke = float(width.group(1))
        if node.get('class') == 'stroked-text':
            text = node.findtext(SVG + 'desc', '')
            points = []
            for path in node.findall('.//' + SVG + 'path'):
                data = path.get('d', '')
                # KiCad stroke-font glyphs use absolute straight path segments.
                if re.sub(NUMBER, '', data).strip('MLZ ,\n\r\t'):
                    raise ValueError('Unsupported stroke-font path for: ' + text)
                numbers = [float(x) for x in re.findall(NUMBER, data)]
                if len(numbers) % 2:
                    raise ValueError('Incomplete stroke-font coordinate pair')
                for x, y in zip(numbers[::2], numbers[1::2]):
                    points.append((matrix[0]*x+matrix[2]*y+matrix[4],
                                   matrix[1]*x+matrix[3]*y+matrix[5]))
            if points:
                # Include stroke width, conservatively using at least 0.1524 mm.
                pad = max(stroke, 0.1524) / 2
                box = [min(x for x,y in points)-pad, min(y for x,y in points)-pad,
                       max(x for x,y in points)+pad, max(y for x,y in points)+pad]
                rows.append({'text': text, 'bbox_mm': [round(x, 4) for x in box]})
        for child in node:
            visit(child, matrix, stroke)

    visit(ET.parse(svg_path).getroot(), IDENTITY)
    if not rows:
        raise ValueError('No rendered KiCad text found; margin check cannot run')
    violations = []
    frame_labels = 0
    for row in rows:
        left, top, right, bottom = row['bbox_mm']
        # Drawing-sheet zone coordinates belong in the frame margin itself.
        zone = ((re.fullmatch('[1-6]', row['text']) and ((top+bottom)/2 < 12 or (top+bottom)/2 > 198))
                or (re.fullmatch('[A-D]', row['text']) and ((left+right)/2 < 12 or (left+right)/2 > 285)))
        if zone:
            frame_labels += 1
        elif left < 12 or top < 12 or right > 285 or bottom > 198:
            violations.append(row)
    return {'paper': 'A4 landscape, 297 x 210 mm', 'frame_mm': [12, 12, 285, 198],
            'evidence': 'Rendered KiCad SVG stroke-font geometry from the same schematic as the PDF',
            'text_groups_checked': len(rows), 'drawing_sheet_zone_labels_excluded': frame_labels,
            'violations': violations, 'passed': not violations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('svg', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.svg)
    schematic = Path(__file__).resolve().parents[1] / 'digi_box.kicad_sch'
    result['schematic_sha256'] = hashlib.sha256(schematic.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))
    if not result['passed']:
        raise SystemExit('Rendered text extends outside the drawing frame')


if __name__ == '__main__':
    main()
