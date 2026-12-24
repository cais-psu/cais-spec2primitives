"""The settings of the framework, in one place.

To change a setting, change its value here. No other file has to change.
"""

# The LLM
LLM_MODEL = "claude-haiku-5-5"  # the model every agent's LLM is
LLM_EFFORT = "medium"  # how much the LLM thinks before it answers, from "low" up to "max"
MAX_TOKENS = 16000  # the most the LLM may write for one answer, its thinking included

# The agents
CCA_JID = "cca@localhost"  # the central controller agent (CCA), which every agent registers with
MEMORY_LENGTH = 10  # how many exchanges (a message and its answer) an agent remembers
ANSWER_WAIT = 60  # how many seconds an agent waits for another agent's answer
MAX_ASKS = 3  # how many times an LLM can ask other agents before it has to answer

# The simulation
SIMULATION_MODEL = "spec2primitives/simulation/scene/scene.xml"  # the model MuJoCo loads: the scene, which names each robot's model
SIMULATION_TICK = 0.02  # seconds of real time between two rounds of steps

# Inverse kinematics: finding the joint angles that put a robot's controlled point at a wanted place,
# by correcting the angles a few times.
INVERSE_KINEMATICS_TRIES = 20  # how many corrections are tried before the place counts as out of reach
INVERSE_KINEMATICS_TOLERANCE = 1e-7  # how close is close enough: what is missing in position (m) and in rotation (rad), taken together
INVERSE_KINEMATICS_DAMPING = 1e-4  # keeps a correction small where the arm is stretched out, where a small
                                   # movement of the point would take a large one of the joints

# The motors of a robot's joints in the simulation: one on each arm joint, one on each gripper.
# A motor pulls its joint toward a target angle.
MOTOR_STIFFNESS = 2000  # how hard it pulls for each radian the joint is away from the target, in N m per rad
MOTOR_DAMPING = 400  # how hard it brakes the joint for each radian per second it turns, in N m s per rad
GRIPPER_MOTOR_STIFFNESS = 20  # the same two for a gripper's motor. A gripper's joints are far lighter than an arm's:
GRIPPER_MOTOR_DAMPING = 2     # with the arm's values the motor's joint was braked so hard that the other finger
                              # joints, which follow it, shot ahead of it and came back
GRIPPER_JOINT_INERTIA = 0.005  # what each finger joint of a gripper adds to its link's own inertia, in kg m2;
                               # a finger link alone is so light that it does not keep up with the gripper's motor
