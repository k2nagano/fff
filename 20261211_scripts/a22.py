#import omni.ui as ui
#
#result_window = ui.Window(
#    "Calculation Result",
#    width=700,
#    height=500
#)
#
#with result_window.frame:
#    ui.Label(
#        "計算結果をここに表示します",
#        style={"font_size": 20}
#    )


import omni.usd
import omni.ui as ui
from pxr import Usd, UsdGeom

# ========================================
# GUI Settings
# ========================================

WINDOW_WIDTH = 750
WINDOW_HEIGHT = 850
FONT_SIZE = 20

# ========================================
# Get Stage and selected Prim
# ========================================

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()

body = stage.GetPrimAtPath(paths[0])
coupling = body.GetParent()

sensor = coupling.GetChild("Sensor_Attach_Assy")
assembly = sensor.GetChild("Sensor_Attach_Assy")

cache = UsdGeom.BBoxCache(
    Usd.TimeCode.Default(),
    [
        UsdGeom.Tokens.default_,
        UsdGeom.Tokens.render,
        UsdGeom.Tokens.proxy
    ]
)

# ========================================
# Calculate bounding boxes
# ========================================

results = []

def format_vec(v):
    return (
        f"({v[0]:10.6f}, "
        f"{v[1]:10.6f}, "
        f"{v[2]:10.6f})"
    )

def show_bounds(prim):

    if not prim.IsValid():
        results.append(("Prim not found", []))
        return

    bounds = cache.ComputeRelativeBound(
        prim, coupling
    ).ComputeAlignedRange()

    if bounds.IsEmpty():
        results.append(
            (prim.GetName(), ["Empty bounds"])
        )
        return

    lines = [
        "Min    : " + format_vec(bounds.GetMin()),
        "Max    : " + format_vec(bounds.GetMax()),
        "Center : " + format_vec(bounds.GetMidpoint()),
        "Size   : " + format_vec(bounds.GetSize())
    ]

    results.append((prim.GetName(), lines))


for name in [
    "Mount_Flange",
    "Tool_Flange",
    "Sensor_Top_Flange",
    "Sensor_Bottom_Flange"
]:
    show_bounds(assembly.GetChild(name))

show_bounds(body)

# ========================================
# Create GUI window
# ========================================

# Close previous window
if hasattr(omni.usd, "_flange_result_window"):
    omni.usd._flange_result_window.destroy()

result_window = ui.Window(
    "Flange Position Result",
    width=WINDOW_WIDTH,
    height=WINDOW_HEIGHT
)

# Keep window alive
omni.usd._flange_result_window = result_window

with result_window.frame:

    with ui.ScrollingFrame():

        with ui.VStack(spacing=6, height=0):

            ui.Label(
                "Reference Frame : coupling_link",
                height=35,
                style={
                    "font_size": FONT_SIZE
                }
            )

            ui.Label(
                "Unit : meter",
                height=30,
                style={
                    "font_size": FONT_SIZE
                }
            )

            ui.Separator()

            for name, lines in results:

                ui.Spacer(height=8)

                ui.Label(
                    name,
                    height=30,
                    style={
                        "font_size": FONT_SIZE + 2,
                        "color": 0xFFFFCC88
                    }
                )

                for line in lines:
                    ui.Label(
                        line,
                        height=28,
                        style={
                            "font_size": FONT_SIZE
                        }
                    )

                ui.Separator()

# ========================================
# Also print to Script Editor
# ========================================

for name, lines in results:
    print("\n" + name)
    for line in lines:
        print(line)

