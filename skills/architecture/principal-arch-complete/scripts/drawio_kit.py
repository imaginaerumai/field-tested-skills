#!/usr/bin/env python3
"""Reusable builder for the design-diagram style: writes uncompressed diagrams.net XML that
scripts/export_drawio.py accepts, and lints geometry before anything is written.

Usage (from a per-diagram build script):

    import sys; sys.path.insert(0, '<skill dir>/scripts')
    from drawio_kit import Page, write
    p = Page('c1', 'C1 · System context', 'Title', 'Subtitle · date')
    p.boundary('sys', 'My system', 300, 140, 900, 800)
    p.node('api', 340, 210, 300, 190, 'API', 'Node.js', 'app', tag='WI-01', fill='#EDF3FB')
    p.node('db', 760, 210, 300, 190, 'Database', 'PostgreSQL', 'database', dashed=True)
    p.edge('e1', 'api', 'db', [(640, 305), (760, 305)], 'Reads, writes', (700, 305))
    p.footer('Note line 1\nNote line 2', 'Legend: ...')
    write([p], 'out/architecture.drawio')   # exits non-zero and prints every lint error

Coordinates are absolute page pixels (canvas 1800 x 1100). Edge points include both endpoints,
which must lie on the source/target outline; segments must be orthogonal. Labels are separate
text cells centred at `at`; multi-line labels use '\n'. Icons are names from assets/icons.
"""
import html
import sys
from pathlib import Path
from urllib.parse import quote

ICONS = Path(__file__).resolve().parent.parent / 'assets' / 'icons'
TAG = '#6554C0'


def icon(name):
    return 'data:image/svg+xml,' + quote((ICONS / f'{name}.svg').read_text(), safe='')


