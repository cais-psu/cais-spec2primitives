"""URDF to MuJoCo: writes a robot's MuJoCo model file from its URDF file.

Part of the simulation, and common to every robot. It is run by hand, once for a robot,
and its result is kept in the robot's folder, in simulation/. A robot
maker gives its robot as a URDF file. MuJoCo can read one, but it puts a
scene with several robots together only from files in its own form (MJCF).
Each link gets two kinds of shapes: the maker's plain mesh, which collides,
and the maker's display mesh, which is shown (see display_meshes.py).

A gripper comes from its own maker as a URDF file of its own. Given as the tool,
it is put on one link of the robot, and the model file holds the robot with its gripper.

Each joint of the arm gets a motor. The arm's joints are those that primitives.json,
in the robot's folder, names in joint_names. A gripper gets one motor, on the joint
that most of its other joints follow. The link that primitives.json names as
controlled_point gets a mark with that name.

Run from the repository folder. For the UR5e with the OnRobot RG2. The UR5e's URDF and meshes are in
Universal Robots' ROS package ur_description, the RG2's in the package onrobot_description:
    xacro /opt/ros/humble/share/ur_description/urdf/ur.urdf.xacro ur_type:=ur5e name:=ur5e > /tmp/ur5e.urdf
    xacro ~/ros2_ws/src/OnRobot_ROS2_Description/urdf/onrobot.urdf.xacro onrobot_type:=rg2 name:=rg2 > /tmp/rg2.urdf
    .venv/bin/python -m spec2primitives.simulation.converters.urdf_to_mujoco /tmp/ur5e.urdf \
        /opt/ros/humble/share/ur_description spec2primitives/resources/robot/ur5e \
        /tmp/rg2.urdf ~/ros2_ws/src/OnRobot_ROS2_Description tool0 "0 0 -1.57079632679"

For the xArm 6 with the UFACTORY xArm Gripper. UFACTORY's ROS package xarm_description gives both as one URDF:
    xacro ~/ros2_ws/install/xarm_description/share/xarm_description/urdf/xarm_device.urdf.xacro \
        dof:=6 robot_type:=xarm add_gripper:=true > /tmp/xarm6.urdf
    .venv/bin/python -m spec2primitives.simulation.converters.urdf_to_mujoco /tmp/xarm6.urdf \
        ~/ros2_ws/install/xarm_description/share/xarm_description spec2primitives/resources/robot/xarm6
"""

import collections
import itertools
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np

from spec2primitives.settings import (
    GRIPPER_JOINT_INERTIA, GRIPPER_MOTOR_DAMPING, GRIPPER_MOTOR_STIFFNESS, MOTOR_DAMPING, MOTOR_STIFFNESS,
)
from spec2primitives.simulation.converters.display_meshes import coloured_parts, write_stl


def urdf_to_mujoco(urdf, package_folder, robot_folder, tool_urdf=None, tool_package_folder=None, tool_link=None, tool_turn="0 0 0"):
    """Write robot_folder/simulation/mujoco_model.xml, and put the meshes it names into robot_folder/simulation/meshes/.

    package_folder is the folder of the robot maker's ROS package, which the URDF calls "package://<its name>".
    The last four are for a tool, such as a gripper: its URDF, its maker's package folder, the robot's link
    it is put on, and how it is turned there (three angles in radians, as a URDF writes "rpy").
    """
    robot_folder = Path(robot_folder).resolve()
    model_folder = robot_folder / "simulation"  # what only the simulation needs. primitives.json is in robot_folder itself.
    (model_folder / "meshes").mkdir(parents=True, exist_ok=True)
    robot = read_urdf(urdf, package_folder, model_folder)
    if tool_urdf:
        tool = read_urdf(tool_urdf, tool_package_folder, model_folder)
        turn = np.zeros(4)
        mujoco.mju_euler2Quat(turn, [float(angle) for angle in tool_turn.split()], "XYZ")
        first_link = tool.worldbody.first_body()  # the tool's first link, which is fixed to the robot's link
        robot.body(tool_link).add_frame(quat=turn).attach_body(first_link, f"{tool.modelname}_", "")  # "rg2_" in front of the tool's names
    add_motors(robot, robot_folder)
    add_gripper_motor(robot)
    mark_controlled_point(robot, robot_folder)
    robot.compile()  # MuJoCo checks the robot, and stops here if something is wrong
    (model_folder / "mujoco_model.xml").write_text(robot.to_xml())


