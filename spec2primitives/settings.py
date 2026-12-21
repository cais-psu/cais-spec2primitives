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
SIMULATION_MODEL = "spec2primitives/simulation/scene.xml"  # the model MuJoCo loads: the scene, which names each robot's model
SIMULATION_TICK = 0.02  # seconds of real time between two rounds of steps

# The motors of a robot's joints in the simulation: one on each arm joint, one on each gripper.
# A motor pulls its joint toward a target angle.
MOTOR_STIFFNESS = 2000  # how hard it pulls for each radian the joint is away from the target, in N m per rad
MOTOR_DAMPING = 400  # how hard it brakes the joint for each radian per second it turns, in N m s per rad
GRIPPER_JOINT_INERTIA = 0.005  # what each finger joint of a gripper adds to its link's own inertia, in kg m2;
                               # a finger link alone is so light that it does not keep up with the gripper's motor
