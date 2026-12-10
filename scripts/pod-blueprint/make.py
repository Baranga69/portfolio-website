#!/usr/bin/env python3
"""Generate the gauge pod's exploded isometric blueprint data (parts.json).

A half-section side elevation, drawn the way a drafter would: the pod's axis
runs left to right (screen on the left, back cover on the right), the upper
near quarter of every shell is cut away so the upper half is a hatched
section, and the lower half shows the outside. Fasteners and boards are not
sectioned, by convention.

Each part is a set of SVG groups (its back layer, and for shells a front
quarter layer) so the page can slide parts along the axis with a CSS
transform. Layer order keeps occlusion right in both states, because the view
is orthographic and parts only ever move along the axis:

    shells' back halves  ->  boards, inserts, bolts  ->  shells' front quarters

Hidden lines are removed with a small z-buffer per layer.

Inputs (not in the repo, they are 25-60 MB each): Keith's pod STLs and the
carrier/display GLB.

    python3 scripts/pod-blueprint/make.py --stl-dir ~/pod
"""
import argparse
import math
from pathlib import Path

import cv2
import fast_simplification
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
GLB = ROOT / 'public/pcb/carrier-assembly.glb'  # removed from the site; pass --carrier-glb
OUT = ROOT / 'src/components/PodBlueprint.astro'

PX_PER_MM = 24
EPS = 0.15          # depth tolerance, mm (edges come from full-res meshes, depth from decimated)
FEATURE_DEG = 32    # dihedral angle that counts as an edge
MIN_LINE = 0.5     # drop visible scraps shorter than this, mm
CARRIER_SHIFT = 9.5

# ---------------------------------------------------------------- geometry


def rot_z(deg):
    return trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1])


def tr(z):
    return trimesh.transformations.translation_matrix([0, 0, z])


def to_drawing(m):
    """Pod frame (z = axis, front +z) -> drawing frame.

    x_d = -z (front at the left), y_d = y (up), depth = x (towards the viewer).
    We keep the mesh in a frame where X = x_d, Y = y_d, Z = depth so that the
    camera looks down -Z.
    """
    T = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float)
    m = m.copy()
    m.apply_transform(T)
    return m


def decimate(m, target):
    if len(m.faces) <= target:
        return m
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int64),
                                        target_reduction=1 - target / len(m.faces))
    return trimesh.Trimesh(v, f, process=True)


def slice_keep(m, normal, origin=(0, 0, 0)):
    """Keep the part of m on the side the normal points to, capped."""
    return trimesh.intersections.slice_mesh_plane(m, plane_normal=normal, plane_origin=origin, cap=True)


# ---------------------------------------------------------------- z-buffer


class Frame:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.w = int(math.ceil((x1 - x0) * PX_PER_MM)) + 4
        self.h = int(math.ceil((y1 - y0) * PX_PER_MM)) + 4

    def px(self, x, y):
        return (x - self.x0) * PX_PER_MM + 2, (self.y0 - y) * PX_PER_MM + self.h - 2 + 0  # y up

    def mm(self, u, v):
        return (u - 2) / PX_PER_MM + self.x0, self.y0 + (self.h - 2 - v) / PX_PER_MM


