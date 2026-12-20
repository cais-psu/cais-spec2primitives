# Spec2Primitives: From Product Specifications to Resource Primitives in Manufacturing Systems

Paper type: conference paper  
Venue: IEEE CASE 2027, submission deadline 1 March 2027  
Status: proposed scope, with the decisions of 2026-11-25 and 2026-12-04 recorded below; a proposal was added on 2026-12-06; the decisions, proposals and open items of the chat sessions of 2026-12-14 to 2026-12-18 were merged on 2026-12-20

## Decisions (2026-11-25)

- **Venue.** IEEE CASE 2027. The 1 March 2027 deadline is the date listed on the IEEE RAS events calendar on 2026-11-25; confirm it on the official call for papers.
- **Title.** Unchanged. It does not contain "human".
- **Size.** The paper is minimal.
- **Basis.** Multi-agent is the basis of the method.
- **Manufacturing example.** NIST Task Board #1.
- **Execution evidence.** A simple MuJoCo simulation of one or two parts on NIST Task Board #1 (tentative). Changed from Gazebo on 2026-12-04.
- **Human.** There are no human-subject experiments that need IRB review.
- **Ontology.** Changed on 2026-12-04; see "No OWL ontology" below. The decision of 2026-11-26, to use `references/ontology/spec2primitives_ppr_tbox.owl` unchanged, no longer holds.

## Decisions (2026-12-04)

- **Resource primitives.** A resource primitive is a single operation of one resource, such as moving the arm or opening the gripper. Pedersen et al. (2016) call this layer device primitives. Each resource supplies its own list, each with a description; the method selects from the lists and does not create resource primitives. The definition and examples are in [RESOURCE_PRIMITIVES.md](RESOURCE_PRIMITIVES.md).
- **Result.** For each part, an ordered list of resource primitives with their parameter values and the source of each value.
- **UR5e.** Four resource primitives: `move_joints`, `move_cartesian`, `open_gripper` and `close_gripper`, described in [spec2primitives/resources/robot/ur5e/primitives.json](spec2primitives/resources/robot/ur5e/primitives.json). The gripper is an OnRobot RG2. More may be added later.
- **Positions.** No camera. Where the board and the parts are in the cell comes from MuJoCo's known poses.
- **Simulator.** MuJoCo on Ubuntu 22.04, replacing Gazebo.
- **No OWL ontology.** The paper does not use an OWL ontology and claims nothing about one. Requirements, resources and their matching are plain data, written in the exact terms of `references/ontology/spec2primitives_ppr_tbox.owl` (such as `AssemblyFeature`, `AssemblyFeatureAssociation` and `capableOf`) and of the Capability–Skill–Service model (Köcher et al. 2023). The journal paper moves the same terms into the ontology and adds the rules. Listed as open again in the chat session of 2026-12-15, where leaving the ontology out was proposed and not confirmed; see "Open decisions".
- **Matching.** A requirement states what it requires. A resource states what it provides, with its limits, and which of its resource primitives realize it. A check compares the two and returns either the resource primitives that can meet the requirement, or that the requirement is unmet and why. `capableOf` is then a result of this check and not a hand-written fact. The Capability–Skill–Service model supplies the relations `requires`, `provides` and `isRealizedBy`.

## Decisions (2026-12-06)

- **No nominal functions.** No resource has nominal functions available. Each resource supplies only its resource primitives. The plant model's `functions` (`pick_approach`, `pick_grasp`, `place_approach`, `place_insert`, `move_home`) are kept apart as a reference result. The same holds for the journal paper.
- **xArm 6.** One of the two arms is the xArm 6, because a real-robot implementation may be asked for. It needs its own description file, written from [xArm-user-manual.pdf](references/resources/robots/xArm-user-manual.pdf) and [xArm-gripper.pdf](references/resources/robots/xArm-gripper.pdf), and a MuJoCo model.

## Decisions (2026-12-14 and 2026-12-15)

Stated by the author in three chat sessions with Claude (2026-12-14, 2026-12-15, and one running from 2026-12-15 to 2026-12-18, Seoul time), exported as a decision log and merged here on 2026-12-20. The log paraphrased spoken discussion; text in quotation marks is the author's spoken wording with filler removed. A decision is something the author stated as a decision. What Claude suggested, or the author raised as a question, is under "Proposed, not yet confirmed". Where a decision here differs from an earlier entry in this scope, the earlier entry is marked and the difference is listed under "Open decisions" until the author settles it.

For both papers:

