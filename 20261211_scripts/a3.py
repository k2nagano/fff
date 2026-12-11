
import omni.usd
import omni.ui as ui
import numpy as np

from pxr import Usd, UsdGeom, Gf

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()

body = stage.GetPrimAtPath(paths[0])
coupling = body.GetParent()

sensor = coupling.GetChild("Sensor_Attach_Assy")
assembly = sensor.GetChild("Sensor_Attach_Assy")

cache = UsdGeom.XformCache(
    Usd.TimeCode.Default()
)

world_to_coupling = cache.GetLocalToWorldTransform(
    coupling
).GetInverse()

results = []

def show_mesh_bounds(root):

    if not root.IsValid():
        results.append("Prim not found")
        return

    points = []

    for prim in Usd.PrimRange(
        root, Usd.TraverseInstanceProxies()
    ):
        if not prim.IsA(UsdGeom.Mesh):
            continue

        mesh = UsdGeom.Mesh(prim)

        matrix = (
            cache.GetLocalToWorldTransform(prim)
            * world_to_coupling
        )

        vertices = mesh.GetPointsAttr().Get()

        if vertices is None:
            continue

        for p in vertices:
            q = matrix.Transform(
                Gf.Vec3d(p[0], p[1], p[2])
            )
            points.append([q[0], q[1], q[2]])

    results.append(str(root.GetName()))

    if not points:
        results.append("No mesh vertices")
        results.append("")
        return

    # Convert meter to millimeter
    p = np.array(points) * 1000.0

    minimum = p.min(axis=0)
    maximum = p.max(axis=0)
    center = (minimum + maximum) / 2.0
    size = maximum - minimum

    for name, v in [
        ("Min", minimum),
        ("Max", maximum),
        ("Center", center),
        ("Size", size)
    ]:
        results.append(
            f"{name:7s}: "
            f"({v[0]:9.3f}, "
            f"{v[1]:9.3f}, "
            f"{v[2]:9.3f})"
        )

    results.append("")


# Calculate exact vertex bounds
show_mesh_bounds(
    assembly.GetChild("Mount_Flange")
)

show_mesh_bounds(
    assembly.GetChild("Tool_Flange")
)

show_mesh_bounds(body)

# GUI
if hasattr(omni.usd, "_flange_result_window"):
    omni.usd._flange_result_window.destroy()

window = ui.Window(
    "Mesh Position Result [mm]",
    width=700,
    height=650
)

omni.usd._flange_result_window = window

with window.frame:
    with ui.ScrollingFrame():
        with ui.VStack(spacing=3, height=0):

            ui.Label(
                "Reference: coupling_link",
                height=35,
                style={"font_size": 22}
            )

            ui.Label(
                "Unit: mm",
                height=30,
                style={"font_size": 22}
            )

            ui.Separator()

            for line in results:
                ui.Label(
                    line,
                    height=27,
                    style={"font_size": 20}
                )

print("\n".join(results))

