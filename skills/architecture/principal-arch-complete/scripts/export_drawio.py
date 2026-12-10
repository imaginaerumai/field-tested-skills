#!/usr/bin/env python3
"""Export the skill's explicit-port diagrams.net XML subset to self-contained SVG.
No network. Reject unsupported/compressed files rather than silently losing content.
"""
import argparse
import base64
import html
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def plain(value):
    value = re.sub(r'<br\s*/?>', '\n', value, flags=re.I)
    return html.unescape(re.sub(r'<[^>]+>', '', value))


def export(source, output):
    root = ET.parse(source).getroot()
    if root.tag != 'mxfile':
        raise ValueError('Expected uncompressed mxfile XML.')
    output.mkdir(parents=True, exist_ok=True)
    for diagram in root.findall('diagram'):
        model = diagram.find('mxGraphModel')
        if model is None:
            raise ValueError('Compressed diagram: save as uncompressed XML first.')
        width, height = int(model.get('pageWidth', '1800')), int(model.get('pageHeight', '1100'))
        cells = model.findall('./root/mxCell')
        ids = {c.get('id'): c for c in cells}
        if len(ids) != len(cells):
            raise ValueError('Duplicate cell ID.')
        def style(cell):
            return dict(part.split('=', 1) for part in cell.get('style', '').split(';') if '=' in part)
        def geometry(cell):
            g = cell.find('mxGeometry')
            if g is None:
                raise ValueError('Missing geometry: ' + cell.get('id'))
            x, y, w, h = [float(g.get(k, '0')) for k in ('x', 'y', 'width', 'height')]
            parent = cell.get('parent')
            if parent not in (None, '0', '1'):
                if parent not in ids:
                    raise ValueError('Missing parent: ' + parent)
                px, py, _, _ = geometry(ids[parent]); x += px; y += py
            return x, y, w, h
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(diagram.get("name", "Architecture"))}">',
               '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#555"/></marker></defs>',
               '<rect width="100%" height="100%" fill="white"/>']
        # Draw vertex cells in their saved z-order, then connections, then labels/icons.
        backgrounds, content, edges = [], [], []
        for cell in cells:
            cid = cell.get('id'); s = style(cell)
            if s.get('shape') not in (None, 'image', 'rectangle'):
                raise ValueError('Unsupported native shape: ' + cid)
            if cell.get('edge') == '1':
                if cell.get('value'):
                    raise ValueError('Use independent absolute text cells for connector labels: ' + cid)
                if s.get('edgeStyle') != 'none':
                    raise ValueError('Only explicit routes supported: ' + cid)
                if cell.get('source') not in ids or cell.get('target') not in ids:
                    raise ValueError('Broken connector: ' + cid)
                def port(node, prefix):
                    x, y, w, h = geometry(node)
                    if prefix+'X' not in s or prefix+'Y' not in s:
                        raise ValueError('Explicit port missing: ' + cid)
                    u, v = float(s[prefix+'X']), float(s[prefix+'Y'])
                    if not (0 <= u <= 1 and 0 <= v <= 1):
                        raise ValueError('Port outside node: ' + cid)
                    return x+w*u, y+h*v
                points = [port(ids[cell.get('source')], 'exit')]
                points += [(float(p.get('x')), float(p.get('y'))) for p in cell.findall('./mxGeometry/Array/mxPoint')]
                points.append(port(ids[cell.get('target')], 'entry'))
                coords = ' '.join(f'{x:g},{y:g}' for x, y in points)
                dash = ' stroke-dasharray="6 4"' if s.get('dashed') == '1' else ''
                marker = ' marker-end="url(#arrow)"' if s.get('endArrow', 'none') != 'none' else ''
                edges.append(f'<polyline points="{coords}" fill="none" stroke="{s.get("strokeColor", "#555")}" stroke-width="1.4"{dash}{marker}/>')
                continue
            if cell.get('vertex') != '1' or cell.get('style', '').startswith('group;'):
                continue
            x, y, w, h = geometry(cell)
            if x < 0 or y < 0 or x+w > width or y+h > height:
                raise ValueError('Cell outside page: ' + cid)
            is_text = cell.get('style', '').startswith('text;')
            image = s.get('image')
            if image:
                if not image.startswith('data:image/svg+xml,'):
                    raise ValueError('Only embedded SVG icons supported: ' + cid)
                from urllib.parse import unquote
                raw = unquote(image.split(',', 1)[1]); ET.fromstring(raw)
                url = 'data:image/svg+xml;base64,' + base64.b64encode(raw.encode()).decode()
                content.append(f'<image href="{url}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>')
                continue
            fill, stroke = s.get('fillColor', 'none'), s.get('strokeColor', 'none')
            if fill != 'none' or stroke != 'none':
                radius = 24 if s.get('arcSize') == '8' else 5 if s.get('rounded') == '1' else 0
                dash = ' stroke-dasharray="7 5"' if s.get('dashed') == '1' else ''
                target = content if is_text else backgrounds
                target.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>')
            value = plain(cell.get('value', ''))
            if value:
                size = float(s.get('fontSize', '18')); bold = '700' if int(s.get('fontStyle', '0')) & 1 else '400'
                anchor = 'start' if s.get('align') == 'left' else 'middle'
                tx = x+float(s.get('spacing', '0'))+5 if anchor == 'start' else x+w/2
                ty = y+float(s.get('spacing', '0'))+size if s.get('verticalAlign') == 'top' else y+h/2+size*.35
                lines = value.splitlines()
                if s.get('verticalAlign') != 'top': ty -= (len(lines)-1)*size*.6
                for line in lines:
                    content.append(f'<text x="{tx:g}" y="{ty:g}" font-family="Arial, Helvetica, sans-serif" font-size="{size:g}" font-weight="{bold}" text-anchor="{anchor}" fill="{s.get("fontColor", "#222")}">{html.escape(line)}</text>'); ty += size*1.2
        svg += backgrounds + edges + content + ['</svg>']
        did = diagram.get('id', '')
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', did): raise ValueError('Unsafe diagram ID.')
        dest = output / f'{source.stem}-{did}.svg'; dest.write_text('\n'.join(svg))
        print(dest)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('drawio', type=Path); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); export(args.drawio, args.output)
