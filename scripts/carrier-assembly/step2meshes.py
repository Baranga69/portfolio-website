"""Read the carrier STEP with XCAF and write one mesh per leaf part (world coords) to an npz."""
import sys, numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_Label
from OCP.OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.IFSelect import IFSelect_RetDone

path, out = sys.argv[1], sys.argv[2]
# optional: linear and angular deflection (mm, rad); finer for line drawings
LIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
ANG = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True)
assert r.ReadFile(path) == IFSelect_RetDone
r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

def name(lab):
    n = TDataStd_Name()
    return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else '?'

def mesh(shape):
    BRepMesh_IncrementalMesh(shape, LIN, False, ANG, True)
    V, F = [], []
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        face = TopoDS.Face(ex.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            T = loc.Transformation(); o = sum(len(v) for v in V)
            pts = []
            for i in range(1, tri.NbNodes() + 1):
                p = tri.Node(i).Transformed(T); pts.append((p.X(), p.Y(), p.Z()))
            rev = face.Orientation() == TopAbs_REVERSED
            fs = []
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                fs.append((a - 1 + o, c - 1 + o, b - 1 + o) if rev else (a - 1 + o, b - 1 + o, c - 1 + o))
            V.append(np.array(pts)); F.append(np.array(fs, int).reshape(-1, 3))
        ex.Next()
    if not V: return None, None
    return np.vstack(V), np.vstack(F)

parts = {}
def walk(lab, loc, path):
    if st.IsAssembly_s(lab):
        comps = TDF_LabelSequence(); st.GetComponents_s(lab, comps)
        for i in range(1, comps.Length() + 1):
            c = comps.Value(i); ref = TDF_Label(); st.GetReferredShape_s(c, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(c)), path + [name(c) or name(ref)])
    else:
        shape = st.GetShape_s(lab).Moved(loc)
        v, f = mesh(shape)
        if v is not None:
            key = '/'.join(path + [name(lab)])
            parts[key] = (v, f)
roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
for i in range(1, roots.Length() + 1):
    walk(roots.Value(i), TopLoc_Location(), [name(roots.Value(i))])
np.savez_compressed(out, **{f'v{i}': p[0] for i, p in enumerate(parts.values())},
                    **{f'f{i}': p[1] for i, p in enumerate(parts.values())}, names=np.array(list(parts)))
for k, (v, f) in parts.items():
    print(f'{len(f):6d}', v.min(0).round(2), v.max(0).round(2), k)