- **Manuals.** The manuals are based on the publicly available NIST assembly task boards (2026-12-14). No synthetic manuals are written for machines or printers (2026-12-15). This replaces the idea of a full manufacturing system with manuals for machines and other equipment.
- **Primitives are atomic (2026-12-14).** Primitives are atomic low-level functions (move to Cartesian, move joints, open gripper, close gripper), not higher-level skills such as pick approach or place approach. This restates the decision of 2026-12-04 in the session's words; in this scope they are the resource primitives `move_cartesian`, `move_joints`, `open_gripper` and `close_gripper`.
- **What is fixed and what is absent (2026-12-15).** The atomic primitives are fixed. What is absent is any predefined function for a specific part. This replaces the phrasing "no fixed primitives", and agrees with "No nominal functions" (2026-12-06).
- **Low-level control is out of scope (2026-12-15).** Low-level control strategies are out of scope. The aim is to check whether the system identifies the parts/connectors in place and composes the insertion there. "Accuracy is not really my interest." Physical insertion is assumed to be handled by an existing control strategy. This replaces an attempt at physical insertion on hardware, which is not practical at the tolerances.
- **A VLM interprets the manuals (2026-12-14).** Elsewhere this scope writes "LLM"; that wording has not been changed.
- **MuJoCo (2026-12-14).** MuJoCo simulation with known poses; the existing implementation will be modified into MuJoCo later. This replaces the Gazebo/MoveIt pipeline on the `icra-2027` branch, and agrees with the decisions of 2026-12-04.
- **Repository (2026-12-15).** The clean repository (`cais-spec2primitives`) is the current framework, rebuilt from the discussion ideas together with the existing code in `cais-spade-llm` (`icra-2027` branch, `cais_spade_llm/spec2primitives`). This replaces `cais-spade-llm` as the working codebase.
- **Titles (2026-12-15).** No "neuro-symbolic" in either title. The titles stay as decided on 2026-11-25.
- **Distinction from paper 2 (recovery framework) (2026-12-15).** Paper 2 uses few-shot retrieval of predefined functions; this work matches new product specifications into primitive compositions with no predefined function.

For this paper (all 2026-12-15):

- **Venue.** CASE 2027, replacing ICRA 2027. This restates the decision of 2026-11-25.
- **Two robots.** A task board with two robots. This settles, for this paper, the question of a single robot or multiple resources. The details of the two-robot setup proposed on 2026-12-06 are still proposed.
- **Claim.** The claim is the combination of spec as input, robot selection, and deterministic accept/reject checks. No single element is unique across related work, so the combination is shown in a related-work table with those as columns. This replaces claiming individual differences one at a time. The research claim recorded on 2026-11-25 is worded differently and has not been rewritten; see the note under "Research claim".
- **Against Manual2Skill.** Primitive program composition, robot selection, and accept/reject checks are the differences to claim.
- **Instruction.** A single human instruction such as "assemble the medium gear" is enough.
- **Parts.** About six parts: medium, small, and large gears, round peg, square peg, USB connector. This replaces the medium gear only, and the case study of a gear, a peg and a nut proposed below. The six include no nut; see "Open decisions".

## Proposed, not yet confirmed

