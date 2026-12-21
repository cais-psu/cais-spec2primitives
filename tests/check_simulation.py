"""Code step 20 check: the simulation starts, stops and is reset.

1. a new simulation is stopped, at time 0
2. its shapes are the display parts of the UR5e with its RG2 (27, code steps 24 and 39)
   and of the xArm 6 with its gripper (14, code step 40), and the two tables, a top
   and four legs each (code steps 38 and 40): each has a colour, each mesh file is
   there, and no collision mesh is among them
3. the robots stand where the scene puts them, each turned half a turn:
   the UR5e at (0, 0.50, 1.021), the xArm 6 at (0, -0.50, 1.021)
4. each table's top is 1.5 m by 0.8 m by 0.03 m, 1.0 m high, at y = 0.40 and y = -0.40
5. the simulation starts in the scene's home pose: each robot's tool points
   straight down, over its own table, and both grippers are open
6. started, simulated time passes as fast as real time, and the robots hold that pose (code steps 42 and 43):
   no joint, of an arm or of a gripper, is more than 0.02 rad from its start angle (0.02 m for the RG2's width),
   and no tool more than 10 mm from its place
7. stopped, time stands still
8. reset, the time is 0 and every joint is at its start angle again
9. each gripper closes and opens with its one motor (code step 43): with the motor's target at the closed end
   of its joint's range, then at the start angle again, the joint gets there, and each time the gripper's
   other joints are where their ties to it say, within 0.02 rad
10. a joint moves when its motor's target is set (code step 44): motors() lists the fourteen motors, one gripper's
    for each robot; each arm's first joint, its target set 0.2 rad further, is within 0.02 rad of it 1.5 s later;
    and a target beyond how far a joint turns is kept at the end of its range

Run from the repository folder:  .venv/bin/python -m tests.check_simulation
It makes no LLM call and takes about eight seconds.
"""

import asyncio
import math
import sys

from spec2primitives.simulation.simulation import Simulation

HALF_A_TURN = [[-1, 0, 0], [0, -1, 0], [0, 0, 1]]
TABLE_TOP = 1.015  # the height of a table's upper face, in metres
GRIPPER_MOTORS = ["ur5e_rg2_finger_joint", "xarm6_drive_joint"]  # a motor has the name of the joint it is on
FIRST_JOINTS = ["ur5e_shoulder_pan_joint", "xarm6_joint1"]  # each arm's first joint, and its motor


def close(numbers, expected):
    """True if every number is within a tenth of a millimetre of the expected one."""
    return all(abs(number - wanted) < 0.0001 for number, wanted in zip(numbers, expected))


def points_down_over(tool, low, high):
    """True if a tool points straight down, above the tables, with its y between low and high."""
    return tool.xmat.reshape(3, 3)[2, 2] < -0.999 and abs(tool.xpos[0]) < 0.75 and low < tool.xpos[1] < high and tool.xpos[2] > TABLE_TOP


def ties_off(simulation):
    """The furthest that a joint which follows another is from what its tie says (c0 + c1 times the other joint), in radians."""
    model, angles = simulation.model, simulation.data.qpos
    return max(
        abs(angles[model.jnt_qposadr[model.eq_obj1id[tie]]] - model.eq_data[tie][0] - model.eq_data[tie][1] * angles[model.jnt_qposadr[model.eq_obj2id[tie]]])
        for tie in range(model.neq)
    )


