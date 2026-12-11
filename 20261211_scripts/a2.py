
import omni.usd
from pxr import Usd, UsdGeom

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()

body = stage.GetPrimAtPath(paths[0])
coupling = body.GetParent()

sensor = coupling.GetChild("Sensor_Attach_Assy")
assembly = sensor.GetChild("Sensor_Attach_Assy")

cache = UsdGeom.BBoxCache(
    Usd.TimeCode.Default(),
    [UsdGeom.Tokens.default_,
     UsdGeom.Tokens.render,
     UsdGeom.Tokens.proxy]
)

def show_bounds(prim):
    if not prim.IsValid():
        print("Prim not found")
        return

    bounds = cache.ComputeRelativeBound(
        prim, coupling
    ).ComputeAlignedRange()

    print("\nName:", prim.GetName())

    if bounds.IsEmpty():
        print("Empty bounds")
        return

    print("Min:   ", bounds.GetMin())
    print("Max:   ", bounds.GetMax())
    print("Center:", bounds.GetMidpoint())
    print("Size:  ", bounds.GetSize())

print("Reference frame:", coupling.GetPath())

for name in [
    "Mount_Flange",
    "Tool_Flange",
    "Sensor_Top_Flange",
    "Sensor_Bottom_Flange"
]:
    show_bounds(assembly.GetChild(name))

show_bounds(body)

