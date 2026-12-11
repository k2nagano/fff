
import omni.usd
from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()
coupling = stage.GetPrimAtPath(paths[0])

if coupling.GetName() != "coupling_link":
    raise RuntimeError("Select coupling_link")

colors = {
    "JB_Hand1_BODY": (0.18, 0.18, 0.18),
    "driver_unit":  (0.05, 0.20, 0.65),
    "cable_unit":   (0.05, 0.45, 0.15)
}

with Usd.EditContext(stage, stage.GetSessionLayer()):

    for name, color in colors.items():

        root = coupling.GetChild(name)

        if not root.IsValid():
            print(name, ": not found")
            continue

        path = "/World/HandDebugMaterials/" + name

        material = UsdShade.Material.Define(
            stage, path
        )

        shader = UsdShade.Shader.Define(
            stage, path + "/Shader"
        )

        shader.CreateIdAttr("UsdPreviewSurface")

        shader.CreateInput(
            "diffuseColor",
            Sdf.ValueTypeNames.Color3f
        ).Set(Gf.Vec3f(*color))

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

        for prim in Usd.PrimRange(root):

            if prim.IsA(UsdGeom.Mesh):

                UsdShade.MaterialBindingAPI.Apply(
                    prim
                ).Bind(material)

                print("Color assigned:", prim.GetPath())

