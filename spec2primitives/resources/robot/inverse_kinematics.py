"""Inverse kinematics: the joint angles that put a robot's controlled point at a wanted place.

From the joint angles MuJoCo works out where the point is. The other way round
has no formula that fits every robot, so the angles are found by correcting them
a few times: see how far the point is from the wanted place, ask MuJoCo how the
point moves when each joint turns a little (the Jacobian), and turn the joints
by what closes the gap.
"""

import mujoco
import numpy as np

from spec2primitives.settings import INVERSE_KINEMATICS_DAMPING, INVERSE_KINEMATICS_TOLERANCE, INVERSE_KINEMATICS_TRIES


def joint_angles(model, trial, point, joints, position, rotation):
    """Return the angles of these joints that put the point at this position, turned as this rotation says, or None.

    trial is a state of the model that is used for trying angles: it holds the angles to begin from, and it is changed.
    point is the number of the controlled point's mark, joints are the numbers of the arm's joints.
    position is [x, y, z] in metres and rotation a quaternion, both in the scene's frame.
    None means that the point does not get there in INVERSE_KINEMATICS_TRIES corrections, or only with a joint
    turned further than it turns.
    """
    places = model.jnt_qposadr[joints]  # where each joint's angle is in the state
    columns = model.jnt_dofadr[joints]  # which column of the Jacobian each joint has
    jacobian = np.zeros((6, model.nv))  # how the point's x, y, z (rows 0 to 2) and its rotation about x, y, z (rows 3 to 5) change with each joint
    gap = np.zeros(6)                   # what is missing: x, y, z in metres, then the rotation about x, y, z in radians
    now, back, turn = np.zeros(4), np.zeros(4), np.zeros(4)  # quaternions
    for _ in range(INVERSE_KINEMATICS_TRIES):
        mujoco.mj_kinematics(model, trial)  # where each link is at the trial angles
        mujoco.mj_comPos(model, trial)      # MuJoCo needs this before it gives a Jacobian
        gap[:3] = position - trial.site_xpos[point]
        mujoco.mju_mat2Quat(now, trial.site_xmat[point])
        mujoco.mju_negQuat(back, now)
        mujoco.mju_mulQuat(turn, rotation, back)  # the turn from the point's rotation now to the wanted one
        mujoco.mju_quat2Vel(gap[3:], turn, 1)     # the same turn, as a rotation about x, y, z
        if np.linalg.norm(gap) < INVERSE_KINEMATICS_TOLERANCE:
            angles = trial.qpos[places]
            low, high = model.jnt_range[joints].T
            return angles.tolist() if ((low <= angles) & (angles <= high)).all() else None
        mujoco.mj_jacSite(model, trial, jacobian[:3], jacobian[3:], point)
        arm = jacobian[:, columns]  # the columns of the arm's joints
        # The correction that closes the gap (damped least squares). Without the damping it would be the exact
        # answer for a small gap, and it would grow without end where the arm is stretched out.
        trial.qpos[places] += arm.T @ np.linalg.solve(arm @ arm.T + INVERSE_KINEMATICS_DAMPING * np.eye(6), gap)
    return None
