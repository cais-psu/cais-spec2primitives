# Resource primitives

Status: draft for review, 2026-12-04. This is step 1 of "Starting work" in the [README](README.md): what resource primitives means for NIST Task Board #1, with examples. Nothing here is implemented.

## Decisions (2026-12-04)

| Question | Decision |
| --- | --- |
| Level | A resource primitive is a single operation of one resource, such as moving the arm in joint or Cartesian space, or opening or closing the gripper. Pedersen et al. (2016) call this layer device primitives. This replaces the skill level chosen earlier the same day. |
| Source | Supplied. Each resource holds its own list of resource primitives, each with a description. The method selects from these lists and fills in parameters; it does not create resource primitives. If none fits a requirement, the requirement is reported as unmet. |
| Result | Ordered per part: for each part, an ordered list of resource primitives with their parameter values and the source of each value. |
| Gripper | Only `open_gripper` and `close_gripper`. `grasp_part`, `release_part`, `attach_part` and `detach_part` are left out; they served the old Gazebo simulation. The real UR5e has no attach operation: a part is held by the closed gripper, and in MuJoCo by contact. Grasping by contact alone has not yet been tested with the RG2 and the NIST parts. |
| UR5e list | Four resource primitives: `move_joints`, `move_cartesian`, `open_gripper`, `close_gripper` ([spec2primitives/resources/robot/ur5e/primitives.json](spec2primitives/resources/robot/ur5e/primitives.json)). `move_to_named_pose`, `move_relative` and `rotate_joint` are left out for now, since each is a special case of `move_joints` or `move_cartesian`; more may be added later. Speed parameters are dropped, the orientation of `move_cartesian` is required, and `close_gripper` has no width. |
| Positions | No camera. Where the board and the parts are in the cell comes from MuJoCo's known poses. `detect_parts` and the camera pipeline of `icra-2027` (`tools/rgb_d_cad_grounding/`) are left out. |

These settle three open decisions in the [conference scope](CONFERENCE_PAPER_SCOPE.md): "The definition and granularity of resource primitives", "Whether resource primitives are supplied, produced, or both" and "Whether the result includes an ordering of the resource primitives". The README and both scope documents were updated on 2026-12-04.

## Why this level

- **It matches the plant model's naming.** The plant model's `primitives` list already holds these operations under these names.
- **It matches the README's claim as written:** "without a hand-written `processPlan` or hand-written functions". The plant model's `functions` (`pick_approach`, `pick_grasp`, `place_approach`, `place_insert`, `move_home`) are hand-written sequences of primitives. The method derives such a sequence for each part instead.
- **What it costs.** Pedersen's skills act on objects. Device primitives act on coordinates: poses, joint angles and gripper positions. Every number in the result needs a source. See item 1 under "Open for review".

## Definition

A **resource primitive** is a single operation of one resource, with parameters that are coordinates or positions. The resource describes it once: what it needs beforehand, what it changes, and its values and limits (the wording of the conference scope).

Each part of this definition comes from Pedersen et al. (2016), [1-s2.0-S0736584515000575-main.pdf](references/literatures/1-s2.0-S0736584515000575-main.pdf), p. 285:

| Pedersen et al. (2016) | What it means here |
| --- | --- |
| "primitives are characterized as performing a single operation related to the robot system. Examples of primitives include opening the gripper, planning a motion of the robot arm to a certain configuration, …" | A resource primitive is one operation of one resource. |
| Fig. 4 names five device primitives: "Move Relative", "Move", "Close Gripper", "Open Gripper", "Search" | The plant model has a match for each: `move_relative`, `move_cartesian` and `move_joints`, `close_gripper`, `open_gripper`, `detect_parts`. |
| "Skills and primitives alike are implemented by expert system integrators" | Supplied: each resource's primitives are written once, with the resource. |
| "the place object skill is a combination of the primitives that move the arm, open the gripper and detect surfaces, which can be specified by the skill programmer" | In Pedersen's work a person specifies these combinations. Here the method derives them for each part. |

## What the plant model contains

[recovery_framework_gazebo.json](references/plant_models/recovery_framework_gazebo.json), `resource_programs.resources.ur5e-1`. The same lists appear for `ur5e-2` to `ur5e-4`. No name is changed here.

