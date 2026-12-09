#!/usr/bin/env python3
"""Build public/pcb/carrier.glb from the STEP meshes (step2meshes.py output).

Carrier board only, coloured like the real v1 board: purple soldermask, the
copper showing through it a lighter purple, black packages, a cream JST.
glTF is Y-up, so board z becomes Y; the board's centre sits at the origin so
model-viewer's camera matches the line drawing (make.py: TILT, TURN).

  python3 scripts/carrier-assembly/make_glb.py --step-npz /tmp/carrier.npz
"""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('cb', HERE / 'make.py')
cb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cb)

COLOURS = {
    'Board': (0.85, 0.79, 0.56),
    '1-soldermask': (0.20, 0.06, 0.33), '64-soldermask': (0.20, 0.06, 0.33),
    '1-copper': (0.42, 0.22, 0.62), '64-copper': (0.42, 0.22, 0.62),
    'J1': (0.92, 0.89, 0.80), 'C6': (0.78, 0.65, 0.42), 'C1': (0.78, 0.65, 0.42), 'C2': (0.78, 0.65, 0.42),
    'C3': (0.78, 0.65, 0.42), 'C4': (0.78, 0.65, 0.42), 'C5': (0.78, 0.65, 0.42),
}
DARK = (0.13, 0.13, 0.15)
BUDGET = {'1-copper': 12000, '64-copper': 5000}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--step-npz', required=True)
    a = ap.parse_args()
    parts = cb.load(a.step_npz)
    centre = parts['Board'].bounds.mean(0)
    to_gltf = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)
    scene = trimesh.Scene()
    for name, m in parts.items():
        m = m.copy()
        if name in BUDGET:
            m = cb.pod.decimate(m, BUDGET[name])
        m.apply_translation(-centre)
        m.apply_transform(to_gltf)
        m.apply_scale(0.001)  # mm -> m, glTF's unit
        rgb = COLOURS.get(name, DARK)
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            baseColorFactor=[*rgb, 1.0], metallicFactor=0.1 if name != '1-copper' else 0.3, roughnessFactor=0.55))
        scene.add_geometry(m, node_name=name, geom_name=name)
    out = ROOT / 'public/pcb/carrier.glb'
    out.write_bytes(scene.export(file_type='glb'))
    print(out, out.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