def zbuffer(meshes, fr):
    zb = np.full((fr.h, fr.w), -np.inf, np.float32)
    for m in meshes:
        V = m.vertices
        u, v = fr.px(V[:, 0], V[:, 1])
        uv = np.stack([u, v], 1)
        z = V[:, 2]
        for f in m.faces:
            a, b, c = uv[f]
            umin = max(int(math.floor(min(a[0], b[0], c[0]))), 0)
            umax = min(int(math.ceil(max(a[0], b[0], c[0]))), fr.w - 1)
            vmin = max(int(math.floor(min(a[1], b[1], c[1]))), 0)
            vmax = min(int(math.ceil(max(a[1], b[1], c[1]))), fr.h - 1)
            if umax < umin or vmax < vmin:
                continue
            det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(det) < 1e-9:
                continue
            gu, gv = np.meshgrid(np.arange(umin, umax + 1) + 0.5, np.arange(vmin, vmax + 1) + 0.5)
            l1 = ((b[1] - c[1]) * (gu - c[0]) + (c[0] - b[0]) * (gv - c[1])) / det
            l2 = ((c[1] - a[1]) * (gu - c[0]) + (a[0] - c[0]) * (gv - c[1])) / det
            l3 = 1 - l1 - l2
            inside = (l1 >= -1e-4) & (l2 >= -1e-4) & (l3 >= -1e-4)
            if not inside.any():
                continue
            zz = l1 * z[f[0]] + l2 * z[f[1]] + l3 * z[f[2]]
            sub = zb[vmin:vmax + 1, umin:umax + 1]
            np.maximum(sub, np.where(inside, zz, -np.inf), out=sub)
    return zb


# ---------------------------------------------------------------- edges


def crease_tree(full, deg=8):
    """Midpoints of the full-resolution mesh's creases (fillet facets included)."""
    from scipy.spatial import cKDTree
    keep = full.face_adjacency_angles > math.radians(deg)
    e = full.vertices[full.face_adjacency_edges[keep]]
    return cKDTree(e.mean(1))


def edges_of(m, creases=None):
    """Feature + silhouette edges as vertex-coordinate pairs.

    With creases (a tree from crease_tree), a feature edge on the decimated
    mesh only counts if the full-resolution mesh really bends there: that
    drops the folds decimation leaves on smooth walls."""
    adj = m.face_adjacency
    ang = m.face_adjacency_angles
    n = m.face_normals
    nz0, nz1 = n[adj[:, 0], 2], n[adj[:, 1], 2]
    # a real silhouette sits where the surface turns edge-on; a sign flip between
    # two faces that both face the viewer is decimation noise
    sil = ((nz0 > 0) != (nz1 > 0)) & (np.maximum(np.abs(nz0), np.abs(nz1)) < 0.5)
    feat = ang > math.radians(FEATURE_DEG)
    if creases is not None and feat.any():
        idx = np.where(feat & ~sil)[0]
        mid = m.vertices[m.face_adjacency_edges[idx]].mean(1)
        d, _ = creases.query(mid, distance_upper_bound=0.35)
        feat[idx[~np.isfinite(d)]] = False
    keep = sil | feat
    e = m.face_adjacency_edges[keep]
    # open boundaries (if any) are edges too
    eb = m.edges_sorted[trimesh.grouping.group_rows(m.edges_sorted, require_count=1)]
    if len(eb):
        e = np.vstack([e, eb])
    P = m.vertices[e]  # (n, 2, 3)
    # The cut along the axis is drawn as a centre line, not an edge.
    on_axis = (np.abs(P[:, :, 1]) < 0.05).all(1)
    return P[~on_axis]


def visible_pieces(segs, zb, fr, k=3, eps=None):
    eps = EPS if eps is None else eps
    zmin3 = cv2.erode(zb, np.ones((k, k), np.uint8))  # nearest-surface depth, lenient at edges
    out = []
    for a, b in segs:
        L = np.linalg.norm((b - a)[:2])
        n = max(2, int(L * PX_PER_MM * 2) + 1)
        t = np.linspace(0, 1, n)
        p = a[None] + (b - a)[None] * t[:, None]
        u, v = fr.px(p[:, 0], p[:, 1])
        ui = np.clip(u.astype(int), 0, fr.w - 1)
        vi = np.clip(v.astype(int), 0, fr.h - 1)
        vis = p[:, 2] >= zmin3[vi, ui] - eps
        if vis.all():
            out.append((a[:2], b[:2]))
            continue
        i = 0
        while i < n:
            if vis[i]:
                j = i
                while j + 1 < n and vis[j + 1]:
                    j += 1
                if j > i:
                    out.append((p[i, :2], p[j, :2]))
                i = j + 1
            else:
                i += 1
    return out