- **Resources.** A UR5e and the xArm 6 (the xArm 6 decided 2026-12-06; see "Two-robot setup" below). The plant model has no primitives for the xArm 6, so its list is written here. `3D Printing Station`, `M1`, `M2`, `KMR`, `Conveyor`, `Buffer For Machined parts`, `Storage` and `Exit` are left out.
- **Case study.** Changed on 2026-12-15 to about six parts; see "Decisions (2026-12-14 and 2026-12-15)". The proposal before that: one order for NIST Task Board #1 with a gear, a peg and a nut. The gear and the peg are insertions along an axis, which the UR5e provides, so they are met. The nut needs threading, which no resource provides, so it is reported as unmet with that reason. In the journal paper a worker provides it.
- **Coordinates.** A pose for `move_cartesian` is computed by a geometry function in the framework, from inputs that each have a source: where the board is, where the slot is on the board, the part's dimensions and the gripper's TCP offset. The LLM chooses the inputs and does not do the arithmetic.
- **Checking.** The result is checked against expected results prepared beforehand.
- **Agents.** One agent holds the product specifications. One agent per resource holds only that resource's information. They exchange requirements and offers until each requirement is matched or left unresolved. Agent names are not decided.
- **Comparison.** One: a single LLM given all of the same information. The chat session of 2026-12-15 also discussed a few-shot retrieval baseline and a small local model; neither is decided (see "Open decisions").
- **Primitive descriptions and plain checks.** Each primitive is described once: what it needs beforehand, what it changes, and its values and limits. A resource's proposal is then checked against the supplied information: the primitive exists in that resource's list, every value has a source or is marked missing, every quoted passage appears in the document, each primitive's needs are met by the starting state or an earlier step, limits hold, and no requirement is dropped.
- **How a run starts.** A person submits an order: `product`, `quantity`, `objective` and `parts`, without the `processPlan`. `parts` can be `all` or name a specific part. The hand-written `processPlan` is kept apart as a reference result. Decided on 2026-12-15: a single human instruction such as "assemble the medium gear" is enough. Whether the order's fields are still used is not settled.
- **Human.** The person who submits the order receives the result and the unresolved requirements. Nobody takes part during a run. The worker coordinator belongs to the journal paper. The person acts through a `User` agent, as in `cais-spade-llm`, with a terminal interface (decided 2026-12-06). Changed later on 2026-12-06: a chat page in the browser, built with NiceGUI, typed on the keyboard for now; plans for voice and real resources are in the README under "Plans for later".
- **MuJoCo simulation.** A demonstration, not the evaluation. It is dropped if it is not running by 7 February 2027. The claim is limited to the primitives running in order and the part reaching its target.
- **Position and contribution (proposed 2026-12-06).** This paper is the one without the ontology, and its contribution is composing resource primitives. The claim was decided on 2026-12-15 (see "Decisions (2026-12-14 and 2026-12-15)"); the points below are the proposal of 2026-12-06 and have not been rewritten to match it.
  - **Without the ontology, but not an LLM alone.** The method uses structured data and checks written in code. In the journal paper's comparison with and without the ontology (study 2 as proposed on 2026-12-06, study 1 since 2026-12-15) it is the middle case, between an LLM that composes straight from the manuals and the ontology. An LLM alone that reads manuals and writes moves would be close to Xia et al. (2023).
  - **Inputs.** The manuals (the product specifications), each resource's own list of resource primitives with their descriptions, and the locations from MuJoCo. There is no `processPlan` and there are no hand-written functions.
  - **Contribution, as a statement a reviewer can check.** From a product's manuals and each resource's own primitives, the method derives the ordered list of resource primitives for each part, with a source for every value, and reports what is missing or cannot be met. No process plan and no functions are written by hand.
  - **Why the qualifiers matter.** The plain version is already taken: the agents of Xia et al. (2023) order a module's functionalities, and Manual2Skill goes from manuals to robot actions. What they lack is the device level with sourced numbers, the reporting of gaps, and the use of each resource's own stated primitives. Manual2Skill was read only as an abstract; this needs checking against the full paper and Manual2Skill++.
  - **Split from the journal paper.**

    | | This paper | Journal paper |
    | --- | --- | --- |
    | What it does | Composes the primitives once, before a run | Composes and revises them during a run |
    | With what | Plain data and checks in code | The ontology: query, validate, update |
    | Human | Submits the order | A worker interacts during the run |

  - **Wording.** This paper writes "derives" or "from product specifications to resource primitives", as in its title. "Dynamic primitive composition" is kept for the journal paper.
- **Two-robot setup (proposed 2026-12-06).** A task board with two robots was decided on 2026-12-15; the details below are still proposed. One UR5e and the xArm 6 (decided 2026-12-06), one NIST Task Board #1 between them, and several parts in trays beside each robot, with the parts assigned to tray slots at random.
  - **Why.** Choosing the robot becomes a real question: a part goes to a robot that can reach both the part and its place on the board. Each random layout is a new case with no extra modelling, so the method cannot be tuned to one arrangement. Unmet cases appear naturally, when no robot can reach both a part and its place.
  - **Adding a resource.** An order is run with one robot, then the second robot's description is added and the order is run again. Parts that were unmet become met, and no other file changes. This is the evidence for "adding a resource without changing the rest" in the research claim.
  - **Where they stand.** Not yet decided. In the plant model `ur5e-3` stands at (0.0, 0.5, 1.021). The old `icra-2027` manifest `robot_xarm6.json` placed the xArm 6 at (0.0, -0.5, 1.021), where the plant model has `ur5e-4`, with a reach radius of 0.7 m. The UR5e's reach is 850 mm. A board between them would be within reach of both, and a tray beside one out of reach of the other.
  - **Two kinds of robot.** Adding the second robot's description now adds a different robot, with its own primitives, limits and gripper, which makes "adding a resource without changing the rest" a stronger test than adding a copy.
  - **Random assignment, not free positions.** What is random is which part sits in which tray slot. Parts stay upright at known places, since there is no camera and grasping by contact is not yet tested.
  - **Layouts are fixed before the runs.** They are drawn from a seeded generator and are the same for every method compared. The expected result for each layout is prepared beforehand: which robot can reach each part and its place, or that none can.
  - **One robot moves at a time.** The other is parked, so no collision handling between the arms is needed. This is stated as a limitation.
  - **A part that needs both robots is reported as unmet.** Passing a part from one robot to the other is left to the journal paper.
  - **What it needs.** A description file for the xArm 6, a MuJoCo model of it, and a parked position for each robot (one of the facts still `missing` in [spec2primitives/resources/robot/ur5e/primitives.json](spec2primitives/resources/robot/ur5e/primitives.json)). Which parts are used is still to be chosen.
