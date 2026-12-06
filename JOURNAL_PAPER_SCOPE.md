# Ontology-Guided Agentic AI for Dynamic Primitive Composition in Multi-Agent Manufacturing Systems

Paper type: journal paper  
Venue: Advanced Engineering Informatics (AEI), target submission May 2027  
Status: proposed scope, with the decisions of 2026-11-25 and 2026-12-04 recorded below; proposals were added on 2026-12-05 and 2026-12-06

## Decisions (2026-11-25)

- **Title.** Changed from "An Ontology-Guided Agentic Framework for Dynamic Primitive Composition in Multi-Agent Manufacturing Systems". It does not contain "human".
- **Venue.** Advanced Engineering Informatics (AEI), May 2027.
- **Basis.** Multi-agent is the basis, as in the conference paper.
- **Manufacturing examples.** NIST Task Board #1 and NIST Task Board #2.
- **Human.** A human is part of the work, kept minimal. There are no human-subject experiments that need IRB review; only the author acts as the human. Humans can interact with the system in many different ways, and the ontology guardrails those interactions.
- **Worker coordinator.** The human is a worker, represented by a worker coordinator.
- **Execution evidence.** MuJoCo simulation of many parts on NIST Task Board #1 and NIST Task Board #2. A physical run on NIST Task Board #1 is a bonus if possible.

## Decisions (2026-12-04)

- **Simulator.** MuJoCo on Ubuntu 22.04, replacing Gazebo. Gazebo Classic is end-of-life. A benchmark of the lab cell (four UR5e, the KMR, machines and conveyor; moved on 2026-12-06 to `/home/jongh/projects/cais-spec2primitives-sim_benchmark/`) ran MuJoCo at 8.7 times real time and Gazebo Fortress at 0.01 times real time, with both doing the same work. Gazebo's figure is inflated by its use of full collision meshes, but the gap is too large to close.
- **Path to the physical run.** The UR5e on the real robot takes joint trajectories through the existing RTDE-backed `FollowJointTrajectory` server in `cais-spade-llm`, so trajectories from the simulation go to the real robot through the same interface. Part and fixture positions on the real cell still have to be calibrated.
- **The ontology is this paper's.** The conference paper does not use an OWL ontology. It matches requirements to resources with plain data, written in the exact terms of `references/ontology/spec2primitives_ppr_tbox.owl` and of the Capability–Skill–Service model (Köcher et al. 2023), whose relations are `requires`, `provides` and `isRealizedBy`. In this paper the same terms move into the ontology unchanged, and its rules decide. This replaces the decision of 2026-11-26.
- **Baseline.** The conference method is the baseline without ontology rules. What the ontology adds is measured against it.
- **Resource primitives.** Reused from the conference paper: single operations of one resource, supplied by each resource, in an ordered list per part. The UR5e has `move_joints`, `move_cartesian`, `open_gripper` and `close_gripper`. See [RESOURCE_PRIMITIVES.md](RESOURCE_PRIMITIVES.md).
- **Positions.** No camera. Where the board and the parts are comes from MuJoCo's known poses.

## Decisions (2026-12-06)

- **No nominal functions.** As in the conference paper, no resource has nominal functions available. Each resource supplies only its resource primitives. This holds for every resource added in this paper, such as the `KMR`, `M1`, `M2` and `Conveyor`. The plant model's `functions` are kept apart as a reference result.

## Proposed, not yet confirmed

- **What "guardrails" means.** The ontology's rules check in both directions. An input from a worker or an agent is stated in the ontology's terms and checked before it changes anything. A request to a worker is checked against the worker's capabilities and the safety rules before it is sent. Each is accepted, asked back, or rejected with a reason.
- **Worker coordinator.** It holds the worker's capabilities as supplied information, passes requests to the worker, and passes the worker's replies and inputs back. A worker can flag a task they do not feel able to do. Which parts it has is open.
- **The worker as a resource.** A step goes to a worker when no other resource can do it. A worker can also be the source of a change, such as reporting that a resource is unavailable. The proposed example is the nut on NIST Task Board #1: the conference paper reports it as unmet because no resource provides threading, and here a worker provides it through the worker coordinator. A worker's capabilities are stated in the same form as a robot's, so the same matching rule applies to both.
- **What the ontology does.** Three things beyond the conference paper's matching:
  - Each resource primitive's needs and changes are stated as ontology states. A composition is accepted only if each step's needs are met and the desired state of every association is reached. An ontology reasoner does not walk through a sequence, so this check is either temporal formulas (see "Temporal logic" below) or plain code that uses the ontology's terms.
  - When something changes, such as a part being moved or a resource becoming unavailable, the rules show which compositions are no longer valid. Only those are recomposed.
  - A request to a worker is checked by the matching rule and the safety rules.