def chain(pieces, tol=0.015, min_line=None):
    """Join pieces that share endpoints into polylines, then simplify."""
    key = lambda p: (round(p[0] * 200), round(p[1] * 200))
    nbr = {}
    pts = {}
    for k, (a, b) in enumerate(pieces):
        ka, kb = key(a), key(b)
        if ka == kb:
            continue
        pts[ka], pts[kb] = a, b
        nbr.setdefault(ka, []).append((kb, k))
        nbr.setdefault(kb, []).append((ka, k))
    used = set()
    lines = []

    def walk(start):
        line = [start]
        cur = start
        while True:
            nxt = None
            for kb, k in nbr[cur]:
                if k not in used:
                    nxt = (kb, k)
                    break
            if not nxt:
                break
            used.add(nxt[1])
            cur = nxt[0]
            line.append(cur)
            if len(nbr[cur]) != 2:
                break
        return line

    for s in [k for k, v in nbr.items() if len(v) != 2] + list(nbr):
        while any(k not in used for _, k in nbr[s]):
            l = walk(s)
            if len(l) > 1:
                lines.append(np.array([pts[k] for k in l]))
    lines = [rdp(l, tol) for l in lines]
    ml = MIN_LINE if min_line is None else min_line
    return [l for l in lines if np.linalg.norm(np.diff(l, axis=0), axis=1).sum() >= ml]


def rdp(p, tol):
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab = b - a
    L = np.linalg.norm(ab)
    if L < 1e-9:
        d = np.linalg.norm(p - a, axis=1)
    else:
        d = np.abs(ab[0] * (p[:, 1] - a[1]) - ab[1] * (p[:, 0] - a[0])) / L
    i = int(np.argmax(d))
    if d[i] > tol:
        return np.vstack([rdp(p[:i + 1], tol)[:-1], rdp(p[i:], tol)])
    return np.array([a, b])


def fill_path(meshes, fr, holes=True):
    """Projected outline of meshes, as an SVG path in mm (even-odd)."""
    mask = np.zeros((fr.h, fr.w), np.uint8)
    for m in meshes:
        u, v = fr.px(m.vertices[:, 0], m.vertices[:, 1])
        uv = (np.stack([u, v], 1) * 4).astype(np.int32)
        cv2.fillPoly(mask, [uv[f] for f in m.faces], 255, lineType=cv2.LINE_8, shift=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(mask, cv2.RETR_CCOMP if holes else cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    d = []
    for c in cs:
        c = cv2.approxPolyDP(c, 0.7, True)[:, 0, :]
        if cv2.contourArea(c) < 40:
            continue
        if len(c) < 3:
            continue
        x, y = fr.mm(c[:, 0] + 0.5, c[:, 1] + 0.5)
        d.append('M' + ' '.join(f'{a:.2f} {-b:.2f}' for a, b in zip(x, y)) + 'Z')
    return ''.join(d)


def lines_path(lines):
    return ''.join('M' + ' '.join(f'{x:.2f} {-y:.2f}' for x, y in l) for l in lines)


# ---------------------------------------------------------------- section


def section_polys(m):
    """Cut faces at depth 0 (the section plane), upper half only, in mm."""
    s = m.section(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1])
    if s is None:
        return []
    polys = []
    for e in s.discrete:
        p = clip_upper(e[:, :2])
        if len(p) >= 3:
            polys.append(p)
    return polys


def clip_upper(p):
    out = []
    n = len(p)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        ina, inb = a[1] >= 0, b[1] >= 0
        if ina:
            out.append(a)
        if ina != inb:
            t = a[1] / (a[1] - b[1])
            out.append(a + (b - a) * t)
    return np.array(out)


def poly_path(polys):
    return ''.join('M' + 'L'.join(f'{x:.2f} {-y:.2f}' for x, y in rdp(np.vstack([p, p[:1]]), 0.01)[:-1]) + 'Z'
                   for p in polys)


# ---------------------------------------------------------------- view

THETA = 58   # degrees between the pod's axis and the line of sight
PHI = 38     # where the viewer stands around the axis
AXIS_ANGLE = -17  # on the sheet, the axis (front end) points this many degrees below the left


def view_matrix():
    t, f = math.radians(THETA), math.radians(PHI)
    v = np.array([math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t)])  # towards viewer
    up0 = np.array([0, 1.0, 0]) - v[1] * v
    up0 /= np.linalg.norm(up0)
    right = np.cross(up0, v)
    R = np.stack([right, up0, v])
    # roll on the sheet so the axis runs at AXIS_ANGLE
    a = R @ np.array([0, 0, 1.0])
    cur = math.degrees(math.atan2(a[1], a[0]))
    want = 180 + AXIS_ANGLE if a[0] < 0 else 180 + AXIS_ANGLE  # front end towards the lower left
    roll = math.radians(want - cur)
    c, s_ = math.cos(roll), math.sin(roll)
    Rz = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    R = Rz @ R
    M = np.eye(4)
    M[:3, :3] = R
    return M, v


