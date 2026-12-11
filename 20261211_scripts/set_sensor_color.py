
import omni.usd
from pxr import Usd, UsdShade, Sdf, Gf

# ========================================
# Settings
# ========================================

# "left", "right", or "both"
TARGET_ARM = "both"

# True: temporary, False: saveable USD edit
SESSION_ONLY = False

# Persimmon red (sRGB: 0-255)
RGB = (215, 66, 23)

METALLIC = 0.65
ROUGHNESS = 0.28

# ========================================
# Get Stage
# ========================================

stage = omni.usd.get_context().get_stage()

if stage is None:
    raise RuntimeError("Stage not found")

# sRGB -> linear RGB
def to_linear(value):
    c = value / 255.0
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4

color = Gf.Vec3f(*[to_linear(v) for v in RGB])

material_path = "/World/HandMaterials/PersimmonRed"

arm_names = {
    "left": "eSeries_UR5e",
    "right": "eSeries_UR5e_1"
}

if TARGET_ARM == "both":
    targets = list(arm_names.values())
else:
    targets = [arm_names[TARGET_ARM]]

# ========================================
# Find force sensor parts
# ========================================

sensor_parts = []

for prim in stage.Traverse():

    if prim.GetParent().GetName() != "coupling_link":
        continue

    if prim.GetName() != "Sensor_Attach_Assy":
        continue

    path = str(prim.GetPath())

    if not any(
        "/" + name + "/" in path
        for name in targets
    ):
        continue

    assembly = prim.GetChild("Sensor_Attach_Assy")

    if not assembly.IsValid():
        continue

    for child in assembly.GetChildren():

        name = child.GetName().lower()

        if "force_sensor" in name or "wef6a200" in name:
            sensor_parts.append(child)

if not sensor_parts:
    raise RuntimeError("Force sensor not found")

# ========================================
# Create and assign material
# ========================================

layer = (
    stage.GetSessionLayer()
    if SESSION_ONLY
    else stage.GetRootLayer()
)

with Usd.EditContext(stage, layer):

    material = UsdShade.Material.Define(
        stage, material_path
    )

    shader = UsdShade.Shader.Define(
        stage, material_path + "/Shader"
    )

    shader.CreateIdAttr("UsdPreviewSurface")

    shader.CreateInput(
        "diffuseColor",
        Sdf.ValueTypeNames.Color3f
    ).Set(color)

    shader.CreateInput(
        "metallic",
        Sdf.ValueTypeNames.Float
    ).Set(METALLIC)

    shader.CreateInput(
        "roughness",
        Sdf.ValueTypeNames.Float
    ).Set(ROUGHNESS)

    shader.CreateOutput(
        "surface",
        Sdf.ValueTypeNames.Token
    )

    material.CreateSurfaceOutput().ConnectToSource(
        shader.ConnectableAPI(), "surface"
    )

    for prim in sensor_parts:

        binding = UsdShade.MaterialBindingAPI.Apply(prim)

        binding.Bind(
            material,
            UsdShade.Tokens.strongerThanDescendants
        )

        print("Material assigned:")
        print(prim.GetPath())

print("Force sensor color setting completed.")