- **Proposed in the chat session of 2026-12-15, not confirmed.** Suggested by Claude; the author did not confirm.
  - **Leave the ontology out,** so that this paper serves as the no-ontology baseline for the journal paper's claim. In the session this would replace the ontology inside the conference scope, as on the `icra-2027` branch. It agrees with "No OWL ontology" (decided 2026-12-04).
  - **MuJoCo insertion** through a compliance controller with spiral search under the insert step. This would replace attach/detach placement.
  - **Limitation statement.** The primitive set covers straight insertions; twist-lock, latched, and threaded parts are out of scope.

## Research claim (recorded 2026-11-25)

Changed on 2026-12-15: the claim is the combination of spec as input, robot selection, and deterministic accept/reject checks (see "Decisions (2026-12-14 and 2026-12-15)"). The statement and table below are the version of 2026-11-25 and have not been rewritten. Still to settle: whether traceability and the row "Multi-agent helps" remain parts of the claim.

From the product specifications and each resource's own information alone, a multi-agent method derives the resource primitives a product needs. Each one is traceable to its supporting passages, and what is missing or cannot be met is reported instead of invented.

| Part of the claim | Evidence | The claim fails if |
| --- | --- | --- |
| The derivation is correct and traceable | Expected results for NIST Task Board #1, prepared beforehand | Results are unsupported, or gaps are filled silently |
| Multi-agent helps | A single LLM given all of the same information | The single LLM does as well |

If the single LLM does as well, the claim falls back to traceability and to adding a resource without changing the rest.

Not claimed: that the assembly succeeds physically, any benefit from an ontology (the paper does not use one), or that the method covers manufacturing in general. The MuJoCo simulation is a demonstration and supports no claim beyond the primitives running in order and the part reaching its target.

## Objective

Develop and evaluate how product specifications can be used to derive resource primitives in manufacturing systems. Make explicit which information comes from product specifications and which information must be supplied about resources.

The initial scope centers on this derivation and the evidence supporting its result. What constitutes a resource primitive, and that resource primitives are supplied and not produced, were decided on 2026-12-04.

## Research questions

1. What information in product specifications is needed to determine resource primitives, and what additional resource information is required?
2. How can each resulting resource primitive be traced to the product specifications and resource information that support it?
3. How does the method handle missing information, ambiguous wording, inconsistent statements, or requirements that the supplied resources cannot satisfy?
4. How accurately and completely does the method produce the expected resource primitives for the selected examples?

## Included work

- Select product specifications and the accompanying resource information for a bounded set of manufacturing examples.
- Establish the intended meaning of resource primitives with explicit examples and definitions.
- Develop the method that connects product specifications to resource primitives while preserving supplied terms and identifiers.
- Record the evidence supporting each result and any requirements that remain unresolved.
- Evaluate the results against independently prepared expectations for the selected examples.

Input formats are not fixed. If the method needs information that is absent, record what is missing instead of inventing resource capabilities, actions, states, predicates, or constraints. Ambiguous or inconsistent terms must remain unchanged and be identified for review.

## Expected inputs and outputs

Inputs are the supplied product specifications, the resource information required for the example, and any existing resource primitive definitions the method is allowed to use.

Outputs are the resulting resource primitives, their supporting passages or definitions, and a record of unresolved requirements and missing information. Preserve supplied identifiers exactly. Resource primitives are supplied, not produced (decided 2026-12-04).

The result is an ordered list of resource primitives per part (decided 2026-12-04). An executable program is not required; the MuJoCo run of one or two parts is a demonstration.

## Proposed method