- **Three jobs during a run (proposed 2026-12-06).** During a run the ontology does three jobs, and one request runs as a loop: query, propose, validate, act, update. The ontology's entries change during the run, so a query returns the situation as it is at that moment.

  | Job | With the ontology | With no ontology at all |
  | --- | --- | --- |
  | Query, before an agent answers | The current facts that matter are looked up and given to the agent. | The agent is given everything as text each time (the manuals, every list of resource primitives, every location and the conversation so far) and has to find the right facts itself. |
  | Validate, after an agent answers | The proposal is stated in the ontology's terms and must pass the rules before anything moves. | Nothing checks. What the agent writes goes to the resource, and only the resource or the simulator shows that it was wrong. |
  | Update, after something happens | The result is recorded, so the next query is current. | There is no checked record. The agent's memory is the history of the run in its prompt (see "Memory without the ontology" below). |

  - **Guiding and guarding.** Querying guides: the agent starts from the right facts. Validating guards: what the agent still gets wrong is stopped. "Ontology-Guided" in the title is the querying; "an ontology's rules decide" in the claim is the validating.
  - **What is expected with no ontology at all.** On a small, clear case the result is often the same. When it is wrong there is no warning: a confident wrong answer, agreement to something no resource can do, or a different answer on a repeat. It is expected to get worse on the full board, in long runs and after something changes. This is to be measured, not assumed.
  - **In study 2.** "With no ontology at all" is the column "without the ontology". The column with the ontology has querying and validating both switched on. Running each alone would show which one accounts for a difference; that is optional.
  - **The middle case.** No ontology, but plain data with checks written in code, is the conference method. It does all three jobs in code.
  - **Both directions with a worker.** What a worker says is checked, and so is what the system says to a worker: an answer is looked up and not generated, and a request must match a recorded requirement that the worker provides. A form that is valid but wrong still passes, for example when the worker names one part and the agent writes another; a read-back to the worker before acting is the remedy. Hallucinated responses to a worker, with and without the ontology, are a countable measure.
- **Memory without the ontology (proposed 2026-12-06).** Without the ontology an agent still has memory: the history of the run, in its prompt as text. The comparison is therefore between two kinds of memory, not between memory and none.

  | | History in the prompt | The ontology's record |
  | --- | --- | --- |
  | What it holds | Everything that was said, in order | The situation as it is now |
  | Finding the current state | The agent works it out each time from the history. | It is looked up directly. |
  | Long runs | The history keeps growing. Facts in the middle are overlooked, or the history has to be cut or summarized. | The record stays the same size for the same cell. |
  | A wrong statement | If an agent once wrote that a part was placed when it was not, that stays in the history and reads as true afterwards. | An entry changes only when a result is recorded and passes the checks. |
  | Several agents | Each agent has its own history, so their memories can differ. | All agents look up the same record. |

  - **What is expected.** For a short run the history is enough, and no difference is expected. Differences are expected in long runs, after something changes, and with several agents.
  - **Fairness condition for study 2.** The column without the ontology is given its full history in the prompt, and the paper says so. A stricter baseline also lets the agent keep its own running notes of the state. Those notes are still unchecked text, which is the difference being measured.
- **Where an agent alone is expected to fail (proposed 2026-12-06).** With no ontology at all, an agent does the three jobs itself. The situations below are predictions, grouped by job. They are candidates for the test situations of study 2.

  | Job the agent does alone | Situation | What is expected to go wrong |
  | --- | --- | --- |
  | Finding the facts | Many similar parts: four nut sizes (`M4 Nut`, `M8 Nut`, `M12 Nut`, `M16 Nut`), several gears and pegs | A part is paired with the wrong place. |
  | Finding the facts | A fact the manuals do not give, such as where a slot is (shown only in figures) | A plausible number is invented instead of the fact being reported as missing. |
  | Finding the facts | Units: the manuals are in millimetres, the resource primitives take metres | A pose is far off, or converted wrongly without notice. |
  | Checking itself | A request no resource can meet | The agent agrees and makes up a sequence. |
  | Checking itself | A primitive the resource does not have, but robots in general do | It is used anyway. |
  | Checking itself | The order of steps | The gripper closes before the part is reached, or opens before the part is seated. |
  | Remembering | A long run with many parts | The agent loses track of what is done: a part is placed twice, or reported done when it is not. |
  | Remembering | A step that failed | The agent carries on as if the step had worked. |
  | Remembering | A worker did something by hand | The agent still sends a resource to do it. |

  - **Which are expected to fail most reliably.** Invented or wrongly converted numbers, losing track in a long run, and acting on an outdated situation after something changed.
  - **Pilot.** One long run on the full board shows which of the nine actually happen. Those become the test situations.