def read_urdf(urdf, package_folder, model_folder):
    """Read a URDF file as MuJoCo holds a model, and put the meshes it names into model_folder/meshes/."""
    model = mujoco.MjSpec.from_file(str(urdf))  # MuJoCo leaves out the meshes that are only for display
    for mesh in model.meshes:
        inside = mesh.file.split("/", 3)[3]  # "package://ur_description/meshes/ur5e/collision/base.stl" becomes "meshes/ur5e/collision/base.stl"
        name = Path(inside).name             # "base.stl"
        shutil.copy(Path(package_folder) / inside, model_folder / "meshes" / name)
        mesh.file = name
    for shape in model.geoms:
        shape.group = 3  # MuJoCo's group for the shapes that collide and are not shown
    for link in model.bodies:
        if link.joints and link.mass == 0:
            # A link that a joint moves must have a mass in MuJoCo. A URDF can hold one that has none and only
            # stands for a number, as the RG2's finger_width stands for how far it is open. It gets one gram.
            link.mass, link.inertia, link.explicitinertial = 0.001, [1e-6, 1e-6, 1e-6], True
            link.ipos, link.iquat = [0, 0, 0], [1, 0, 0, 0]  # the mass is at the link's own origin, unturned
    add_display_meshes(model, urdf, package_folder, model_folder / "meshes")
    model.modelfiledir = str(model_folder)  # where the model file will be
    model.meshdir = "meshes"                # so the meshes are found beside it
    model.compiler.fusestatic = False       # keep the links that have no joint, such as tool0
    model.compiler.discardvisual = False    # keep the shapes that are only shown
    return model