def project(m, M):
    m = m.copy()
    m.apply_transform(M)
    return m


# ---------------------------------------------------------------- fasteners


def revolve(profile, sections=40):
    return trimesh.creation.revolve(np.array(profile, float), sections=sections)


def bolt_mesh():
    """M3 x 10 socket head cap screw. z = 0 at the head's bearing face, shank to +z."""
    p = [(0, -3.0 + 1.6), (1.25, -3.0 + 1.6), (1.25, -3.0), (2.45, -3.0), (2.75, -2.7), (2.75, 0), (1.5, 0)]
    z = 0.6
    while z < 9.2:
        p += [(1.5, z), (1.32, z + 0.18), (1.5, z + 0.36)]
        z += 0.7
    p += [(1.5, 9.6), (1.1, 10.0), (0, 10.0)]
    return revolve(p)


def insert_mesh():
    """M3 heat-set insert, 5 long (Keith, 2026-12-10), knurled in two bands. z = 0 at the top face."""
    p = [(1.5, 0), (2.0, 0), (2.0, 0.4)]
    z = 0.4
    for band in ((0.6, 2.2), (2.9, 4.5)):
        p.append((2.0, band[0]))
        z = band[0]
        while z < band[1] - 0.1:
            p += [(2.3, z + 0.15), (2.0, z + 0.3)]
            z += 0.3
    p += [(2.0, 5.0), (1.5, 5.0)]
    return revolve(p + [(1.5, 0)])


# ---------------------------------------------------------------- parts

BOSS_R = 21.5
CARRIER_SHIFT = 9.5
EXPLODE = dict(ring=84, display=50, carrier=31.8, can=0, insert=-12.7, cover=-19.7, bolt=-44.6)
NR = None
DISPLAY_NPZ = None
POD_NPZ = None
FROM_STEP = set()


