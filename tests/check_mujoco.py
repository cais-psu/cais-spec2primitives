"""Code step 19 check: MuJoCo loads the UR5e's model without a window.

The model is compared with the facts in the UR5e's primitives.json:
1. the arm's joints, the first six, are the joint_names
2. no joint turns further than its joint_range
3. it has tool0, the controlled_point
4. with every joint at zero the arm is stretched out level, and tool0 is
   then the reach away from the axis of the base
5. one second of simulated time runs
6. the gripper is on tool0 (code step 39): its seven joints come after the arm's,
   and six ties make the six finger joints follow the first, finger_width
7. each joint of the arm has a motor (code step 42), which has its joint's name
8. the gripper has one motor (code step 43), on the joint that most of its other joints follow
9. tool0 has the mark "controlled_point" (code step 45), which the simulation moves along x, y and z

Run from the repository folder:  .venv/bin/python -m tests.check_mujoco
It makes no LLM call.
"""

import json
import math
import sys
import time
from pathlib import Path

import mujoco

ROBOT = Path("spec2primitives/resources/robot/ur5e")


def check():
    facts = json.loads((ROBOT / "primitives.json").read_text())["facts"]
    model = mujoco.MjModel.from_xml_path(str(ROBOT / "simulation" / "mujoco_model.xml"))  # the robot: its links, joints and meshes
    data = mujoco.MjData(model)     # the state: the joint angles, where each link is, the time
    mujoco.mj_forward(model, data)  # work out where each link is, without letting time pass

    joints = [model.joint(number) for number in range(6)]                    # the arm's joints
    gripper = [model.joint(number).name for number in range(6, model.njnt)]  # the gripper's joints
    motors = [model.actuator(number) for number in range(model.nu)]
    on = model.body(model.body("rg2_onrobot_base_link").parentid[0]).name    # the link the gripper is on
    turns = [math.degrees(joint.range[1]) for joint in joints]         # how far each joint turns, in degrees
    allowed = [float(text.strip("±°")) for text in facts["joint_range"]["value"]]
    links = [model.body(number).name for number in range(model.nbody)]
    x, y, z = data.body("tool0").xpos                                  # in metres, from the middle of the base
    from_axis = math.hypot(x, y)
    reach = float(facts["reach"]["value"].split()[0]) / 1000           # "850 mm" becomes 0.85

    began = time.perf_counter()
    while data.time < 1.0:
        mujoco.mj_step(model, data)  # let one time step pass, 0.002 s
    took = time.perf_counter() - began

    for joint, turn, limit in zip(joints, turns, allowed):
        print(f"  {joint.name}: ±{turn:.0f}° in the model, ±{limit:.0f}° in primitives.json")
    print(f"  tool0 at zero: x {x:.4f}, y {y:.4f}, z {z:.4f} m; {from_axis * 1000:.1f} mm from the axis, reach {reach * 1000:.0f} mm")
    print(f"  one simulated second took {took:.3f} s, {1 / took:.0f} times faster than real time")
    print(f"  the gripper is on {on}; its joints: {', '.join(gripper)}; {model.neq} ties")
    print(f"  {len(motors)} motors: {', '.join(motor.name for motor in motors)}")
    print()
    results = {
        "1. the arm's joints are the joint_names": [joint.name for joint in joints] == facts["joint_names"]["value"],
        "2. no joint turns further than its joint_range": all(turn <= limit + 0.01 for turn, limit in zip(turns, allowed)),
        "3. the model has tool0": "tool0" in links and "tool0" in facts["controlled_point"]["value"],
        "4. stretched out, tool0 is the reach from the axis": abs(from_axis - reach) < 0.001,
        "5. one second of simulated time runs": all(math.isfinite(angle) for angle in data.qpos) and not any(data.warning.number),
        "6. the gripper is on tool0, its seven joints tied to one": on == "tool0" and len(gripper) == 7
        and gripper[0] == "rg2_finger_width" and all(name.startswith("rg2_") for name in gripper) and model.neq == 6,
        "7. each joint of the arm has a motor": all(motor.name == joint.name and motor.trnid[0] == joint.id for motor, joint in zip(motors, joints)),
        "8. the gripper has one motor, on rg2_finger_joint": len(motors) == 7 and motors[6].name == "rg2_finger_joint"
        and motors[6].trnid[0] == model.joint("rg2_finger_joint").id,
        "9. tool0 has the mark controlled_point": model.nsite == 1
        and model.body(model.site("controlled_point").bodyid[0]).name == "tool0",
    }
    for name, passed in results.items():
        print("passed" if passed else "FAILED", "-", name)
    return all(results.values())


sys.exit(0 if check() else 1)