**`primitives`** (14):

- Seven are device primitives by this definition: `move_cartesian`, `move_joints`, `move_relative`, `move_to_named_pose`, `rotate_joint`, `open_gripper`, `close_gripper`. In the plant model, `move_joints` and `rotate_joint` carry `"recovery_selectable": false` with the note "The current UR5e Gazebo scene requires Cartesian arm motion." That note concerns the old Gazebo scene. The UR5e list keeps four of the seven (see "UR5e list" under Decisions).
- `detect_parts` matches Pedersen's "Search". Left out (see "Positions" under Decisions).
- Left out (see "Gripper" under Decisions): `grasp_part` and `release_part`, which the plant notes call "the visible composite" of `close_gripper` with `attach_part` and of `open_gripper` with `detach_part`; and `attach_part` and `detach_part`, which attach and detach the part in simulation.
- `compute_pick_targets` and `compute_place_targets` calculate poses. They are not operations of the robot (item 1 under "Open for review").

**`functions`** (5) are hand-written sequences of the `primitives`. Laid out in order, they give one hand-written sequence for a pick and place (Example 3). It can serve as a reference result, the way the order's `processPlan` does.

## Examples

All three use `ur5e-1` and copy only what the plant model states. What it does not state is left for step 2.

### Example 1: `move_cartesian`

- **Parameters:** `x`, `y`, `z`, `qx`, `qy`, `qz`, `qw`, `speed` (from the `steps` that use it).
- **Needs beforehand, changes, values and limits:** not stated for the primitive itself. The functions' `effects` set `position` after a move. Limits such as speeds are elsewhere, for example `safety_preparation.resources.ur5e-1`.

### Example 2: `open_gripper` and `close_gripper`

- **Parameters:** `open_gripper` has none (`params` is `{}` in `pick_approach`). Inside `grasp_part`, `close_gripper` is given a `position`, taken from `gripper_close_position`.
- **Changes:** the functions' `effects` set `gripper_state` to `open` or `closed`. Whether a part is then held depends on where the gripper is when it closes.

### Example 3: one pick and place, from the plant's `functions`

| # | Function | Step | Primitive | Where the values come from |
| --- | --- | --- | --- | --- |
| 1 | `pick_approach` | `move_to_origin_resource_location` | `move_to_named_pose` | parameter `origin_resource_location` |
| 2 | | `detect_parts` | `detect_parts` | parameter `part_name` |
| 3 | | `compute_pick_targets` | `compute_pick_targets` | `part_name`, `product_geometry`, step 2 |
| 4 | | `open_gripper` | `open_gripper` | none |
| 5 | | `move_above_part` | `move_cartesian` | `approach_pose` from step 3 |
| 6 | | `descend` | `move_cartesian` | `target_pose` from step 3 |
| 7 | `pick_grasp` | `grasp_part` | `grasp_part` | `gripper_close_position` from step 3 |
| 8 | | `retreat_from_source` | `move_cartesian` | `access_retreat_pose` from step 3 |
| 9 | | `lift` | `move_relative` | `travel_z` from step 3, minus the current `z` |
| 10 | `place_approach` | `move_to_destination_location` | `move_to_named_pose` | parameter `destination_location` |
| 11 | | `compute_place_targets` | `compute_place_targets` | `part_name`, `product_geometry`, `destination_location`, results of step 3 |
| 12 | | `move_above_destination` | `move_cartesian` | `approach_pose` from step 11 |
| 13 | | `descend` | `move_cartesian` | `target_pose` from step 11 |
| 14 | `place_insert` | `seat_part` | `move_cartesian` | `insert_pose` from step 11 |
| 15 | | `release_part` | `release_part` | the held part |
| 16 | | `lift` | `move_relative` | `travel_z` from step 3, minus the current `z` |

Every coordinate in steps 5 to 16 comes from `compute_pick_targets` or `compute_place_targets`. Under the decisions above, step 7 becomes `close_gripper`, step 15 becomes `open_gripper`, and steps 2, 3 and 11 are not resource primitives.

## Open for review

