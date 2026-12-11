
import math
import omni.usd
import omni.timeline

from pxr import Usd, UsdPhysics

import usd.schema.isaac.robot_schema as rs

from isaacsim.robot.poser import (
    validate_robot_schema,
    apply_joint_state_anchored
)

# ========================================
# Settings
# ========================================

# True: temporary pose
# False: saveable USD pose
SESSION_ONLY = True

JOINT_NAMES = [
    "shoulder_pan_joint",
    "shoulder_lift_joint",
    "elbow_joint",
    "wrist_1_joint",
    "wrist_2_joint",
    "wrist_3_joint"
]

LEFT_HOME_DEG = [
     60,
    -105,
     125,
    -130,
     -90,
    -135
]

RIGHT_HOME_DEG = [
     -60,
     -75,
    -125,
     -50,
      90,
     135
]

# ========================================
# Stage / Timeline
# ========================================

stage = omni.usd.get_context().get_stage()
timeline = omni.timeline.get_timeline_interface()

if stage is None:
    raise RuntimeError("Stage not found")

if not timeline.is_stopped():
    raise RuntimeError("Stop simulation first")

# ========================================
# Find robot Prim
# ========================================

def find_robot(arm_name, ur_name, cmd_name):

    suffix = (
        f"/{arm_name}"
        f"/{ur_name}"
        f"/{cmd_name}"
    )

    matches = [
        prim for prim in stage.Traverse()
        if str(prim.GetPath()).endswith(suffix)
    ]

    if len(matches) != 1:
        raise RuntimeError(
            f"Robot not uniquely found: {suffix}"
        )

    return matches[0]


left_robot = find_robot(
    "eSeries_UR5e",
    "ur5e_2",
    "cmd_beta1_02"
)

right_robot = find_robot(
    "eSeries_UR5e_1",
    "ur5e_1",
    "cmd_beta1_01"
)

# ========================================
# Get joint paths and validate angles
# ========================================

def get_joint_dict(robot, angles_deg):

    joints = {}

    revolute_joints = [
        prim for prim in Usd.PrimRange(robot)
        if prim.IsA(UsdPhysics.RevoluteJoint)
    ]

    for name, angle in zip(JOINT_NAMES, angles_deg):

        matches = [
            prim for prim in revolute_joints
            if prim.GetName() == name
        ]

        if len(matches) != 1:

            print("Available revolute joints:")

            for prim in revolute_joints:
                print(prim.GetPath())

            raise RuntimeError(
                f"Joint not uniquely found: {name}"
            )

        prim = matches[0]

        joint = UsdPhysics.RevoluteJoint(prim)

        lower = joint.GetLowerLimitAttr().Get()
        upper = joint.GetUpperLimitAttr().Get()

        if lower is not None and angle < lower:
            raise RuntimeError(
                f"{name}: below lower limit"
            )

        if upper is not None and angle > upper:
            raise RuntimeError(
                f"{name}: above upper limit"
            )

        joints[str(prim.GetPath())] = math.radians(
            angle
        )

    return joints


left_joints = get_joint_dict(
    left_robot,
    LEFT_HOME_DEG
)

right_joints = get_joint_dict(
    right_robot,
    RIGHT_HOME_DEG
)

# ========================================
# Find base links
# ========================================

left_base = left_robot.GetChild("base_link")
right_base = right_robot.GetChild("base_link")

if not left_base.IsValid():
    raise RuntimeError("Left base_link not found")

if not right_base.IsValid():
    raise RuntimeError("Right base_link not found")

# ========================================
# Apply Home Position
# ========================================

layer = (
    stage.GetSessionLayer()
    if SESSION_ONLY
    else stage.GetRootLayer()
)

with Usd.EditContext(stage, layer):

    # Apply Robot Schema if missing
    for robot in [left_robot, right_robot]:

        if not validate_robot_schema(robot):

            print("Applying Robot Schema:")
            print(robot.GetPath())

            rs.ApplyRobotAPI(robot)

        if not validate_robot_schema(robot):
            raise RuntimeError(
                f"Invalid Robot Schema: {robot.GetPath()}"
            )

    # LEFT
    apply_joint_state_anchored(
        stage,
        left_robot,
        left_joints,
        left_base
    )

    # RIGHT
    apply_joint_state_anchored(
        stage,
        right_robot,
        right_joints,
        right_base
    )

# ========================================
# Print result
# ========================================

print("=" * 55)
print("Home Position requested")
print("=" * 55)

print(
    f"{'Joint':25s}"
    f"{'Left [deg]':>12s}"
    f"{'Right [deg]':>12s}"
)

for name, l, r in zip(
    JOINT_NAMES,
    LEFT_HOME_DEG,
    RIGHT_HOME_DEG
):

    print(
        f"{name:25s}"
        f"{l:12.1f}"
        f"{r:12.1f}"
    )

print("=" * 55)