def load_parts(stl_dir, boss_deg):
    R = rot_z(boss_deg)
    ring = trimesh.load(stl_dir / 'ring.stl')
    ring.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    can = trimesh.load(stl_dir / 'can.stl')
    cover = trimesh.load(stl_dir / 'cover.stl')
    if POD_NPZ:
        # Keith's pod STEP (2026-12-10): can and rear cover, exact surfaces, no
        # modelled threads. Its axis runs the other way: flip, then sit each
        # part where its STL sat (fitted to the STLs: mean distance ~0.3 mm).
        d = np.load(POD_NPZ, allow_pickle=True)
        vs = sorted((k for k in d.files if k.startswith('v')), key=lambda k: int(k[1:]))
        for nm, k in zip(d['names'], vs):
            m = trimesh.Trimesh(d[k], d['f' + k[1:]], process=False)
            m.merge_vertices()
            m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
            m.apply_translation([0, 0, -m.bounds[0, 2]])
            if 'Can' in str(nm):
                can = m; FROM_STEP.add('can')
            elif 'Cover' in str(nm):
                cover = m; FROM_STEP.add('cover')
    can.apply_transform(tr(-29 - 1.5))
    cover.apply_transform(tr(-12 - 30.5))
    for m in (ring, can, cover):
        m.apply_transform(R)
    g = trimesh.load(GLB)
    display, carrier = [], []
    if DISPLAY_NPZ:
        # Waveshare's STEP (Keith, 2026-12-10): panel front at +y, header pins towards +z.
        d = np.load(DISPLAY_NPZ, allow_pickle=True)
        vs = sorted(k for k in d.files if k.startswith('v'))
        m = trimesh.util.concatenate([trimesh.Trimesh(d[k], d['f' + k[1:]], process=False) for k in vs])
        m.merge_vertices()
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
        m.apply_transform(tr(-2.77 - 1.5))
        m.apply_transform(R)
        display.append(m)
    for n in g.graph.nodes_geometry:
        if not n.startswith(('carrier', 'display')) or (DISPLAY_NPZ and n.startswith('display')):
            continue
        T, gn = g.graph[n]
        m = g.geometry[gn].copy()
        m.apply_transform(T)
        m.apply_transform(tr(-2.77 - 1.5 + (CARRIER_SHIFT if n.startswith('carrier') else 0)))
        m.apply_transform(R)
        (carrier if n.startswith('carrier') else display).append(m)
    fasteners = {}
    nr = NR
    for k in range(3):
        a = math.radians(boss_deg + 120 * k)
        pos = [BOSS_R * math.cos(a), BOSS_R * math.sin(a)]
        b = bolt_mesh()  # bearing face on the counterbore floor (z = -34.6), shank forward
        b.apply_transform(trimesh.transformations.translation_matrix([pos[0], pos[1], -34.6]))
        i = insert_mesh()  # flush with the can's back face (z = -30.5), going forward
        i.apply_transform(trimesh.transformations.translation_matrix([pos[0], pos[1], -30.5]))
        side = float(np.dot(pos, nr[:2]))
        where = 'plane' if abs(side) < 1 else ('near' if side > 0 else 'far')
        fasteners[f'bolt_{where}'] = b
        fasteners[f'insert_{where}'] = i
    return dict(ring=ring, can=can, cover=cover,
                display=trimesh.util.concatenate(display), carrier=trimesh.util.concatenate(carrier),
                **fasteners)


def kind(n):
    return n.split('_')[0]


