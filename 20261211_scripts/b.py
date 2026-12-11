
import omni.usd
import omni.ui as ui
import numpy as np

from pxr import Usd, UsdGeom, Gf
from collections import Counter, defaultdict

# ========================================
# Get selected mesh
# ========================================

context = omni.usd.get_context()
stage = context.get_stage()

paths = context.get_selection().get_selected_prim_paths()
prim = stage.GetPrimAtPath(paths[0])

if not prim.IsA(UsdGeom.Mesh):
    raise RuntimeError("Please select mesh")

mesh = UsdGeom.Mesh(prim)

coupling = prim.GetParent()

while coupling.IsValid():
    if coupling.GetName() == "coupling_link":
        break
    coupling = coupling.GetParent()

if not coupling.IsValid():
    raise RuntimeError("coupling_link not found")

# ========================================
# Convert vertices to coupling coordinates
# ========================================

cache = UsdGeom.XformCache(Usd.TimeCode.Default())

matrix = (
    cache.GetLocalToWorldTransform(prim)
    * cache.GetLocalToWorldTransform(coupling).GetInverse()
)

points = np.array([
    tuple(matrix.Transform(Gf.Vec3d(*p)))
    for p in mesh.GetPointsAttr().Get()
])

# Convert to mm
points *= UsdGeom.GetStageMetersPerUnit(stage) * 1000.0

counts = mesh.GetFaceVertexCountsAttr().Get()
indices = mesh.GetFaceVertexIndicesAttr().Get()

# ========================================
# Extract mounting plane
# ========================================

z_plane = points[:, 2].min()

TOLERANCE = 0.03

# Merge duplicate vertex coordinates
vertices, mapping = np.unique(
    np.round(points, 3),
    axis=0,
    return_inverse=True
)

edges = Counter()
offset = 0

for count in counts:

    ids = np.array(
        indices[offset:offset + count],
        dtype=int
    )

    offset += count

    face = points[ids]

    if not np.all(
        np.abs(face[:, 2] - z_plane) < TOLERANCE
    ):
        continue

    ids = mapping[ids]

    for i in range(len(ids)):
        a = int(ids[i])
        b = int(ids[(i + 1) % len(ids)])

        if a != b:
            edges[tuple(sorted((a, b)))] += 1

# ========================================
# Find boundary loops
# ========================================

graph = defaultdict(set)

for (a, b), count in edges.items():
    if count == 1:
        graph[a].add(b)
        graph[b].add(a)

visited = set()
circles = []

for start in graph:

    if start in visited:
        continue

    stack = [start]
    component = []

    while stack:

        node = stack.pop()

        if node in visited:
            continue

        visited.add(node)
        component.append(node)
        stack.extend(graph[node] - visited)

    if len(component) < 8:
        continue

    if any(len(graph[n]) != 2 for n in component):
        continue

    xy = vertices[component, :2]

    x = xy[:, 0]
    y = xy[:, 1]

    # Circle fitting
    A = np.column_stack((
        2 * x,
        2 * y,
        np.ones(len(x))
    ))

    b = x*x + y*y

    solution, _, rank, _ = np.linalg.lstsq(
        A, b, rcond=None
    )

    if rank < 3:
        continue

    cx, cy, c = solution

    distances = np.sqrt(
        (x - cx)**2 + (y - cy)**2
    )

    radius = distances.mean()

    error = np.sqrt(
        np.mean((distances - radius)**2)
    )

    if radius > 0.5 and error < 0.2:
        circles.append((cx, cy, radius, error))

circles.sort(key=lambda c: c[2], reverse=True)

# ========================================
# Prepare results
# ========================================

results = [
    "Reference: coupling_link",
    "Unit: mm",
    f"Mounting plane Z = {z_plane:.3f}",
    f"Detected circles: {len(circles)}",
    ""
]

for i, (cx, cy, radius, error) in enumerate(circles):

    results.extend([
        f"Circle {i + 1}",
        f"Center X : {cx:.3f}",
        f"Center Y : {cy:.3f}",
        f"Radius   : {radius:.3f}",
        f"Diameter : {2 * radius:.3f}",
        f"Error    : {error:.4f}",
        ""
    ])

# ========================================
# Display GUI window
# ========================================

if hasattr(omni.usd, "_flange_result_window"):
    omni.usd._flange_result_window.destroy()

window = ui.Window(
    "Mounting Hole Analysis",
    width=650,
    height=800
)

omni.usd._flange_result_window = window

with window.frame:
    with ui.ScrollingFrame():
        with ui.VStack(spacing=2, height=0):

            for line in results:

                ui.Label(
                    line,
                    height=27,
                    style={"font_size": 21}
                )

print("\n".join(results))