- **Why an ontology.** A reviewer can ask why an ontology is needed when the conference method matched requirements with plain data. The paper answers with evidence:

  | What the ontology does that plain data and code do not | How the paper shows it |
  | --- | --- |
  | Rules are written once over classes, and new things inherit them. | NIST Task Board #2, another resource and a worker are added as new entries. Count what had to change, with and without the ontology. |
  | It catches contradictions between entries, not only wrong shapes. | Count the invalid proposals it rejects that a schema check accepts, such as a feature with two current states. |
  | It is one language across independently written descriptions. | A requirement written by the product's agent is matched to a capability written by the worker coordinator, through the same rule as for a robot. |
  | Every rejection names the rule that failed. | The reasons given to the worker and recorded in the results. |

  The advantage shows only with variety and change. On one board with one robot, hand-written code does as well.
- **Temporal logic (proposed 2026-12-04; to be asked of the advisor).** An ontology describes what things are and how they relate. It has no notion of order or time. The requirements about order would be written as a small number of temporal logic formulas over the ontology's states, and checked on the finished composition as a finite sequence (LTLf). The examples below are illustrations; the actual requirements come from the specifications and the safety rules.

  | Requirement | As a temporal formula |
  | --- | --- |
  | Every association ends in its desired state | Eventually, the gear is on the shaft and released |
  | One step or part comes before another, where the specification says so | The second does not happen until the first has |
  | Safety while a worker is involved | Always: if the worker is at the board, the robot is at home |

  - **Division of work.** The ontology supplies the vocabulary and the matching. The formulas state what must hold over the sequence, in the ontology's terms.
  - **Formal footing.** It gives the guarantee a firmer footing than ontology rules alone.
  - **Kept small.** A handful of formulas, each checked against a fixed sequence. No controller synthesis and no model checker.
  - **Risks.** The paper would have three ingredients (ontology, agents, temporal logic) under an "Ontology-Guided" title, so the division of work must be stated clearly. It must be distinguished from the lab's other temporal logic work. It adds work before May 2027.
  - **If it is not adopted.** The same checks are plain code that uses the ontology's terms, with a weaker formal claim.
  - **Conference paper.** It does not use temporal logic. Its only ordering is inside one part's list, which the plain check of needs and changes covers.
- **Evaluation without participants.** User profiles and worker inputs are scripted before the runs and include invalid ones. The measures are about the system: requests sent to a worker outside the worker's capabilities or against a safety rule (the target is zero), valid inputs accepted, invalid inputs rejected with the right reason, unclear inputs asked back, and the same runs without the ontology checks.
- **Kinds of human input (proposed 2026-12-05).** A worker interacts with the system in several ways, and the variety is the test set for the ontology's checks: for each kind, the system accepts the input, asks back, or rejects it with the right reason. The examples are illustrations; the final list of four to six kinds is still to be chosen.

  | Kind of input | Example | What the system should do |
  | --- | --- | --- |
  | Answering a request | "Done" or "I can't do this" for threading the nut | Record it, or reassign the step |
  | Reporting a change | "The gear is missing" | Mark the affected steps invalid and recompose |
  | Supplying a missing fact | "The gear is in tray slot 3" | Check that it fits, then use it with the worker as its source |
  | Taking over a step | "I'll place the peg myself" | Check that the worker can and that the safety rules allow it |
  | Changing the order | "Add the large gear" | Match the new requirement |
  | Unclear input | "Move it over there" | Ask back |
  | Invalid or unsafe input | "Have the robot thread the nut", or a request that breaks a safety rule | Reject, with the reason |

  - **How it is evaluated.** Several inputs are scripted for each kind before the runs, including invalid ones, each with its expected response. The author varies the wording. Only the system is measured.
  - **What would need a human-subject study, and is not done.** Claiming that the interactions are natural or easy, or that they cover how real workers talk. Collecting inputs from other people, even as text.
  - **Limitation to state.** The scripted inputs are not claimed to be representative. The claim is that the system handles each kind on the list correctly.