class Page:
    def __init__(self, pid, name, title, subtitle):
        self.pid, self.name = pid, name
        self.cells, self.nodes, self.bounds, self.edges, self.labels = [], {}, [], [], []
        self.text('title', title, 55, 25, 1690, 45, size=28, bold=True)
        self.text('subtitle', subtitle, 55, 65, 1690, 35, size=15, color='#555555')

    def cell(self, xml):
        self.cells.append(xml)

    def text(self, cid, value, x, y, w, h, size=15, bold=False, color='#222222', align='center', parent='1', fill=None):
        style = f'text;html=1;align={align};verticalAlign=middle;fontFamily=Arial;fontSize={size};fontColor={color};'
        if bold:
            style += 'fontStyle=1;'
        if fill:
            style += f'fillColor={fill};strokeColor=none;'
        self.cell(f'<mxCell id="{cid}" value="{html.escape(value)}" style="{style}" vertex="1" parent="{parent}">'
                  f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def boundary(self, cid, title, x, y, w, h, fill='#E0ECFA', dashed=False):
        style = (f'rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=#7D8792;strokeWidth=1;'
                 'verticalAlign=top;align=left;spacing=20;fontSize=20;fontStyle=1;fontFamily=Arial;')
        if dashed:
            style += 'dashed=1;'
        self.cell(f'<mxCell id="{cid}" value="{html.escape(title)}" style="{style}" vertex="1" parent="1">'
                  f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.bounds.append((cid, x, y, w, h, len(title)))

    def node(self, cid, x, y, w, h, label, desc='', ic=None, tag=None, fill='#FFFFFF', dashed=False, lsize=20, isize=80):
        style = f'rounded=1;arcSize=4;fillColor={fill};strokeColor=#7D96BD;'
        if dashed:
            style += 'dashed=1;'
        self.cell(f'<mxCell id="{cid}-background" value="" style="{style}" vertex="1" parent="1">'
                  f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.cell(f'<mxCell id="{cid}" value="" style="group;" vertex="1" parent="1">'
                  f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        isz = isize if ic else 0
        total = isz + (6 if ic else 0) + lsize + 8 + (24 if desc else 0) + (22 if tag else 0)
        cy = (h - total) / 2
        if total > h - 10:
            raise ValueError(f'{cid}: content {total} does not fit height {h}')
        if ic:
            self.cell(f'<mxCell id="{cid}-icon" value="" style="shape=image;image={icon(ic)};" vertex="1" parent="{cid}">'
                      f'<mxGeometry x="{(w - isz) / 2:g}" y="{cy:g}" width="{isz}" height="{isz}" as="geometry"/></mxCell>')
            cy += isz + 6
        self.text(f'{cid}-label', label, 0, cy, w, lsize + 8, size=lsize, bold=True, parent=cid)
        self.check_width(cid, label, lsize * 0.6, w)
        cy += lsize + 8
        if desc:
            self.text(f'{cid}-desc', desc, 0, cy, w, 24, size=16, color='#444444', parent=cid)
            self.check_width(cid, desc, 16 * 0.52, w)
            cy += 24
        if tag:
            self.text(f'{cid}-tag', tag, 0, cy, w, 22, size=15, bold=True, color=TAG, parent=cid)
        self.nodes[cid] = (x, y, w, h)

    @staticmethod
    def check_width(cid, s, per_char, w):
        if len(s) * per_char > w - 12:
            raise ValueError(f'{cid}: text too wide for {w}px: {s!r}')

    def edge(self, cid, src, tgt, pts, label=None, at=None, dashed=False, lw=None):
        sx, sy, sw, sh = self.nodes[src]
        tx, ty, tw, th = self.nodes[tgt]
        (ex, ey), (nx, ny) = pts[0], pts[-1]
        for (px, py, rx, ry, rw, rh, n) in ((ex, ey, sx, sy, sw, sh, src), (nx, ny, tx, ty, tw, th, tgt)):
            on_v = px in (rx, rx + rw) and ry <= py <= ry + rh
            on_h = py in (ry, ry + rh) and rx <= px <= rx + rw
            if not (on_v or on_h):
                raise ValueError(f'{cid}: endpoint {(px, py)} not on outline of {n}')
        for a, b in zip(pts, pts[1:]):
            if a[0] != b[0] and a[1] != b[1]:
                raise ValueError(f'{cid}: non-orthogonal segment {a}->{b}')
        style = (f'exitX={(ex - sx) / sw:.4f};exitY={(ey - sy) / sh:.4f};exitPerimeter=0;'
                 f'entryX={(nx - tx) / tw:.4f};entryY={(ny - ty) / th:.4f};entryPerimeter=0;'
                 'edgeStyle=none;rounded=0;html=1;endArrow=classic;endFill=1;strokeColor=#555555;strokeWidth=1;')
        if dashed:
            style += 'dashed=1;dashPattern=6 4;'
        mids = ''.join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in pts[1:-1])
        self.cell(f'<mxCell id="{cid}" value="" edge="1" parent="1" source="{src}" target="{tgt}" style="{style}">'
                  f'<mxGeometry relative="1" as="geometry"><Array as="points">{mids}</Array></mxGeometry></mxCell>')
        self.edges.append((cid, src, tgt, pts))
        if label:
            lines = label.split('\n')
            w = lw or round(max(len(s) for s in lines) * 7.6 + 14)
            h = 22 * len(lines) + 2
            x, y = at[0] - w / 2, at[1] - h / 2
            self.text(f'{cid}-label', '<br>'.join(lines), x, y, w, h, fill='#FFFFFF')
            self.labels.append((cid, x, y, w, h))

    def footer(self, note, legend):
        lines = note.split('\n')
        for s, size in [(x, 16) for x in lines] + [(legend, 15)]:
            if len(s) * size * 0.49 > 1690:
                raise ValueError(f'{self.pid}: footer line too long, split with \\n: {s[:60]}...')
        self.text('note', '<br>'.join(lines), 55, 1000 - 10 * len(lines), 1690, 22 * len(lines) + 4, size=16, color='#555555', align='left')
        self.text('legend', legend, 55, 1050, 1690, 30, size=15, color='#666666', align='left')

    # ---- lint -------------------------------------------------------------
    def lint(self):
        errs = []

        def overlap(a, b):
            return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

        def seg_hits_rect(a, b, r, pad=0):
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            rx, ry, rw, rh = r[0] - pad, r[1] - pad, r[2] + 2 * pad, r[3] + 2 * pad
            return x0 < rx + rw and rx < x1 and y0 < ry + rh and ry < y1 if (x0 != x1 or y0 != y1) else False

        names = list(self.nodes)
        for i, n1 in enumerate(names):
            for n2 in names[i + 1:]:
                if overlap(self.nodes[n1], self.nodes[n2]):
                    errs.append(f'nodes overlap: {n1} {n2}')
        for cid, src, tgt, pts in self.edges:
            for n, r in self.nodes.items():
                if n in (src, tgt):
                    continue
                for a, b in zip(pts, pts[1:]):
                    if seg_hits_rect(a, b, r):
                        errs.append(f'{cid} passes through node {n}')
        for cid, x, y, w, h in self.labels:
            lab = (x, y, w, h)
            for n, r in self.nodes.items():
                if overlap(lab, r):
                    errs.append(f'label {cid} overlaps node {n}')
            for bid, bx, by, bw, bh, tl in self.bounds:
                for side in ((bx, by, 0.01, bh), (bx + bw, by, 0.01, bh), (bx, by, bw, 0.01), (bx, by + bh, bw, 0.01)):
                    if overlap(lab, side):
                        errs.append(f'label {cid} masks boundary {bid}')
                if overlap(lab, (bx + 20, by + 10, tl * 12 + 10, 40)):
                    errs.append(f'label {cid} covers title of {bid}')
            for eid, _, _, pts in self.edges:
                if eid == cid:
                    continue
                for a, b in zip(pts, pts[1:]):
                    if seg_hits_rect(a, b, lab):
                        errs.append(f'label {cid} masks edge {eid}')
            if x < 0 or y < 0 or x + w > 1800 or y + h > 1100:
                errs.append(f'label {cid} off page')
        for cid, _, _, pts in self.edges:
            for eid, _, _, pts2 in self.edges:
                if eid <= cid:
                    continue
                for a, b in zip(pts, pts[1:]):
                    for c, d in zip(pts2, pts2[1:]):
                        same_h = a[1] == b[1] == c[1] == d[1] and max(min(a[0], b[0]), min(c[0], d[0])) < min(max(a[0], b[0]), max(c[0], d[0]))
                        same_v = a[0] == b[0] == c[0] == d[0] and max(min(a[1], b[1]), min(c[1], d[1])) < min(max(a[1], b[1]), max(c[1], d[1]))
                        if same_h or same_v:
                            errs.append(f'edges share a corridor: {cid} {eid}')
        for bid, bx, by, bw, bh, _ in self.bounds:
            for n, r in self.nodes.items():
                inside = bx <= r[0] and r[0] + r[2] <= bx + bw and by <= r[1] and r[1] + r[3] <= by + bh
                if overlap(r, (bx, by, bw, bh)) and not inside:
                    errs.append(f'node {n} straddles boundary {bid}')
                if inside and r[1] < by + 55:
                    errs.append(f'node {n} under title strip of {bid}')
        return errs

    def xml(self):
        body = ''.join(self.cells)
        return (f'<diagram id="{self.pid}" name="{html.escape(self.name)}"><mxGraphModel dx="1800" dy="1100" grid="1" gridSize="10" '
                f'page="1" pageScale="1" pageWidth="1800" pageHeight="1100"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                f'{body}</root></mxGraphModel></diagram>')



def write(pages, path):
    errors = [f'{p.pid}: {e}' for p in pages for e in p.lint()]
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<mxfile host="drawio_kit.py" type="device">' + ''.join(p.xml() for p in pages) + '</mxfile>')
    print('lint ok; wrote', path)
