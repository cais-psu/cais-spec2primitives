"""The simulation: the one place where MuJoCo runs.

It loads the scene, lets simulated time pass while it is started, and tells
what each shape of the scene is and where it is. The control page starts and
stops it and draws the shapes. It starts in the pose the scene names. Each arm
joint and each gripper has a motor, whose target is the angle its joint starts
at, so the robots hold that pose when time passes. A joint moves when its
motor's target is set to another angle. A robot's controlled point moves along
x, y and z when its arm's motors are set to the angles that resources/robot/inverse_kinematics.py finds.
"""

import asyncio
import time
from pathlib import Path

import mujoco
import numpy as np

from spec2primitives.resources.robot.inverse_kinematics import joint_angles
from spec2primitives.settings import SIMULATION_MODEL, SIMULATION_TICK

# The kinds of shapes the control page can draw: MuJoCo's number for each kind, and the page's word for it.
KINDS = {
    int(mujoco.mjtGeom.mjGEOM_MESH): "mesh",
    int(mujoco.mjtGeom.mjGEOM_BOX): "box",
    int(mujoco.mjtGeom.mjGEOM_CYLINDER): "cylinder",
}


class Simulation:
    def __init__(self, model_file=SIMULATION_MODEL):
        self.model = mujoco.MjModel.from_xml_path(str(model_file))  # the scene: the floor, the table, the robot
        self.data = mujoco.MjData(self.model)  # the state: the joint angles, where each link is, the time
        self.trial = mujoco.MjData(self.model)  # a second state, for trying joint angles without moving a robot
        self.reset()                           # every joint at its start angle
        # The shapes that are shown are those in MuJoCo's group 2. A link's collision mesh, in group 3, is not drawn.
        self.shown = [
            geom for geom in range(self.model.ngeom)
            if self.model.geom_group[geom] == 2 and self.model.geom_type[geom] in KINDS
        ]
        self.task = None  # the loop that lets time pass; None while the simulation is stopped

    @property
    def running(self):
        return self.task is not None

    @property
    def time(self):
        """The simulated time, in seconds."""
        return self.data.time

    def start(self):
        if self.task is None:
            self.task = asyncio.create_task(self.run())

    def stop(self):
        if self.task is not None:
            self.task.cancel()
            self.task = None

    def reset(self):
        """Put every joint back to its start angle and the time back to 0. A started simulation goes on from there."""
        mujoco.mj_resetDataKeyframe(self.model, self.data, 0)  # the start angles are the scene's first key, "home"
        motor_joints = self.model.actuator_trnid[:, 0]         # for each motor, the joint it is on
        self.data.ctrl[:] = self.data.qpos[self.model.jnt_qposadr[motor_joints]]  # each motor's target is its joint's start angle
        mujoco.mj_forward(self.model, self.data)               # work out where each link is, without letting time pass

    def motors(self):
        """Return what each motor is, in the model's order.

        "name": the name of the joint the motor is on, with its robot's name in front, as the scene puts it.
        "robot": that robot's name. "gripper": True for a gripper's motor, the one other joints are tied to.
        "range": how far the joint turns, and "start": the angle it starts at, in radians.
        """
        motors = []
        for motor in range(self.model.nu):
            joint = self.model.actuator_trnid[motor, 0]  # the joint the motor is on
            name = self.model.actuator(motor).name
            motors.append({
                "name": name,
                "robot": name.split("_")[0],
                "gripper": bool(joint in self.model.eq_obj2id),
                "range": self.model.jnt_range[joint].tolist(),
                "start": float(self.model.key_qpos[0][self.model.jnt_qposadr[joint]]),
            })
        return motors

    def angle(self, motor):
        """Return the angle that the joint of the motor with this name is at now, in radians."""
        return float(self.data.joint(motor).qpos[0])

    def target(self, motor):
        """Return the angle that the motor with this name pulls its joint toward, in radians."""
        return float(self.data.actuator(motor).ctrl[0])

    def set_target(self, motor, angle):
        """Set the angle that the motor with this name pulls its joint toward, kept within how far the joint turns."""
        low, high = self.model.joint(motor).range
        self.data.actuator(motor).ctrl = min(max(angle, low), high)

    def controlled_point(self, robot):
        """Return where a robot's controlled point is now: [x, y, z] in metres, in the scene's frame."""
        return self.data.site(robot + "_controlled_point").xpos.tolist()

    def move_controlled_point(self, robot, movement):
        """Move a robot's controlled point by movement, [x, y, z] in metres in the scene's frame, without turning it.

        Sets the targets of the arm's motors to the angles that put the point there, and returns True.
        Returns False, and sets nothing, if the arm does not reach there.
        """
        point = self.model.site(robot + "_controlled_point").id
        arm = [motor["name"] for motor in self.motors() if motor["robot"] == robot and not motor["gripper"]]
        joints = [self.model.joint(name).id for name in arm]
        # Begin where the motors pull the arm to, not where the arm is: it hangs a little lower, and may be on its way.
        self.trial.qpos[:] = self.data.qpos
        self.trial.qpos[self.model.jnt_qposadr[joints]] = [self.target(name) for name in arm]
        mujoco.mj_kinematics(self.model, self.trial)
        position = self.trial.site_xpos[point] + movement
        rotation = np.zeros(4)
        mujoco.mju_mat2Quat(rotation, self.trial.site_xmat[point])
        angles = joint_angles(self.model, self.trial, point, joints, position, rotation)
        if angles is None:
            return False
        for name, angle in zip(arm, angles):
            self.set_target(name, angle)
        return True

    async def run(self):
        """Let simulated time pass as fast as real time: every SIMULATION_TICK, take the steps for the real time that went by."""
        step = self.model.opt.timestep  # the simulated time of one step, 0.002 s
        before = time.monotonic()
        owed = 0.0  # the real time that went by and is not simulated yet
        while True:
            await asyncio.sleep(SIMULATION_TICK)
            now = time.monotonic()
            owed += min(now - before, 0.1)  # at most 0.1 s at once, should the program have been busy
            before = now
            while owed >= step:
                mujoco.mj_step(self.model, self.data)
                owed -= step

    def shapes(self):
        """Return what each shown shape is, in the order colours() and poses() use.

        A mesh is {"kind": "mesh", "file": its file, "scale": what the file's three lengths are multiplied by to be metres}.
        A box is {"kind": "box", "size": its three sides}.
        A cylinder is {"kind": "cylinder", "radius": ..., "length": ...}; it stands along its own z. All in metres.
        """
        files = bytes(self.model.paths)  # the files' paths, one after the other, each ended by a zero byte
        shapes = []
        for geom in self.shown:
            kind = KINDS[self.model.geom_type[geom]]
            half = self.model.geom_size[geom].tolist()  # MuJoCo keeps half of each length
            if kind == "mesh":
                mesh = self.model.geom_dataid[geom]
                start = self.model.mesh_pathadr[mesh]
                file = Path(files[start:files.index(b"\0", start)].decode())
                shapes.append({"kind": kind, "file": file, "scale": self.model.mesh_scale[mesh].tolist()})
            elif kind == "box":
                shapes.append({"kind": kind, "size": [2 * side for side in half]})
            else:
                shapes.append({"kind": kind, "radius": half[0], "length": 2 * half[1]})
        return shapes

    def colours(self):
        """Return the colour of each shape, as a web page writes a colour: "#" and two letters each for red, green and blue."""
        return ["#" + "".join(f"{round(255 * part):02x}" for part in self.model.geom_rgba[geom][:3]) for geom in self.shown]

    def poses(self):
        """Return where each shape is now: its position [x, y, z] in metres, and its rotation as a 3x3 matrix.

        A box's and a cylinder's position is its middle. A mesh's is where its file's origin is:
        when MuJoCo loads a mesh it moves and turns it, so that its origin is its centre of mass
        (mesh_pos and mesh_quat). That is undone here, so that the file can be drawn as it is.
        """
        poses = []
        for geom in self.shown:
            position = self.data.geom_xpos[geom]
            rotation = self.data.geom_xmat[geom].reshape(3, 3)
            if self.model.geom_type[geom] == mujoco.mjtGeom.mjGEOM_MESH:
                mesh = self.model.geom_dataid[geom]
                turned = np.zeros(9)
                mujoco.mju_quat2Mat(turned, self.model.mesh_quat[mesh])
                rotation = rotation @ turned.reshape(3, 3).T
                position = position - rotation @ self.model.mesh_pos[mesh]
            poses.append((position.tolist(), rotation.tolist()))
        return poses