1. Inspect the supplied product specifications and record the requirements relevant to the example without rewriting their terms, including what each one requires.
2. Match each requirement to the resources by what they provide. Report a requirement that no resource can meet, with the reason.
3. For each matched requirement, the resource's agent derives the ordered resource primitives, with a source for every value.
4. Check the result against the supplied requirements and resource information.
5. Report supported results, unresolved requirements, and the evidence for each conclusion.

The algorithm and implementation are open, except that multi-agent is the basis (decided 2026-11-25) and that requirements are matched as in step 2 (decided 2026-12-04). The agents, their names and what each one knows are not decided. This scope does not assume a particular model or external project dependency.

## Evaluation

Prepare the expected results and judging criteria independently of the method's outputs. The reference should allow multiple valid results when the supplied definitions permit them.

Include examples with sufficient information, missing information, ambiguity or inconsistency, and requirements that cannot be met by the supplied resources. Preserve the original wording in every example.

Measure:

- Whether the resulting resource primitives are supported by the supplied information.
- Whether requirements are addressed, with unresolved requirements counted separately.
- Whether the method introduces unsupported terms or claims.
- Whether missing information and conflicting statements are identified correctly.
- The time and human corrections required to obtain a checked result.

Choose comparison methods, the number of examples, and acceptance criteria after defining resource primitives. Compare methods using the same inputs and judging criteria.

Passing checks against supplied information supports claims about that derivation. Claims about execution or manufacturing outcomes require separate evidence if those claims are included.

## Proposed contribution

The intended contribution is a specified and evaluated method connecting product specifications to resource primitives, with explicit supporting evidence and documented limits. The paper should explain the required inputs, demonstrate worked examples, and report both successful and unsuccessful results.

Novelty claims require a literature review and comparison with relevant work before they are stated as established contributions.

### Proposed challenges and contributions (2026-11-25)

These are proposals. They have not been checked against the literature.

| Challenge | Contribution |
| --- | --- |
| The link from a product to its resources is written by hand. A person writes the `processPlan` for each product and the functions each resource runs. | A problem definition stating which information comes from the product specifications, which must come from each resource, and what a resource primitive is. |
| The information is split and uses different terms. Product specifications and resource information do not refer to each other. | A multi-agent method in which the holder of the product specifications and the holders of each resource's information exchange requirements and offers. |
| Product specifications are incomplete, and an LLM fills gaps without saying so. | Results in which every resource primitive carries its supporting passages, and missing, ambiguous and unsatisfiable requirements are reported as unresolved. |

The evaluation on NIST Task Board #1 is the fourth proposed contribution.

The closest work to check first is the group's RCIM paper, [Adaptive task planning and coordination in multi-agent manufacturing systems using large language models](https://doi.org/10.1016/j.rcim.2026.103245), whose planner works over predefined functions, and Manual2Skill. Both are named in the `icra-2027` positioning document.

## Boundaries

Ontology guidance and dynamic primitive composition are the focus of the journal paper. This paper does not use an ontology (decided 2026-12-04), and it does not revise a composition. Multi-agent is the basis of this paper's method (decided 2026-11-25), so agent interaction is included to the extent the derivation needs it.

If a reviewer asks why there is no ontology: the paper claims derivation and traceability, and its terms follow the PPR ontology and the Capability–Skill–Service model. What an ontology adds is measured in the journal paper, against this paper's method.

Full manufacturing-system deployment, scheduling, recovery and physical execution are not part of this paper. The fabrication processes that the NIST manual names (drilling, tapping, cutting to length, 3D printing, laser cutting, hand filing) are not part of this paper either; matching them to resources was agreed for the journal paper on 2026-12-20. A simple MuJoCo simulation of one or two parts on NIST Task Board #1 is planned as a demonstration; it must be reported with its own setup and limits.

## Open decisions