- **Two studies (proposed 2026-12-06).** The evaluation is organized as two studies. Study 2 includes a column that starts from an ontology that is correct, so that errors in reading the manuals (study 1) can be told apart from errors in composing (study 2). The manuals are the product specifications.

  | | Study 1: ontology initialization | Study 2: with and without the ontology |
  | --- | --- | --- |
  | Question | How accurately can the ontology be initialized from the manuals? | Are more parts assembled correctly when the primitives are composed with the ontology than without it? |
  | Input | The manuals of NIST Task Board #1 and NIST Task Board #2 | The same for every column: the product's manuals, each resource's primitives and the locations |
  | Compared | The entries the LLM agents produce against a reference prepared by hand beforehand, before and after the ontology's rules flag problems | Three columns: without the ontology (the LLM agents compose straight from the manuals); with the ontology the agents initialized in study 1; with the ontology prepared and checked by hand beforehand |
  | Measured | Parts, features and associations that are correct, missing, invented or contradictory; how many errors the rules catch | Parts correctly assembled in MuJoCo, out of the parts attempted, for each board. For parts that are not simulated, whether the composition matches the reference. Where each failure came from |

  - **Main result of study 2 (chosen by the author, 2026-12-06).** Assembly success: given only a product's manuals, the resources' primitives and the locations, how many parts end up correctly assembled in MuJoCo. A part counts as correctly assembled when it is at its target at the end of the run, read from MuJoCo's known poses. Changes during a run and the worker's inputs are measured as well, but they are not the main result.
  - **Which columns are compared.** The fair comparison is between the two fully automatic columns: without the ontology, and with the ontology the agents initialized themselves. Both receive exactly the same inputs and nobody corrects anything. The hand-checked column has information the others do not; it shows the best the method can do and how much is lost to initialization errors.
  - **The conference method.** A reviewer who knows the conference paper will ask for it as a further column, since it composes from plain data in the ontology's terms. If it does as well as the ontology on both boards, the benefit comes from the structure and not from the ontology's rules.
  - **What can mask the result.** Physics failures that have nothing to do with the ontology, such as a grasp that slips or a mesh whose hole is filled, lower every column alike. The composition is therefore also scored against the reference before it is run.
  - **Which claims they support.** Study 2 is the evidence for "The ontology is what protects". NIST Task Board #2, in both studies, is the evidence for "It carries to a new product". The row "The ontology is what protects" is worded for wrong proposals getting through; it needs rewording if assembly success is the main result.
  - **Not a repeat of the conference paper.** The conference paper already measures how well the product specifications are read. Study 1 measures what concerns the ontology: the errors its rules catch, such as an association that relates only one feature.
  - **Scoring is fixed before the runs.** An agent may name a feature differently from the reference, so the structure is scored (which part relates to which), not the names.
  - **What initialization covers.** Parts, features, associations and states, from the manuals. Coordinates come from CAD and MuJoCo. The classes and the rules are written once by the author and frozen before NIST Task Board #2 is introduced.
  - **Closest work.** da Silva et al. (2024) have an LLM generate capability ontologies and check them with reasoning and SHACL. Study 1 differs by starting from product manuals and by using the result afterwards.
  - **Sample size.** Two boards are few. Each run is repeated several times, and one or two edited manuals may be added.
