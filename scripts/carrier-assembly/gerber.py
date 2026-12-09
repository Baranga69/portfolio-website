"""Just enough RS-274X for Fusion/EAGLE exports: linear draws, flashes of
C, R and P apertures, and G36/G37 regions. Returns shapely geometry in mm."""
import math
import re

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity


def parse(path, regions=True, centrelines=False):
    text = open(path).read()
    fmt = re.search(r'%FSLAX(\d)(\d)Y(\d)(\d)\*%', text)
    dec = int(fmt.group(2))
    ap = {}
    for m in re.finditer(r'%ADD(\d+)([A-Z0-9]+),([^*]+)\*%', text):
        ap[int(m.group(1))] = (m.group(2), [float(v) for v in m.group(3).split('X')])
    shapes, lines = [], []
    x = y = 0.0
    cur = None
    region = None
    dark = True
    body = re.sub(r'%[^%]*%', lambda m: m.group(0) if m.group(0).startswith(('%LPD', '%LPC')) else '', text)
    for tok in re.findall(r'%LP[DC]\*%|[^*]+\*', body):
        tok = tok.strip().rstrip('*').strip('%').rstrip('*')
        if tok in ('LPD', 'LPC'):
            dark = tok == 'LPD'
            continue
        if tok == 'G36':
            region = []
            continue
        if tok == 'G37':
            if region and len(region) > 2 and regions:
                p = Polygon(region).buffer(0)
                shapes.append(p if dark else ('clear', p))
            region = None
            continue
        m = re.match(r'^D(\d+)$', tok)
        if m and int(m.group(1)) >= 10:
            cur = int(m.group(1))
            continue
        m = re.match(r'^(?:G0?1)?(?:X(-?\d+))?(?:Y(-?\d+))?D0?([123])$', tok)
        if not m:
            continue
        nx = int(m.group(1)) / 10 ** dec if m.group(1) else x
        ny = int(m.group(2)) / 10 ** dec if m.group(2) else y
        op = m.group(3)
        if region is not None:
            if op == '2':
                region = [(nx, ny)] if not region else region + [(nx, ny)]
            else:
                region.append((nx, ny))
        elif op == '1' and cur in ap:
            kind, p = ap[cur]
            w = p[0]
            if centrelines:
                lines.append(((x, y), (nx, ny), w))
            else:
                shapes.append(LineString([(x, y), (nx, ny)]).buffer(w / 2, 8) if (x, y) != (nx, ny) else Point(x, y).buffer(w / 2, 8))
        elif op == '3' and cur in ap:
            shapes.append(flash(ap[cur], nx, ny))
        x, y = nx, ny
    geom = unary_union([s for s in shapes if not isinstance(s, tuple)]) if shapes else None
    clears = [s[1] for s in shapes if isinstance(s, tuple)]
    if geom is not None and clears:
        geom = geom.difference(unary_union(clears))
    return (geom, lines) if centrelines else geom


def flash(a, x, y):
    kind, p = a
    if kind == 'C':
        return Point(x, y).buffer(p[0] / 2, 12)
    if kind == 'R':
        return box(x - p[0] / 2, y - p[1] / 2, x + p[0] / 2, y + p[1] / 2)
    if kind == 'P':
        d, n = p[0], int(p[1])
        rot = math.radians(p[2] if len(p) > 2 else 0)
        return Polygon([(x + d / 2 * math.cos(rot + 2 * math.pi * k / n), y + d / 2 * math.sin(rot + 2 * math.pi * k / n))
                        for k in range(n)])
    return Point(x, y).buffer(0.3)