async def check():
    simulation = Simulation()
    new = (simulation.running, simulation.time)
    shapes = simulation.shapes()
    colours = simulation.colours()
    poses = simulation.poses()
    files = [shape["file"] for shape in shapes if shape["kind"] == "mesh"]
    of = {robot: [file for file in files if file.parts[-3] == robot] for robot in ("ur5e", "xarm6")}  # each robot's files
    at = {"/".join(shape["file"].parts[-3:]): pose for shape, pose in zip(shapes, poses) if shape["kind"] == "mesh"}
    ur5e_at, ur5e_turn = at["ur5e/meshes/base_display_0.stl"]
    xarm6_at, xarm6_turn = at["xarm6/meshes/link_base_display_0.stl"]
    tops = [(shape["size"], position) for shape, (position, turn) in zip(shapes, poses) if shape["kind"] == "box"]
    legs = [shape for shape in shapes if shape["kind"] == "cylinder"]
    home = [float(angle) for angle in simulation.data.qpos]
    tools = simulation.data.body("ur5e_tool0"), simulation.data.body("xarm6_link_eef")
    tools_down = points_down_over(tools[0], 0, 0.8) and points_down_over(tools[1], -0.8, 0)
    opened = float(simulation.data.joint("ur5e_rg2_finger_width").qpos[0]), float(simulation.data.joint("xarm6_drive_joint").qpos[0])
    places = [tool.xpos.copy() for tool in tools]  # where each tool is in the home pose

    simulation.start()
    await asyncio.sleep(2)
    started = (simulation.running, simulation.time)
    held = [float(angle) for angle in simulation.data.qpos]
    turned = max(abs(now - before) for now, before in zip(held, home))  # the joint furthest from its start angle
    moved = [math.dist(tool.xpos, place) for tool, place in zip(tools, places)]  # how far each tool is from its place, in metres
    gripper_joints = [simulation.data.joint(name) for name in GRIPPER_MOTORS]
    open_at = [float(joint.qpos[0]) for joint in gripper_joints]
    closed_at = [float(simulation.model.joint(name).range[1]) for name in GRIPPER_MOTORS]  # closed is the upper end of the joint's range
    for name, target in zip(GRIPPER_MOTORS, closed_at):
        simulation.set_target(name, target)
    await asyncio.sleep(1.5)
    closed = [float(joint.qpos[0]) for joint in gripper_joints], ties_off(simulation)
    for name, target in zip(GRIPPER_MOTORS, open_at):
        simulation.set_target(name, target)
    await asyncio.sleep(1.5)
    reopened = [float(joint.qpos[0]) for joint in gripper_joints], ties_off(simulation)
    motors = simulation.motors()
    sent_to = [simulation.target(name) + 0.2 for name in FIRST_JOINTS]
    for name, target in zip(FIRST_JOINTS, sent_to):
        simulation.set_target(name, target)
    await asyncio.sleep(1.5)
    got_to = [simulation.angle(name) for name in FIRST_JOINTS]
    simulation.set_target("xarm6_drive_joint", 5.0)  # further than the joint turns, which is 0.85 rad
    kept_at = simulation.target("xarm6_drive_joint")
    simulation.stop()
    stopped_at = simulation.time
    await asyncio.sleep(0.5)
    stopped = (simulation.running, simulation.time)
    simulation.reset()

    print(f"  {len(shapes)} shapes: {len(of['ur5e'])} meshes of the UR5e, {len(of['xarm6'])} of the xArm 6, {len(tops)} boxes, {len(legs)} cylinders")
    print(f"  home pose: the UR5e's tool at {[round(float(part), 3) for part in tools[0].xpos]} m, the xArm 6's at {[round(float(part), 3) for part in tools[1].xpos]} m")
    print(f"  after 2 s started: time {started[1]:.2f} s; the joint furthest from its start angle is {turned:.4f} rad from it;")
    print(f"  the UR5e's tool is {moved[0] * 1000:.1f} mm from its place, the xArm 6's {moved[1] * 1000:.1f} mm")
    print(f"  grippers: closed, their motors' joints at {[round(angle, 3) for angle in closed[0]]} rad of {[round(angle, 3) for angle in closed_at]}, ties off by {closed[1]:.4f} rad;")
    print(f"  opened again, at {[round(angle, 3) for angle in reopened[0]]} rad of {[round(angle, 3) for angle in open_at]}, ties off by {reopened[1]:.4f} rad")
    print(f"  first joints: sent to {[round(angle, 3) for angle in sent_to]} rad, at {[round(angle, 3) for angle in got_to]} rad 1.5 s later; a target of 5.0 rad was kept at {kept_at:.2f}")
    print(f"  after 0.5 s stopped: time {stopped[1]:.2f} s; after the reset: time {simulation.time:.2f} s")
    print()
    results = {
        "1. a new simulation is stopped, at time 0": new == (False, 0.0),
        "2. the shapes are both robots' display parts, which are there, and the two tables, each with a colour": len(shapes) == len(colours) == 51
        and len(of["ur5e"]) == 27 and len(of["xarm6"]) == 14 and all(file.is_file() and "_display_" in file.name for file in files)
        and len(tops) == 2 and len(legs) == 8,
        "3. both robots stand where the scene puts them, turned half a turn": close(ur5e_at, [0, 0.50, 1.021])
        and close(xarm6_at, [0, -0.50, 1.021])
        and all(close(row, wanted) for turn in (ur5e_turn, xarm6_turn) for row, wanted in zip(turn, HALF_A_TURN)),
        "4. each table's top has its size and its place": all(close(size, [1.5, 0.8, 0.03]) for size, position in tops)
        and close(tops[0][1], [0, 0.40, 1.0]) and close(tops[1][1], [0, -0.40, 1.0]),
        "5. in the home pose each tool points down over its own table, and both grippers are open": tools_down and opened == (0.11, 0.0),
        "6. started, time passes as fast as real time and the robots hold their pose": started[0] and 1.9 < started[1] < 2.1
        and turned < 0.02 and max(moved) < 0.010,
        "7. stopped, time stands still": stopped == (False, stopped_at),
        "8. reset, the time is 0 and every joint is at its start angle": simulation.time == 0.0
        and close(simulation.data.qpos, home),
        "9. each gripper closes and opens with its one motor": all(abs(now - target) < 0.02 for now, target in zip(closed[0], closed_at))
        and closed[1] < 0.02 and all(abs(now - target) < 0.02 for now, target in zip(reopened[0], open_at)) and reopened[1] < 0.02,
        "10. a joint moves when its motor's target is set, and a target stays within how far the joint turns": len(motors) == 14
        and {motor["robot"] for motor in motors} == {"ur5e", "xarm6"}
        and [motor["name"] for motor in motors if motor["gripper"]] == GRIPPER_MOTORS
        and all(abs(now - target) < 0.02 for now, target in zip(got_to, sent_to)) and abs(kept_at - 0.85) < 0.0001,
    }
    for name, passed in results.items():
        print("passed" if passed else "FAILED", "-", name)
    return all(results.values())


sys.exit(0 if asyncio.run(check()) else 1)