def mouth_clip(can_pod, can_view, M, fr, ax):
    """Where the boards inside the can may show: outside the can's outline, or
    inside the bore swept forward along the axis (looking into the mouth, or
    once they are out in front of it). SVG path, even-odd."""
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    zb = zbuffer([can_view], fr)
    mask = np.isfinite(zb).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :]
    x, y = fr.mm(c[:, 0] + 0.5, c[:, 1] + 0.5)
    can = Polygon(np.stack([x, -y], 1)).buffer(0)
    zf = float(can_pod.vertices[:, 2].max())
    t = np.linspace(0, 2 * math.pi, 180, endpoint=False)
    ring = np.stack([24.5 * np.cos(t), 24.5 * np.sin(t), np.full_like(t, zf)], 1)
    e = trimesh.transform_points(ring, M)[:, :2] * [1, -1]
    a2 = np.array([ax[0], -ax[1]])
    sweep = Polygon(np.vstack([e, e + a2 * 200])).convex_hull
    x0, y0, x1, y1 = can.bounds
    vis = box(x0 - 300, y0 - 300, x1 + 300, y1 + 300).difference(can).union(sweep.intersection(can))
    polys = list(vis.geoms) if hasattr(vis, 'geoms') else [vis]
    d = []
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            q = np.asarray(r.coords)[:-1]
            d.append('M' + ' '.join(f'{u:.2f} {v:.2f}' for u, v in rdp(q, 0.02)) + 'Z')
    return ''.join(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stl-dir', type=Path, required=True)
    ap.add_argument('--pod-npz', type=Path, default=None,
                    help="the pod's STEP as meshes (step2meshes.py <stp> <npz> 0.01 0.04)")
    ap.add_argument('--display-npz', type=Path, default=None,
                    help="the display's STEP as meshes (carrier-assembly/step2meshes.py)")
    ap.add_argument('--carrier-glb', type=Path, default=None,
                    help='carrier + display mesh (git show 2617224^:public/pcb/carrier-assembly.glb)')
    a = ap.parse_args()
    global GLB, DISPLAY_NPZ, POD_NPZ
    DISPLAY_NPZ = a.display_npz
    POD_NPZ = a.pod_npz
    if a.carrier_glb:
        GLB = a.carrier_glb
    M, v = view_matrix()
    # Put one boss in the cut plane, on the side that is up on the sheet.
    nr = np.array([v[0], v[1], 0]); nr /= np.linalg.norm(nr)
    t = np.array([-nr[1], nr[0], 0])
    if (M[:3, :3] @ t)[1] < 0:
        t = -t
    boss_deg = math.degrees(math.atan2(t[1], t[0]))
    global NR
    NR = nr
    parts = load_parts(a.stl_dir, boss_deg)

    # Whole parts, no section (Keith, 2026-12-10). Each part hides its own
    # back lines; between parts, painter's order does the rest.
    TARGET = dict(ring=180000, can=220000, cover=160000, display=220000, carrier=140000)
    cut = {}
    for n in parts:
        full = project(parts[n], M)
        k = kind(n)
        if n in FROM_STEP:   # exact surfaces: no decimation, so no noise to filter
            cut[n] = (None, full, [])
            continue
        creases = crease_tree(full) if k in TARGET else None
        cut[n] = (creases, decimate(full, TARGET.get(k, 20000)), [])
    allv = np.vstack([c[1].vertices for c in cut.values()])
    fr = Frame(allv[:, 0].min() - 3, allv[:, 1].min() - 3, allv[:, 0].max() + 3, allv[:, 1].max() + 3)
    out = {'parts': {}}
    for n, (creases, m, loops) in cut.items():
        zb = zbuffer([m], fr)
        shell = kind(n) in ('ring', 'can', 'cover')
        lines = chain(visible_pieces(edges_of(m, creases), zb, fr, k=5 if shell else 3, eps=0.3 if shell else None), min_line=2.5 if kind(n) in ('ring', 'can', 'cover') else None)
        ys = m.vertices[:, 1]
        top = m.vertices[np.argmax(ys)]
        bot = m.vertices[np.argmin(ys)]
        out['parts'][n] = dict(
            lines=lines_path(lines),
            fill=fill_path([m], fr, holes=(n == 'ring')),  # the bezel is open: see the screen through it
            section=poly_path([l[:, :2] for l in loops]),
            top=[round(float(top[0]), 2), round(float(-top[1]), 2)],
            bot=[round(float(bot[0]), 2), round(float(-bot[1]), 2)],
            bounds=[round(float(m.vertices[:, 0].min()), 2), round(float(-m.vertices[:, 1].max()), 2),
                    round(float(m.vertices[:, 0].max()), 2), round(float(-m.vertices[:, 1].min()), 2)],
        )
        print(n, {k: len(v) for k, v in out['parts'][n].items() if isinstance(v, str)})
    ax = M[:3, :3] @ np.array([0, 0, 1.0])
    out['clip'] = mouth_clip(parts['can'], cut['can'][1], M, fr, ax)
    out['axis'] = [round(float(ax[0]), 4), round(float(-ax[1]), 4)]  # SVG direction of +1 mm towards the front
    out['explode'] = EXPLODE
    b = M[:3, :3] @ np.array([BOSS_R * t[0], BOSS_R * t[1], 0])
    out['boss'] = [round(float(b[0]), 2), round(float(-b[1]), 2)]  # the section-plane boss at z = 0
    import json
    (ROOT / 'scripts/pod-blueprint/parts.json').write_text(json.dumps(out))


if __name__ == '__main__':
    main()