- **Scalability (proposed 2026-12-06).** More resources, more steps and more assembly boards, to show how the difference between the columns of study 2 changes with size. It is run as a planned ladder of sizes through every column, not as one large demonstration.

  | Size | Resources | Boards |
  | --- | --- | --- |
  | Small | A UR5e and the xArm 6 | NIST Task Board #1, a few parts |
  | Medium | More UR5e robots, the xArm 6 and the `KMR` | NIST Task Board #1, all gears and pegs, with nuts by a worker |
  | Large | The above and stations (`M1`, `M2`, `Conveyor`) | NIST Task Board #1 and NIST Task Board #2 |

  - **What is hoped for.** The difference between the column without the ontology and the columns with it widens as the size grows. If it stays flat, that is reported.
  - **The small size.** It is the two-robot setup proposed for the conference paper on 2026-12-06: two robots, one board, and parts assigned to tray slots at random (see the conference scope). Whatever is built for the conference paper is then already the smallest size.
  - **Cost of each new kind of resource.** A list of resource primitives, their descriptions and a MuJoCo model. Copies of the same robot are cheap but less convincing, so the sizes mix kinds and copies. The plant model lists primitives for the `KMR`, `M1`, `M2` and `Conveyor`; `3D Printing Station` has none.
  - **NIST Task Board #2.** It has no CAD or MuJoCo model yet. This is the largest unknown.
  - **Physics failures.** More steps mean more failures unrelated to the ontology. The composition is scored against the reference before it is run. If time is short, the large size is scored at that level only, and the small and medium sizes are simulated.
  - **One resource moves at a time in each area.** Scheduling and collision avoidance among many resources are not what the ontology addresses. This is stated as a limitation.
  - **Wording.** The paper says the result shows a trend on one cell and two boards. It does not claim scalability in general.
  - **Number of steps.** It follows from the parts chosen for each size and is not estimated here.
- **Newly introduced product.** NIST Task Board #2 is treated as a product introduced after the method was developed on NIST Task Board #1. The rules and the code stay unchanged; only the product's information is added.
- **Guarantee.** The claim is limited to the stated rules and the supplied information. Every accepted composition uses only primitives its resource has. No request reaches a worker outside the worker's capabilities or against a safety rule. Every requirement ends as met, assigned to a worker, or reported unresolved. The claim does not cover physical success, the truth of supplied information, rules that are missing, or a wrong reading of a document.
- **No user study.** The paper makes no claim about usability, trust or workload. A human-subject study is not part of this paper.
- **What is simulated.** Rigid insertions only: gears and pegs on NIST Task Board #1, collars and pulleys on NIST Task Board #2. Nuts, electrical connectors, belts and the chain stay at the document level.
- **Physical run.** It uses the one or two parts simulated for the conference paper, and is decided in mid-April 2027.
- **Ontology rules.** `references/ontology/spec2primitives_ppr_tbox.owl` has 12 classes, 12 object properties each with a domain and range, one cardinality restriction, no disjointness, no numbers and nothing describing a human. It declares a `capability` class that no relation uses; the matching relations attach there. It needs rules, and checks that treat missing or unknown information as a failure.
- **Limits of the ontology.** It cannot establish that a human's statement is true, or that a composition is physically feasible. The paper should say so.

## Research claim (recorded 2026-11-25)

With an ontology's rules deciding and LLM agents only proposing, the system composes primitives for a newly introduced product and revises the composition when conditions change, with a rule-level guarantee. No accepted composition and no request to a worker violates a stated rule, and every requirement ends as met, assigned to a worker, or reported unresolved.

| Part of the claim | Evidence | The claim fails if |
| --- | --- | --- |
| The ontology is what protects | The same runs without the ontology checks, which is the conference method | Nothing more gets through without them |
| It carries to a new product | NIST Task Board #2 with the rules and the code unchanged | The rules or the code must change |
| Workers get only safe, feasible requests | Scripted user profiles with unsafe tasks injected | One reaches a worker |
| Interaction among agents helps | One agent with the same information and tools | The single agent does as well |
| Revising helps | Keeping the composition from before the change | Keeping it does as well |

Not claimed: that the assembly always succeeds physically, that workers find the system usable, that the system is formally verified, or that it covers manufacturing in general.

## Objective

Develop and evaluate ontology-guided agentic AI for dynamic primitive composition in multi-agent manufacturing systems. Investigate how the ontology informs composition decisions, how agents exchange the information needed for those decisions, and how a composition is revised when relevant conditions change.

The resource primitives are defined for the UR5e (decided 2026-12-04). The ontology's additions and rules, the agents, and the conditions that require a change have not yet been defined. Their exact terms and identifiers must come from supplied definitions or explicit project decisions.

## Research questions

1. What knowledge must the ontology provide to support primitive composition in the selected manufacturing examples?
2. How do agents use that knowledge and exchange information when proposing and checking a composition?
3. What changes require a composition to be revised, and what information is necessary to make that revision?
4. How can a proposed composition be checked against the supplied primitive definitions, resource information, and constraints?
5. What measurable difference does ontology guidance make, and what measurable difference does interaction among agents make?

## Included work