- The requirements taken from NIST Task Board #1 and the parts they cover. About six parts were decided on 2026-12-15: medium, small, and large gears, round peg, square peg, USB connector. Still open: whether a nut stays as the requirement no resource can meet, since the six include none, and how the six relate to the gear, peg and nut proposed before.
- The names of the capabilities, and how `requires`, `provides` and `isRealizedBy` are written in the plain data.
- Who calculates the coordinates. A geometry function in the framework is proposed.
- The resource information available to the method and how it is obtained.
- The agents, their names, and what each one knows.
- The method, comparison methods, reference results, and acceptance criteria. A few-shot retrieval baseline and a small local model were discussed on 2026-12-15; this scope proposes one comparison, a single LLM given all of the same information.
- How the claim decided on 2026-12-15 (spec as input, robot selection, deterministic accept/reject checks) replaces the research claim of 2026-11-25, and whether traceability and the row "Multi-agent helps" remain.
- Which one or two parts are simulated in MuJoCo, and whether the simulation stays in the paper. Whether insertion uses a compliance controller with spiral search (proposed 2026-12-15) or attach/detach placement.
- The CASE 2027 submission requirements, including the page limit.
- Whether to do this paper at all, or only the journal paper (raised 2026-12-14). The advisor expects both; the journal paper only has to be submitted before the defence.
- Whether this paper includes the ontology (raised 2026-12-15). "No OWL ontology" was decided on 2026-12-04 and the proposal of 2026-12-15 agrees with it; the author has not confirmed.
- The board split between the two papers (raised 2026-12-15): NIST Task Board #1 for this paper and NIST Task Board #2 for the journal paper, or development on NIST Task Board #1 and testing on NIST Task Board #2 within the journal paper.
- Whether to keep physical hardware with a borrowed insertion controller (raised 2026-12-14).
- Stated by the author and unresolved, for both papers: "I'm still not sure which direction I should go with" (the third paper overall; about 2026-12-18), and "I just don't like the system design." (2026-12-15).

The chat session of 2026-12-15 named four differences between the discussion and this scope, to be reconciled: the parts (six discussed), the comparison (a few-shot retrieval baseline and a small local model), the claim (spec as input, robot selection, deterministic checks), and MuJoCo (a compliance controller with spiral search). Each is in the list above.

Decided on 2026-12-04 and removed from this list: the definition and granularity of resource primitives, whether they are supplied or produced, and whether the result includes an ordering. Decided on 2026-12-06 and removed on 2026-12-20: whether the xArm 6 is included.

## Information gaps found (2026-12-04)

- **The gripper document is for a different gripper.** `references/resources/robots/ur5e-gripper.pdf` describes a Robotiq Hand-E. The UR5e has an OnRobot RG2, and there is no RG2 document in `references/`.
- **Three resource facts are missing:** the gripper's TCP offset, its force, and the named poses for the MuJoCo cell. They are marked `missing` in `spec2primitives/resources/robot/ur5e/primitives.json`.
- **Slot positions are only in CAD.** The NIST instructions show where parts go in Figures 1 and 2, without numbers. The numbers are in the board plate's mesh, `GMC_Laser_Plate_Virtual.STL`, and have to be measured from it.
- **The order and the parts list disagree.** The parts list has `M4 Nut` to `M16 Nut`; the order's `processPlan` has no nut. The order gives the gears `print_part`; the parts list gives them as purchased parts.
- **The xArm 6 has no list of resource primitives.** Drafted on 2026-12-06 in `spec2primitives/resources/robot/xarm6/primitives.json`, from the xArm manuals and the old `icra-2027` controller and manifest. Missing there: the closed gripper width, the TCP offset and the named poses.
- **MuJoCo fills holes.** It collides each mesh as its convex hull, so a gear's bore and the board's holes would be solid. The board and the parts have to be split into convex pieces. Grasping by contact alone has not been tested with the RG2 and the NIST parts.

## Information gaps found (2026-11-25)

- **Resource primitives are named but not described.** `references/plant_models/recovery_framework_gazebo.json` lists 14 primitives for each of `ur5e-1` to `ur5e-4`, such as `grasp_part` and `move_cartesian`, with fields such as `status` and `recovery_selectable`. It does not state what each one needs or does, and it has no list for the xArm 6. The `icra-2027` documentation describes a runtime catalog with parameter declarations, conditions and effects, which is a possible source. Addressed for the UR5e on 2026-12-04 in `spec2primitives/resources/robot/ur5e/primitives.json`.
- **The NIST document is fabrication instructions.** `spec2primitives/products/nist_task_board_1/NIST_assembly_instructions.pdf` (6 pages) describes building the board and says the testing procedures are in a separate document, "TBD".
- **Gazebo runs were unreliable in the old system.** Of 14 recorded runs with `Gear_Medium`, 1 completed, 4 failed mid-run and 9 did not start. The completed run's result says "Physical fit was not evaluated."

## First deliverables

1. One worked example containing the original product specifications, resource information, expected resource primitives, and unresolved information.
2. A written method and an implementation for that example.
3. A broader set of examples with independently prepared expectations and recorded evaluation results.
4. A manuscript whose claims match the resulting evidence.
