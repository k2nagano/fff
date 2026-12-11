
import omni.usd
from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()

if len(paths) != 1:
    raise RuntimeError("Select one mesh")

prim = stage.GetPrimAtPath(paths[0])

if not prim.IsA(UsdGeom.Mesh):
    raise RuntimeError("Please select mesh")

if "/JB_Hand1_BODY/" not in str(prim.GetPath()):
    raise RuntimeError("Select JB_Hand1_BODY mesh")

# Material path
material_path = "/World/HandDebugMaterials/BodyGray"

# Temporary changes in session layer
with Usd.EditContext(stage, stage.GetSessionLayer()):

    material = UsdShade.Material.Define(
        stage, material_path
    )

    shader = UsdShade.Shader.Define(
        stage, material_path + "/Shader"
    )

    shader.CreateIdAttr("UsdPreviewSurface")

    # Dark gray
    shader.CreateInput(
        "diffuseColor",
        Sdf.ValueTypeNames.Color3f
    ).Set(Gf.Vec3f(0.18, 0.18, 0.18))

    # Reduce reflection
    shader.CreateInput(
        "roughness",
        Sdf.ValueTypeNames.Float
    ).Set(0.8)

    shader.CreateInput(
        "metallic",
        Sdf.ValueTypeNames.Float
    ).Set(0.0)

    shader.CreateOutput(
        "surface",
        Sdf.ValueTypeNames.Token
    )

    material.CreateSurfaceOutput().ConnectToSource(
        shader.ConnectableAPI(), "surface"
    )

    UsdShade.MaterialBindingAPI.Apply(prim).Bind(
        material
    )

print("Material assigned:", prim.GetPath())