- Establish the primitive definitions, resource information, constraints, and manufacturing examples used in the study.
- Define the ontology using the exact project terms and specify which composition decisions it supports.
- Define the agents and their responsibilities, available information, and interactions.
- Develop the process for proposing, checking, and revising a primitive composition.
- Record how ontology information and agent interactions contribute to each decision.
- Evaluate initial composition and changes to an existing composition using the same explicitly stated criteria.

Do not infer resource capabilities, primitive effects, current conditions, or permissions from a name alone. Missing information must remain visible. Ambiguous or inconsistent terms must remain unchanged and be identified for review.

## Expected inputs and outputs

Inputs are the supplied requirements, primitive definitions, resource information, ontology, relevant conditions, and information exchanged by the agents. The exact content and source of each input must be documented for the selected examples.

Outputs are a proposed primitive composition or a revised composition, the information used to support it, the checks performed, and any unresolved information or reasons a composition could not be produced.

The representation of a composition remains open. Define it from the intended primitive semantics before choosing implementation structures or judging correctness.

## Proposed method

1. Establish the requirements, available primitives, resource information, and relevant conditions for the example.
2. Determine what information the ontology supplies to the composition decision.
3. Have the defined agents exchange the information needed to propose a composition.
4. Check the proposal against the supplied definitions and constraints, recording missing information and failed checks.
5. Introduce a documented change and determine whether the existing composition remains applicable.
6. Revise and check the composition when required, retaining the original information, the changed information, and the decision record.

The framework must make the use of ontology information observable. Likewise, the evaluation must show what each agent contributes; the presence of an ontology or multiple agents alone does not establish their benefit.

## Dynamic primitive composition

Select explicit changes that exercise dynamic primitive composition. Candidate changes to investigate include changes in product specifications or resource availability, and input from a human; the final choices must be grounded in the selected manufacturing examples.

For each selected change, record the composition before the change, the exact information that changed, the resulting composition, and the checks supporting the result. Include cases where no revision is needed and cases where the available information or resources cannot support a revised composition.

Whether changes occur before execution, during execution, or both is an open decision. If composition can change during execution, the study must specify how completed and ongoing actions are accounted for and evaluate that behavior explicitly.

## Evaluation

Use fixed examples and judging criteria across comparisons. Prepare reference expectations independently and allow multiple valid compositions where the definitions permit them.

Evaluate:

- Whether compositions satisfy the supplied requirements and primitive constraints.
- Whether changes lead to an appropriate revision, an unchanged composition, or an explicit unresolved result.
- Whether ontology information used in decisions is relevant and supported.
- Whether agents obtain and exchange the information required for their decisions.
- The time, number of exchanges, and human corrections required to obtain a checked composition.
- How missing, inconsistent, or outdated information affects the result.

Human inputs and user profiles are scripted before the runs (proposed 2026-11-25). Count the questions and corrections the system produces, and the requests sent to a worker that fall outside the worker's capabilities or break a safety rule. Do not measure a person's performance.

To assess ontology guidance, compare with a method that has the same underlying supplied facts but does not use the ontology's relations or reasoning. The conference method is that baseline (decided 2026-12-04). Document any information differences that cannot be eliminated.

To assess interaction among agents, compare with a method using one agent and the same available information and tools where feasible. Compare dynamic primitive composition with retaining the composition from before the change. Specify which differences each comparison can support before interpreting the results.

Select the number of examples, repetitions where needed, and acceptance criteria after defining the framework. Preserve unsuccessful results as well as successful ones.

Checks against an ontology and supplied definitions do not by themselves establish successful execution. Simulation or physical execution, if included, must be reported with its own setup, observations, and limitations.

## Proposed contribution

The intended contribution is a specified and evaluated framework that connects ontology guidance, agent interaction, and dynamic primitive composition. The evidence should explain both how a composition is obtained and why it is retained or revised after a change.

Novelty and claims of improvement require literature review and measured comparisons. A larger implementation alone is insufficient to establish the journal paper's contribution.

### Proposed challenges and contributions (2026-11-25)

These are proposals. They have not been checked against the literature.

