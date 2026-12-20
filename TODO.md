# TODO

Written on 2026-12-20 from the chat session of that day. It lists the implementation steps that are still to do, in the order suggested there. The steps that are done are in the code-step table of [README.md](README.md) (steps 1 to 18).

Each item is one small code step: shown in the conversation first, written into the repository only after the author approves it, then added to the README table. "Decided" means the author said so on 2026-12-20. "Proposed" means Claude suggested it and the author has not confirmed it.

## Where things stand

- Steps 1 to 18 are on GitHub (`main`).
- Steps 12 ("auto" and the clarification question), 13a (one agent asks another) and 13b (the LLM decides when to ask): `tests.check_auto`, `tests.check_ask` and `tests.check_asking` passed on 2026-12-20 on spare XMPP ports.
- Step 14 (the resources page) was looked at on 2026-12-20 on a test page with agents that were not started.
- Step 15 (the products page with the 3D view of a CAD file) was looked at on 2026-12-20 on a test page with agents that were not started.
- Step 16 (chat polish: formatted answers and the waiting sign): the waits were followed on 2026-12-20 with the real agents on spare XMPP ports; the page was looked at with agents that were not started.
- Step 17 (header extras: the logo, the model badge and the browser tab's icon) was looked at on 2026-12-20 on a test page with agents that were not started.
- Step 18 (buttons for the answers to a clarification question): `tests.check_auto` passed on 2026-12-21 on spare XMPP ports; the buttons were looked at on a test page with agents that were not started.
- Steps 8 to 18 have not been seen on the page with the real agents yet; restarting the app (Shift+F5, F5) is that test.
- The four website steps proposed for before MuJoCo are done: the resources page, the products page, the chat polish and the header extras. Step 18 added the buttons for the choices of a clarification question. Website items that are still open and could be built now: a time limit for the waiting sign, the message timeline, and voice. The run and results page waits for the method, and the simulation panel for MuJoCo.
- The numbered steps of section 1 (the chat) are done. Decided by the author on 2026-12-20: the web pages of section 2 come next, before the method.

## 1. Chat that finds the right agent

Decided: the operator types in one chat box and does not have to choose an agent. A new agent receives the message and decides who answers: a resource, a product, or the system itself. Decided the same day: it is the central controller agent (CCA), named `cca`, as in the author's earlier work; it was first written as `system`. This replaces the plan of 2026-12-06 in the README, where the product agent was the entry.

- [x] **Step 10: the CCA and its directory.** Written on 2026-12-20; README, code step 10.
  - `agents/central_controller/central_controller_agent.py`: `CentralControllerAgent`, an `LlmAgent` named `cca`. It holds `self.directory`, one line per running agent, and its `information()` is that directory. It holds no product's and no resource's information, and it does not check or decide anything yet.
  - `llm_agent.py`: `CCA_JID = "cca@localhost"`, and a `Register` behaviour that every agent runs once at start. It sends a message with metadata `type` = `register`, `name` and `kind` (the class name), and `describe()` as the body.
  - `agent_creator.py`: `create_cca()`. `ui_main.py`: the CCA starts first, so it is there when the others register.
  - `ui/components/agent_card.py`: an icon for `CentralControllerAgent`.
  - `tests/check_cca.py`: every agent with an LLM is in the directory, and asked "Which agents are running?" the CCA names each of them.
  - Still open: an agent that stops is not removed from the directory. The `describe()` lines are thin; both robots have the same line.
- [x] **Step 11: conversation memory.** Written on 2026-12-20; README, code step 11. As proposed:
  - Each agent remembers its own conversation: a short list of the last few messages it received and what it answered, given to its LLM with each new message.
  - With "auto", every message passes through the CCA, so its list is the whole conversation.
  - Nothing is saved to a file. The memory is gone at restart, and a "New conversation" button on the page clears it.
  - The list is kept in this code, not in OpenAI's stored conversations, so a later change to Claude does not touch it.
  - Every experiment run starts with an empty memory.
  - This is not the journal scope's open item on runtime memory (done / doing / to do), which is about the state of the work.
  - Still open: a reply that is still being written when "New conversation" is pressed appears afterwards and is remembered (the waiting sign in section 2 is the place to settle it). The memory is one list per agent; when agents ask each other (step 13) an agent may need one list per partner.
- [x] **Step 12: "auto" and the clarification question.** Written on 2026-12-20; README, code step 12.
  - The CCA reads the directory and the message, then passes the message on, answers it itself, or asks back.
  - Decided: when the message has no subject and several agents fit (for example "What is the joint range" with two robots), the CCA asks a clarification question, such as "Which robot do you mean: `ur5e` or `xarm6`?". The operator can answer `both`.
  - Proposed: it asks only when it has to. When nothing fits, it asks the operator and does not guess. Every reply is labelled with who answered. The choices can be buttons on the page. The agent picker stays, with "auto" as the default, for testing one agent directly.
  - Needs step 11, so that the answer "ur5e" is connected to the open question.
  - As written: an agent that a message was passed on to answers the operator directly, so the CCA's memory holds the operator's messages and its own decisions, not the agents' answers. The CCA tells the operator "Passed on to ...". The CCA is the "auto" choice in the picker; there is no separate `cca` entry.
  - [x] Buttons on the page for the choices of a clarification question (step 18, done 2026-12-21): the agents that fit, and `both` or `all`.
  - [ ] Still to do: an agent that has stopped is removed from the directory; today a message passed on to it gets no answer.
- [x] **Step 13: agents can ask each other.** As proposed: each agent's LLM gets one tool, to ask another agent a question, with a limit on how many times a question is passed on. Needed for a question such as "can the ur5e grip the medium gear?", which takes the gear's size from the product and the gripper's opening from the robot. The matching step of the method uses the same mechanism.
  - [x] **Step 13a: the messaging.** Written on 2026-12-20; README, code step 13a. `ask_agent(jid, text)` sends a `question` and waits for the `answer`. A question is answered on its own, with no memory used or kept.
  - [x] **Step 13b: the LLM decides when to ask.** Written on 2026-12-20; README, code step 13b. Each agent's LLM has the tool `ask_agent`; the CCA sends the directory to every agent; a question is passed on at most once, because an agent that is answering another agent cannot ask further.
  - [ ] Still to do: an answer between agents is an LLM's sentence. The method needs the same `question` and `answer` messages to carry a fixed form (a requirement with `requires`, an offer with `provides`) that plain code can check.
  - [ ] Still to do, small: an LLM sometimes asks an agent that has nothing to add; the product agent's manual is sent again in every round of the loop.

For the journal paper: the ontology could decide or check which agent answers (noted in the README on 2026-12-06), and a clarification question is a case of the human being asked only on exception, which the scripted answer key can answer in experiments.

## 2. Website UI

Decided: the site looks like the old `cais-spade-llm` site and stays organized, with no bridge. The five rules are in the README, step 8. The title stays "Penn State CAIS Lab Multi-Agent Manufacturing System".

Proposed, before MuJoCo; each is one small step:

- [x] **Chat polish** (step 16, done 2026-12-20). A waiting sign while a reply is awaited, with the agent's name and the seconds. Formatted answers: an answer is drawn as Markdown, the operator's message as typed.
  - [ ] Still to do, small: the sign has no time limit, so it keeps counting when an agent never answers, until "New conversation" is pressed.
- [x] **Resources page** (step 14, done 2026-12-20), `ui/pages/resources.py`: for each resource, its facts with value and source, the facts marked `missing`, and its primitives with what each needs and does. Left out, proposed by Claude: each fact's `note`, the file's `sources` list and `status` line, and `changes_from_the_old_code`.
- [x] **Products page** (step 15, done 2026-12-20), `ui/pages/products.py`: each manual as a link that opens the PDF, the list of CAD files, and a 3D view of a CAD file on clicking it (asked for by the author). Still to do, proposed by Claude: cards that fold shut when there are several products; trying "auto" in the chat with two products.
- [x] **Header extras** (step 17, done 2026-12-20). The old site's logo left of the title, a badge with the model name where the old site had the mode badge, and the same logo as the browser tab's icon.

Later, when there is something to show:

- [ ] Run and results page: the instruction, the ordered resource primitives with their sources, and the unmet requirements. Needs the method.
- [ ] Message timeline: which agent said what to which. Needs agents talking to each other; they do since step 13b, so this could be built now.
- [ ] **Control page**, `ui/pages/control.py`, with the simulation panel `ui/components/simulation_controls.py`. Needs the MuJoCo scene and the UR5e controller (section 3). Proposed by Claude on 2026-12-21, when the author asked whether to have the old framework's controls page and what happens when real control comes. The author asked for it to be written down here and has not decided it.
  - One page for simulated and physical robots, not one page for each.
  - Simulation: start, stop and reset the scene.
  - Each robot's state: its joint angles, and whether its gripper is open or closed.
  - Run one primitive by hand: pick `move_joints`, `move_cartesian`, `open_gripper` or `close_gripper`, fill in its parameters, and run it. The form is drawn from the robot's `primitives.json`. This takes the place of the old page's driving with the arrow keys.
  - A badge on each robot: "simulation" or "physical".
  - The page does not talk to MuJoCo. It sends a request through the User agent to the robot's agent, and the robot's agent runs the primitive on the controller it has. This is the website's rule that pages act through the User agent.
  - Real control later: one more controller file for each robot, with the same four primitives (for the UR5e, through the author's own RTDE server); one setting for each robot that says which controller it uses; and on the page, a confirmation before a primitive runs on a physical robot, and a stop button.
  - Not taken over from the old page (`ui/pages/control.py`, 8,091 lines): launching Gazebo variants, the form for the hardware IP addresses, the digital twin. MuJoCo runs inside the program, so there is nothing to launch or to clean up.
- [ ] Voice, `ui/components/voice.py` (README, "Plans for later").

## 3. MuJoCo

Proposed order. It does not depend on the LLM. It should come before the composition step, because the positions of the board and the parts come from MuJoCo's known poses (decided 2026-12-04).

- [ ] Add `mujoco` to `requirements.txt` and `.venv`.
- [ ] A model of each arm with its gripper: the UR5e with the OnRobot RG2, the xArm 6 with the UFACTORY xArm Gripper. The benchmark folder (`cais-spec2primitives-sim_benchmark`) has a UR5e scene generated from URDF to look at.
- [ ] **Scene:** one UR5e and the board, loaded without a window, with the poses read back. Then the xArm 6 and the trays.
- [ ] **Controller:** `resources/robot/ur5e/mujoco_controller.py` runs the four primitives. Run a hand-written list for the medium gear; this is also the worked example the README still owes.
- [ ] The page's button to start and stop the simulation. It is part of the control page proposed in section 2.
- [ ] Settle the facts still `missing` in the two `primitives.json` files: `tcp_offset`, the gripper force, `named_poses`; for the xArm 6 also the closed gripper width.

To know beforehand:

- MuJoCo collides a mesh as its convex hull, so the board's holes and the gears' bores are solid unless the meshes are split. Attach and detach placement avoids this for the demonstration; low-level control is out of scope (decided 2026-12-15).
- The README drops the simulation if it is not running by 7 February 2027.

## 4. The method (the paper)

Proposed order, following "Proposed method" in [CONFERENCE_PAPER_SCOPE.md](CONFERENCE_PAPER_SCOPE.md).

- [ ] The product agent records the requirements for one instruction, such as "assemble the medium gear".
  - Proposed: this also equips the product agent. The manual is read once, and each requirement is written to a file with the passage it came from, as the robots' facts are in `primitives.json`. Today the product agent keeps nothing: it sends the whole manual to the LLM with every question.
  - Proposed: sending the whole manual each time stays as a switch. It is the journal paper's column without the ontology.
- [ ] A CAD tool next to `tools/documents.py` (for example `tools/cad.py`). An STL cannot be given to the LLM like a PDF, so code measures each file (size, hole centres) and gives the LLM the numbers with the file as their source. The 34 STL files are in `spec2primitives/products/nist_task_board_1/cad/` since 2026-12-20.
- [ ] Matching requirements to resources in plain data (`requires`, `provides`, `isRealizedBy`). The names of the capabilities are still an open decision in the conference scope.
- [ ] The geometry function, and the resource agent's ordered list of resource primitives with a source for every value.
- [ ] The plain checks, including "every quoted passage appears in the document". Today nothing checks an LLM's answer against the manual.
  - These are the deterministic accept/reject checks of the conference claim (decided 2026-12-15). The LLM proposes, and fixed code accepts or rejects. Proposed checks: every primitive is in that robot's list, every value is inside the robot's limits, every requirement is either met or reported as unmet.
  - Proposed: the main number of the evaluation is what the checks caught, against a single LLM given the same information (that comparison is itself a proposal in the conference scope, not confirmed). Include at least one part that a robot cannot handle.
- [ ] The result written to a file.
- [ ] One example worked by hand (README, "Starting work", step 3). The checkpoint for it was 12 December 2026.

Checkpoints in the README: 10 January 2027, the code reproduces one example end to end; 31 January, all examples and one comparison have been run; 1 March, submission to CASE 2027.

## Suggested order

Two orders were proposed by Claude on 2026-12-20. The author has decided neither. The author's answer to the second was to write it down as a to-do; the chat stays the current focus.

First proposal:

1. Step 10, the CCA (done 2026-12-20).
2. Steps 11 and 12, so that the chat needs no choosing.
3. The rest of the UI in section 2.
4. The MuJoCo scene.
5. The method, with step 13 when the agents start to exchange requirements and offers.

Second proposal, made later the same day, when the author asked what makes the version without an ontology a contribution:

- [ ] The product agent records the requirements for one instruction (section 4).
- [ ] Agents ask each other (step 13), used to match requirements to robots.
- [ ] The robot's agent composes its resource primitives, and the plain checks accept or reject.
- [ ] MuJoCo runs the accepted list.
- [ ] Steps 11 and 12 (memory, "auto" and the clarification question), and the rest of the UI.

The reason for the second proposal. The version without an ontology is built once and does three jobs: it is the conference paper's method, it is the journal paper's baseline (decided 2026-12-04), and it is what the ontology is later put into. Two kinds of interaction are in it:

- Agents talking to each other: the product agent sends requirements, and the robots answer with what they provide and their resource primitives. This is the method itself.
- The operator chatting with the agents: the conference paper needs only that one instruction gets in and the result comes back (decided 2026-12-15, "a single human instruction is enough"). Memory and the clarification question matter more for the journal paper's human part.

The chat, the CCA, the memory and the website are ordinary agent building and make the system easier to use. Only sections 3 and 4 move the conference paper forward.
