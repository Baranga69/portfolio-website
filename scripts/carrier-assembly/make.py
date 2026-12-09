#!/usr/bin/env python3
"""Generate the carrier board close-up for the pod blueprint (board.json).

Inputs, not in the repo:
  --step-npz   meshes from step2meshes.py (Keith's carrier STEP, one per part)
  --gerbers    folder with copper_top.gbr and silkscreen_top.gbr

The board is drawn in its own three-quarter view: the bare board with hidden
lines removed, the real top copper from the Gerbers as track outlines, the
silkscreen as thin lines, then every component (hidden lines removed per
part). Components are grouped into the assembly steps the page plays.
emit.py (pod-blueprint) folds board.json into PodBlueprint.astro.

  python3 scripts/carrier-assembly/step2meshes.py carrier.step /tmp/carrier.npz
  python3 scripts/carrier-assembly/make.py --step-npz /tmp/carrier.npz --gerbers <dir>
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('pod', HERE.parent / 'pod-blueprint/make.py')
pod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pod)
spec = importlib.util.spec_from_file_location('gerber', HERE / 'gerber.py')
gerber = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gerber)

TILT = 52      # degrees between the board's normal and the line of sight
TURN = 62      # where the viewer stands around the board
TOP = 1.6      # board top face (STEP z), copper sits on it

# Assembly steps, in circuit order: (title, caption, reference designators).
STEPS = [
    ('Power in', 'A resettable 1812 fuse, a 24 V TVS diode against spikes, and a Schottky so reversed wiring does no harm.',
     ['F1', 'D2', 'D1']),
    ('5 V buck', 'The LMR16010 buck converter with its 22 µH inductor, catch diode, feedback resistors and capacitors: 12 V down to 5 V for the display.',
     ['U1', 'L1', 'D3', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'R1', 'R2', 'R3']),
    ('CAN bus', 'The SN65HVD230 transceiver with ESD protection, and the 120 Ω termination behind a 0 Ω link that can be left off.',
     ['U2', 'D4', 'R6', 'R4']),
    ('Dash dimmer', 'A PC817 optocoupler turns the car\'s 12 V illumination line into a signal the ESP32-S3 can read, so the gauge dims with the dash.',
     ['U3', 'R5', 'D5']),
    ('Connectors', 'The JST harness for power, CAN and the dimmer, and the 8-pin header up to the display board.',
     ['J1', 'JP1']),
]

# Parts whose STEP body is a flat placeholder: (ref, size x, y, z in mm).
BOXES = {'L1': (5.0, 5.0, 4.0), 'R2': (1.6, 0.8, 0.45)}


def view():
    t, f = math.radians(TILT), math.radians(TURN)
    v = np.array([math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t)])
    up0 = np.array([0, 0, 1.0]) - v[2] * v
    up0 /= np.linalg.norm(up0)
    right = np.cross(up0, v)
    M = np.eye(4)
    M[:3, :3] = np.stack([right, up0, v])
    return M, v


def load(npz):
    d = np.load(npz)
    out = {}
    for i, name in enumerate(d['names']):
        leaf = str(name).split('/')
        ref = None
        for seg in leaf:
            if ':' in seg and not seg.endswith(':1'):
                ref = seg.split(':')[1]
        key = ref or leaf[1].split(':')[0]
        m = trimesh.Trimesh(d[f'v{i}'], d[f'f{i}'], process=True)
        out.setdefault(key, []).append(m)
    out = {k: trimesh.util.concatenate(v) for k, v in out.items()}
    # Through-hole legs below the board are hidden by it; drop them.
    for k in ('JP1', 'J1'):
        if k in out:
            out[k] = trimesh.intersections.slice_mesh_plane(out[k], [0, 0, 1], [0, 0, TOP - 0.02], cap=False)
    for ref, (sx, sy, sz) in BOXES.items():
        c = out[ref].bounds.mean(0)
        b = trimesh.creation.box((sx, sy, sz))
        b.apply_translation([c[0], c[1], TOP + sz / 2])
        out[ref] = b
    return out


def proj2(M, pts):
    p = (M[:3, :3] @ np.asarray(pts, float).T).T
    return p[:, 0], -p[:, 1]


def poly_d(M, coords, z, close=True):
    xy = np.asarray(coords)
    x, y = proj2(M, np.c_[xy, np.full(len(xy), z)])
    return 'M' + ' '.join(f'{a:.2f} {b:.2f}' for a, b in zip(x, y)) + ('Z' if close else '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--step-npz', required=True)
    ap.add_argument('--gerbers', type=Path, required=True)
    a = ap.parse_args()
    M, v = view()
    parts = load(a.step_npz)

    projected = {k: pod.project(m, M) for k, m in parts.items()}
    allv = np.vstack([m.vertices for m in projected.values()])
    lift = (M[:3, :3] @ np.array([0, 0, 1.0]))
    fr = pod.Frame(allv[:, 0].min() - 3, allv[:, 1].min() - 3, allv[:, 0].max() + 3, allv[:, 1].max() + 3)

    def draw(m, fill=True):
        zb = pod.zbuffer([m], fr)
        lines = pod.chain(pod.visible_pieces(pod.edges_of(m), zb, fr), tol=0.03, min_line=0.25)
        return dict(lines=pod.lines_path(lines), fill=pod.fill_path([m], fr, holes=False) if fill else '')

    out = {'lift': [round(float(lift[0]), 4), round(float(-lift[1]), 4)], 'steps': [], 'parts': {}}
    board = projected['Board']
    out['board'] = draw(pod.decimate(board, 20000))

    # Copper and silkscreen from the Gerbers, laid on the board's top face.
    cu = gerber.parse(a.gerbers / 'copper_top.gbr')
    cu = cu.simplify(0.02)
    rings = []
    for g in getattr(cu, 'geoms', [cu]):
        rings.append(g.exterior.coords)
        rings += [i.coords for i in g.interiors]
    out['copper'] = ''.join(poly_d(M, r, TOP + 0.04) for r in rings)
    _, silk = gerber.parse(a.gerbers / 'silkscreen_top.gbr', regions=False, centrelines=True)
    out['silk'] = ''.join(poly_d(M, [p, q], TOP + 0.05, close=False) for p, q, w in silk)

    depth = {}
    for k, m in projected.items():
        if k in ('Board',) or k.endswith(('copper', 'soldermask')):
            continue
        out['parts'][k] = draw(m)
        depth[k] = float(m.vertices[:, 2].mean())
        c = parts[k].bounds.mean(0)
        x, y = proj2(M, [[c[0], c[1], parts[k].bounds[1][2]]])
        out['parts'][k]['anchor'] = [round(float(x[0]), 2), round(float(y[0]), 2)]
        print(k, len(out['parts'][k]['lines']))
    # Back to front, so nearer parts cover farther ones.
    out['order'] = sorted(out['parts'], key=lambda k: depth[k])
    used = set()
    for title, text, refs in STEPS:
        refs = [r for r in refs if r in out['parts']]
        used.update(refs)
        out['steps'].append(dict(title=title, text=text, refs=refs))
    missing = sorted(set(out['parts']) - used)
    if missing:
        print('not in any step:', missing)
    b = board.bounds
    out['bounds'] = [float(allv[:, 0].min()), float(-allv[:, 1].max()), float(allv[:, 0].max()), float(-allv[:, 1].min())]
    (ROOT / 'scripts/carrier-assembly/board.json').write_text(json.dumps(out))
    print('board.json', sum(len(json.dumps(x)) for x in out.values()) // 1024, 'KB')


if __name__ == '__main__':
    main()