| Challenge | Contribution |
| --- | --- |
| Fixed compositions break when conditions change. Functions are built from primitives ahead of time, so a changed product specification or an unavailable resource means a person rewrites them. | A method that decides, for each change, to keep the composition, revise it, or report that no valid composition exists, and records what changed and why. |
| LLM agents compose freely, with nothing bounding them. They can use a primitive a resource does not have, or act on invented or outdated facts. Input from people arrives in any form. | An ontology-guided framework in which agents propose and the ontology's rules accept, ask back, or reject with a reason. The same check applies to an agent's proposal, a worker's input and a request sent to a worker. |
| Workers are treated as experts who only receive information. A two-way channel between products and workers during a run has not been studied. This needs checking against the literature. | A worker coordinator through which a worker and the agents exchange requests and replies during a run, with requests limited to the worker's capabilities and the safety rules. |
| A vocabulary is not a guardrail. The current ontology names things but has almost no rules, so it cannot reject anything. | The ontology itself, extended with composition rules: which primitives a resource has, what each one needs and changes, and what counts as a change. |
| Ontologies and agents are often added without measuring what they contribute. This claim especially needs checking against the literature. | Measured comparisons: with and without the ontology checks, several agents against one, and revising against keeping the old composition. |

## Relationship to the conference paper

Decided on 2026-12-04: this paper reuses the resource primitives and the matching terms of **Spec2Primitives: From Product Specifications to Resource Primitives in Manufacturing Systems**, and uses its method as the baseline without ontology rules.

Document any reused definitions, implementation, examples, and results. The journal paper's additional evidence should address ontology guidance, agent interaction, and dynamic primitive composition directly.

The conference paper does not use an OWL ontology; it matches requirements to resources with plain data in the ontology's terms (decided 2026-12-04, replacing the decision of 2026-11-26). This paper moves those terms into the ontology, extends it to primitives, workers and changes, and adds the rules that accept or reject.

| | Conference paper | This paper |
| --- | --- | --- |
| Question | Which resource primitives does this product need? | Is a composition valid, and still valid after a change? |
| How requirements are matched | Plain data | Ontology rules |
| When | Before a run | During a run as well |
| A requirement no robot can meet | Reported as unmet, with the reason | Assigned to a worker when the worker provides it |

Both papers are multi-agent (decided 2026-11-25). The conference paper's derivation is therefore not claimed again here; this paper's contribution rests on ontology guidance and on revising a composition when conditions change. This paper is planned for submission while the conference paper is still under review, so the conference submission must be disclosed to the journal.

## Boundaries

The scope does not require a new ontology language, a new general-purpose agent platform, automatic ontology construction, or scheduling optimization. Add such work only if it is necessary to answer a stated research question. A physical run on NIST Task Board #1 is a bonus, not a requirement (decided 2026-11-25).

Do not claim general manufacturing coverage from a limited set of examples. State exactly which primitive definitions, constraints, changes, and execution conditions were evaluated.

## Open decisions

- Which parts of NIST Task Board #1 and NIST Task Board #2 are used, which are simulated, and the relationship to the conference paper's examples.
- The sizes of the scalability ladder, and which resources and boards are added at each size. A ladder is proposed (2026-12-06).
- The representation of a composition. The resource primitives for the UR5e were decided on 2026-12-04.
- The classes, relations and rules added to the ontology, with their exact names, and how the rules are written.
- Whether the order and safety requirements are written as temporal logic formulas (proposed 2026-12-04). To be asked of the advisor.
- The agent definitions, responsibilities, information access, and interactions.
- The kinds of human input the paper covers. A list is proposed (2026-12-05).
- What the worker coordinator contains, and how a worker's capabilities are stated.
- The safety rules, and where they come from.
- The exact wording of the guarantee the paper claims.
- The changes that require dynamic primitive composition.
- Whether changes are handled before execution, during execution, or both.
- The checks, comparison methods, and acceptance criteria. Two studies are proposed (2026-12-06); the scoring rule for study 1 and the number of repeated runs are still to be chosen.
- Whether a simulation and plan-level demonstration of the human part is acceptable to the advisor, or a physical one is expected.
- Where the CAD models and MuJoCo model for NIST Task Board #2 come from. Only its document was found, at `/home/jongh/projects/cais-mfgTL/belt_drive_assembly_instructions v2.docx`.
- Whether a built NIST Task Board #1 is available for a physical run.
- The AEI submission requirements, and whether May 2027 is a fixed date or the author's own target.

## First deliverables

1. One worked example with explicit primitive definitions, ontology information, agent interactions, and a composition.
2. A documented change to that example and a checked result showing whether and how the composition changes.
3. An implementation that records the information and decisions needed to inspect both results.
4. Comparative evaluation with preserved inputs, outputs, checks, and unsuccessful results.
5. A manuscript distinguishing reused work from the journal paper's contributions and evidence.
