"""The agent of a robot arm, such as the UR5e or the xArm 6.

For now it is a ResourceAgent with nothing added. Later it will run its
primitives through the controllers in spec2primitives/resources/robot/<robot>/.
"""

from spec2primitives.agents.resource_agent.resource_agent import ResourceAgent


class RobotAgent(ResourceAgent):
    """The agent of one robot arm."""