1. **Who calculates the coordinates.** A pose for `move_cartesian` is built from several facts: where the board is in the cell, where the slot is on the board, the part's dimensions, the gripper's TCP offset and an approach height. Combining them takes frame and rotation arithmetic. The options:
   - **(a) A geometry function in the framework (recommended).** It is written once, is the same for every resource, and is not a resource primitive. The agent chooses the inputs (which part, which slot), each with its source, and the function does the arithmetic. Resources supply only facts, such as the TCP offset and gripper stroke. The approach height appears in no document, so it is supplied as a resource value or reported as missing.
   - **(b) The LLM works out the coordinates itself.** Arithmetic errors would go unnoticed, and "every value has a source" could not be checked.

   Where the facts come from:
   - **Where each slot is on the board** belongs to the product specification, but the NIST instructions show locations only in Figures 1 and 2, without numbers. Numbers exist in the board plate's CAD model, `GMC_Laser_Plate_Virtual.STL` (in `ros2/cais_lab_robotics/cad_models/` of `cais-spade-llm`). It is a mesh, so the hole centres have to be measured from it. The recovery framework's geometry file, `specification/products/geometry/assembly_board-v1.json`, does not use them: its `slots` are a hand-written 3×3 grid with round values (`SG` at [-0.1, 0.08], `MG` at [0.0, 0.08], …). Do not reuse it. The `icra-2027` Spec2Primitives code did not use that grid either. Its `tools/assembly_geometry.py` derives the target from CAD features placed by camera-observed poses: the part's bore circle is aligned with the target's circle, and the part's seat plane with the target plane.
   - **Where the board and the parts are in the cell** is not in the product specification. It comes from MuJoCo's known poses (see "Positions" under Decisions). For a later physical run, the board would be fixed in place and its position measured once, for example by touching reference points with the UR5e tool. The old physical setup used an ArUco marker instead (`assembly_board-v1_aruco_to_assembly_board-v1` in the same file). Parts can start in trays at known slots, as in the plant model's `Storage`.
2. **xArm 6.** [spec2primitives_workcell_profile.json](references/ontology/spec2primitives_workcell_profile.json) has `xarm6` `capableOf` `assembly`. The plant model has no `functions` or `primitives` for it. The manifest the profile points to, `robot_xarm6.json` on `icra-2027`, has `"functions": "auto"` and no written list; where "auto" is resolved has not been checked. Either a list is written for the xArm 6, or the conference paper uses the UR5e only. A list was drafted on 2026-12-06 in [spec2primitives/resources/robot/xarm6/primitives.json](spec2primitives/resources/robot/xarm6/primitives.json). It has the UR5e's four primitives, because the old `XArm6GazeboController` inherits them from `GazeboPickPlaceController`. Where "auto" is resolved is still not checked.
3. **Different names for the same thing, left unchanged:**
   - `ur5e-1` to `ur5e-4` in the plant model, and `ur5e` in the workcell profile.
   - `gear_medium` in the order, "Medium Gear" (`GEABP1.0-40-10-B-10`) in the parts list, and `Gear_Medium` for the CAD file.
4. **The order and the parts list disagree:**
   - **Nut.** README step 3 names a nut. The parts list has `M4 Nut`, `M8 Nut`, `M12 Nut` and `M16 Nut`, but the order's `processPlan` has no nut, so there is no hand-written reference result for one.
   - **Gear.** The order gives `gear_medium` `print_part` before `assembly`, while the parts list gives the gears as purchased parts. No resource in the workcell profile is `capableOf` `print_part`.

5. **Gripper document.** The UR5e has an OnRobot RG2 (author, 2026-12-04), as the plant model says. [ur5e-gripper.pdf](references/resources/robots/ur5e-gripper.pdf) describes a Robotiq Hand-E, a different gripper. There is no RG2 document in `references/`, so the gripper's force is still `missing`.

## Next

- Step 2, drafted: [spec2primitives/resources/robot/ur5e/primitives.json](spec2primitives/resources/robot/ur5e/primitives.json) describes the four primitives of the UR5e, with the source of every value. Three facts are `missing`: the TCP offset, the gripper force and the named poses for the MuJoCo cell.
- Step 3: work `gear_medium`, one peg and one nut by hand.
