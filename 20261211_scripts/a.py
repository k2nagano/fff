import omni.usd
from pxr import UsdGeom
import numpy as np

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()

prim = stage.GetPrimAtPath(paths[0])
mesh = UsdGeom.Mesh(prim)

points = np.array(mesh.GetPointsAttr().Get())

print("Prim Path:", prim.GetPath())
print("Vertex count:", len(points))
print("Min:", points.min(axis=0))
print("Max:", points.max(axis=0))
print("Center:", (points.min(axis=0) + points.max(axis=0)) / 2)
print("Size:", points.max(axis=0) - points.min(axis=0))
print("Stage metersPerUnit:", UsdGeom.GetStageMetersPerUnit(stage))