def add_motors(robot, robot_folder):
    """Give each joint of the arm a motor that pulls it toward a target angle. The motor has its joint's name.

    The simulation sets the target. A motor cannot push harder than the maker's limit for its joint,
    which MuJoCo has taken from the URDF.
    """
    facts = json.loads((robot_folder / "primitives.json").read_text())
    for name in facts["facts"]["joint_names"]["value"]:
        joint = name.removeprefix(facts["resource"] + "_")  # "xarm6_joint1" in primitives.json is "joint1" in the URDF
        motor = robot.add_actuator(name=joint, target=joint, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        motor.set_to_position(kp=MOTOR_STIFFNESS, kv=MOTOR_DAMPING)
    # MuJoCo leaves out the collision between a link and the link it is jointed to, but not when that link
    # stands still, as a robot's base does. The UR5e's base and its first link overlap and held its first joint.
    first = robot.joint(facts["facts"]["joint_names"]["value"][0].removeprefix(facts["resource"] + "_")).parent  # the first link that moves
    robot.add_exclude(bodyname1=first.parent.name, bodyname2=first.name)


def add_gripper_motor(robot):
    """Give the gripper one motor, on the joint that most of its other joints follow. The motor has that joint's name.

    A maker's URDF says which joint of a gripper follows which ("mimic"), and MuJoCo keeps each as a tie
    between the two joints. A tie is not rigid, and the gripper needs two more things to move as one:
    its finger links do not collide with each other (their collision meshes overlap where the real links
    are pinned together), and each tied joint gets some inertia, as a finger link alone is very light.
    """
    ties = list(robot.equalities)  # each says: the joint name1 follows the joint name2
    if not ties:
        return  # no gripper
    followed = collections.Counter(tie.name2 for tie in ties)
    most_followed = max(followed, key=followed.get)  # "rg2_finger_joint" for the RG2, "drive_joint" for the xArm Gripper
    motor = robot.add_actuator(name=most_followed, target=most_followed, trntype=mujoco.mjtTrn.mjTRN_JOINT)
    motor.set_to_position(kp=GRIPPER_MOTOR_STIFFNESS, kv=GRIPPER_MOTOR_DAMPING)  # weaker than an arm's motor: see settings.py
    tied = {tie.name1 for tie in ties} | {tie.name2 for tie in ties}
    for name in tied:
        robot.joint(name).armature = GRIPPER_JOINT_INERTIA  # "armature" is MuJoCo's word for inertia added at a joint
    fingers = [link.name for link in robot.bodies if link.geoms and any(joint.name in tied for joint in link.joints)]
    for one, other in itertools.combinations(fingers, 2):
        robot.add_exclude(bodyname1=one, bodyname2=other)


def mark_controlled_point(robot, robot_folder):
    """Mark the point of the robot that a Cartesian movement moves, as "controlled_point".

    primitives.json names the link whose origin it is. The simulation finds the mark by its name.
    """
    facts = json.loads((robot_folder / "primitives.json").read_text())
    named = facts["facts"]["controlled_point"]["value"].split()[0]  # "ur5e_tool0" of "ur5e_tool0 (the tool flange)"
    link = named.removeprefix(facts["resource"] + "_")              # "tool0" in the URDF
    robot.body(link).add_site(name="controlled_point")              # "site" is MuJoCo's word for a mark on a link


def add_display_meshes(robot, urdf, package_folder, meshes_folder):
    """Add each link's display mesh to the model: one STL file and one shape for each of its colours.

    The shapes are for showing only: they are in MuJoCo's group 2, and nothing collides with them.
    A maker gives a display mesh as a Collada file (.dae) with its colours inside, or as an STL file
    with its one colour written in the URDF: with the shape, or once at the top under a name such as "White".
    """
    added = set()  # the meshes already in the model: two links can have the same display mesh
    whole = ET.parse(urdf).getroot()
    for link in whole.findall("link"):
        for display in link.findall("visual"):
            inside = display.find("geometry/mesh").get("filename").split("/", 3)[3]  # "meshes/ur5e/visual/base.dae"
            position = [float(number) for number in display.find("origin").get("xyz").split()]
            angles = [float(number) for number in display.find("origin").get("rpy").split()]
            turn = np.zeros(4)
            mujoco.mju_euler2Quat(turn, angles, "XYZ")  # a URDF gives a turn as three angles, MuJoCo takes a quaternion
            if inside.endswith(".dae"):
                parts = coloured_parts(Path(package_folder) / inside)
            else:
                colour = display.find("material/color")
                if colour is None:  # only the colour's name is with the shape
                    colour = whole.find(f"material[@name='{display.find('material').get('name')}']/color")
                parts = {tuple(float(part) for part in colour.get("rgba").split()): None}
            for number, (colour, corners) in enumerate(parts.items()):
                name = f"{Path(inside).stem}_display_{number}"  # "base_display_0"
                if name not in added:
                    if corners is None:
                        shutil.copy(Path(package_folder) / inside, meshes_folder / f"{name}.stl")  # an STL file is taken as it is
                    else:
                        write_stl(meshes_folder / f"{name}.stl", corners)
                    robot.add_mesh(name=name, file=f"{name}.stl")
                    added.add(name)
                robot.body(link.get("name")).add_geom(
                    type=mujoco.mjtGeom.mjGEOM_MESH, meshname=name, pos=position, quat=turn,
                    rgba=colour, contype=0, conaffinity=0, group=2,
                )


if __name__ == "__main__":
    urdf_to_mujoco(*sys.argv[1:])
