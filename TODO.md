# TODO

Written on 2026-12-20 from the chat session of that day. It lists the implementation steps that are still to do, in the order suggested there. The steps that are done are in the code-step table of [README.md](README.md) (steps 1 to 44).

Each item is one small code step: shown in the conversation first, written into the repository only after the author approves it, then added to the README table. "Decided" means the author said so on 2026-12-20. "Proposed" means Claude suggested it and the author has not confirmed it.

## Where things stand

- Steps 1 to 18 are on GitHub (`main`).
- Steps 12 ("auto" and the clarification question), 13a (one agent asks another) and 13b (the LLM decides when to ask): `tests.check_auto`, `tests.check_ask` and `tests.check_asking` passed on 2026-12-20 on spare XMPP ports.
- Step 14 (the resources page) was looked at on 2026-12-20 on a test page with agents that were not started.
- Step 15 (the products page with the 3D view of a CAD file) was looked at on 2026-12-20 on a test page with agents that were not started.
- Step 16 (chat polish: formatted answers and the waiting sign): the waits were followed on 2026-12-20 with the real agents on spare XMPP ports; the page was looked at with agents that were not started.
- Step 17 (header extras: the logo, the model badge and the browser tab's icon) was looked at on 2026-12-20 on a test page with agents that were not started.
- Step 18 (buttons for the answers to a clarification question): `tests.check_auto` passed on 2026-12-21 on spare XMPP ports; the buttons were looked at on a test page with agents that were not started.
- Step 19 (MuJoCo loads the UR5e's model without a window): `tests.check_mujoco` passed on 2026-12-21 in the repository's `.venv`. It is written and not on GitHub yet.
- Step 20 (the control page: Start, Stop and Reset for MuJoCo, and a 3D view): `tests.check_simulation` passed on 2026-12-21 in the repository's `.venv`; the page was tried by a headless browser on a test page with agents that were not started. It is written and not on GitHub yet.
- Step 21 (the LLM is Claude Haiku 5.5, `claude-haiku-5-5`, not `gpt-6.1-terra`): the seven chat checks were run from the repository on 2026-12-21 on spare XMPP ports. Six passed. `tests.check_asking` failed its third check: the CCA's LLM wrote `ur5e@localhost` where the name `ur5e` belongs, and the CCA answered "I could not pass this on." In a copy this happened in 3 of 40 decisions. It is written and not on GitHub yet.
  - [x] Step 22, written on 2026-12-21 (proposed by Claude, approved by the author): the CCA's form lists the names that may be written in `"agents"`, so the LLM cannot write an address (0 of 40 in a copy). From the repository `tests.check_asking` then passed twice, and `tests.check_auto` and `tests.check_cca` passed. Written and not on GitHub yet.
  - [x] Step 23, written on 2026-12-21 (asked for by the author): the settings (`LLM_MODEL`, `LLM_EFFORT`, `MAX_TOKENS`, `CCA_JID`, `MEMORY_LENGTH`, `ANSWER_WAIT`, `MAX_ASKS`) are in `spec2primitives/settings.py`, not in `llm_agent.py`. From the repository all seven chat checks, `tests.check_mujoco` and `tests.check_simulation` passed. Written and not on GitHub yet.
  - [x] `openai` is out of `requirements.txt` since step 28 (2026-12-21); nothing imported it. It is still installed in `.venv`. `OPENAI_API_KEY` in `.env` is no longer read.
- Step 24 (the UR5e's real look: its display meshes with their colours): `tests.check_simulation` and `tests.check_mujoco` passed on 2026-12-21 in the repository's `.venv`; the page was tried by a headless browser on a test page with agents that were not started. It is written and not on GitHub yet.
- Step 25 (the two files that make a robot's MuJoCo model are in `simulation/converters/`, not in `tools/`): from the repository on 2026-12-21 the tool made the same model and meshes from its new place, and `tests.check_mujoco` and `tests.check_simulation` passed. It is written and not on GitHub yet.
- Step 26 (the texts given to every agent's LLM are in `agents/prompts.py`, not in `llm_agent.py`): the texts are the same, word for word; `tests.check_chat` and `tests.check_asking` passed on 2026-12-21 on spare XMPP ports. It is written and not on GitHub yet.
- Step 27 (how an agent communicates is in `agents/communication/`: `human_to_agent.py` and `agent_to_agent.py`; `llm_agent.py` has 140 lines): all seven chat checks passed from the repository on 2026-12-21 on spare XMPP ports, and `tests.check_mujoco` and `tests.check_simulation` passed. It is written and not on GitHub yet.
- Step 28 (the simulation's model file and tick are in `settings.py`; `openai` is out of `requirements.txt`): `tests.check_mujoco` and `tests.check_simulation` passed on 2026-12-21. It is written and not on GitHub yet.
- Step 29 (the CCA's instructions are a text file that its setup in `initialization/` names): the text is the same, character for character; `tests.check_cca`, `tests.check_auto` and `tests.check_asking` passed from the repository on 2026-12-21 on spare XMPP ports. It is written and not on GitHub yet.
- Step 30 (the product and resource agents have instructions of their own, text files that their setup files name): all seven chat checks passed from the repository on 2026-12-21 on spare XMPP ports. It is written and not on GitHub yet.
  - [x] Closed in step 31 (2026-12-21): a question between agents says who asks, and the answering agent writes its name with each fact (48 of 48 answers in the measurement). It was: an agent that answers another agent's "What is your reach?" sometimes writes "Your reach is 700 mm" where "My reach" is meant (2 of 12 without the new instructions, 0 of 12 with them, once in the checks with them). The value is right, but the asking agent's LLM could take it for its own. Proposed by Claude, not tried: the question says which agent asks.
- Step 32 (one agent asks several agents at once, `agents/communication/agent_to_multiple_agents.py`): `tests.check_ask_agents`, `tests.check_ask`, `tests.check_asking` and `tests.check_chat` passed from the repository on 2026-12-21 on spare XMPP ports. Nothing in the program calls it yet. It is written and not on GitHub yet.
- Step 33 (self-communication, `agents/communication/self_communication.py`, and the product agent's `record_requirements()`): `tests.check_requirements` passed twice from the repository on 2026-12-21. Step 34 took the product agent's part out again.
- Step 34 (the part of step 33 written for assembly is taken out; the author wants a general framework): `product_agent.py` is as before step 33, `RECORD_REQUIREMENTS` and `tests/check_requirements.py` are removed, and `tests.check_self` is new. It passed twice from the repository on 2026-12-21 and needs no XMPP server. `ask_self()` stays; nothing in the program calls it yet. It is written and not on GitHub yet.
- Step 35 (an instruction file for each robot and each product, as role and responsibilities): `tests.check_chat`, `tests.check_ask` and `tests.check_manual` passed from the repository on 2026-12-21 on spare XMPP ports. It is written and not on GitHub yet.
- Step 36 (the robots' setup files are in `initialization/resources/robots/`; `get_init_files()` also looks in subfolders): `tests.check_self` and `tests.check_chat` passed from the repository on 2026-12-21. It is written and not on GitHub yet.
- Step 37 (the CCA's instructions as role and responsibilities, 15 short lines): counted 40 of 40 on five messages in a copy; `tests.check_cca`, `tests.check_auto` and `tests.check_asking` passed from the repository on 2026-12-21 on spare XMPP ports. It is written and not on GitHub yet.
- Step 38 (the scene: one table, the UR5e on its middle, starting in the old home pose with its tool pointing down): tried first in a copy; `tests.check_simulation` (8 of 8) and `tests.check_mujoco` passed from the repository on 2026-12-21. The control page was pictured in the copy by a headless browser with agents that were not started. It is written and not on GitHub yet.
- Step 39 (the OnRobot RG2 on the UR5e's `tool0`, in the UR5e's model file, open in the home pose): tried first in a copy; the converter ran from the repository, and `tests.check_mujoco` (6 of 6) and `tests.check_simulation` (8 of 8) passed there on 2026-12-21. The control page was pictured in the copy by a headless browser with agents that were not started. It is written and not on GitHub yet.
- Step 40 (a second table, and the xArm 6 with its UFACTORY xArm Gripper on it; the UR5e and its table moved to the old two-robot places): tried first in a copy, which was lost before the step was written; the step was written from what had been shown. From the repository on 2026-12-21: the converter ran for the xArm 6, and `tests.check_simulation` (8 of 8) and `tests.check_mujoco` (6 of 6) passed. The control page was pictured from the repository by a headless browser with agents that were not started. It is written and not on GitHub yet.
- Step 41 (a shape's file is sent with `Cache-Control: no-cache`, after the browser drew the UR5e with the files of the earlier scene): the fault and the fix were tried outside the repository with a headless browser; `tests.check_simulation` and `tests.check_mujoco` passed from the repository on 2026-12-21. A browser that still holds old files needs one reload without its kept files (Ctrl+Shift+R). It is written and not on GitHub yet.
- Step 42 (a motor on each arm joint of both robots, in each robot's model file; started, the arms hold the home pose): tried first in a copy; from the repository on 2026-12-21 the converter ran for both robots, and `tests.check_simulation` (8 of 8) and `tests.check_mujoco` (7 of 7) passed. The page was pictured in the copy, started, by a headless browser with agents that were not started. It is written and not on GitHub yet.
- Step 43 (one motor for each gripper, on the joint most of its other joints follow; started, the fingers stay open, and each gripper closes and opens): tried first in a copy; from the repository on 2026-12-21 the converter ran for both robots, and `tests.check_simulation` (9 of 9) and `tests.check_mujoco` (8 of 8) passed. The page was pictured in the copy, started, with the grippers open and closed. It is written and not on GitHub yet.
- Step 44 (manual control on the control page: a robot's joints and gripper moved with buttons or keys; the UR5e's first joint freed): tried first in a copy; from the repository on 2026-12-21 the converter ran for both robots, `tests.check_simulation` (10 of 10) and `tests.check_mujoco` (8 of 8) passed, and a headless browser pressed Start, the keys and the buttons on a trial page with agents that were not started. It is written and not on GitHub yet.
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
  - The list is kept in this code, not in OpenAI's stored conversations, so a later change to Claude does not touch it. (The change to Claude came in step 21, on 2026-12-21; the list and `remember()` did not change, and `tests.check_memory` passed.)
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
- [ ] **Control page**, `ui/pages/control.py`. Its simulation part was built in step 20 (2026-12-21): Start, Stop and Reset in `ui/components/simulation_controls.py`, and a 3D view in `ui/components/simulation_view.py`. The rest of the list below needs the MuJoCo scene and the UR5e controller (section 3). Proposed by Claude on 2026-12-21, when the author asked whether to have the old framework's controls page and what happens when real control comes. The author asked for it to be written down here, and on the same day for the simulation part to be built; the rest is not decided.
  - One page for simulated and physical robots, not one page for each.
  - Simulation: start, stop and reset the scene. Done in step 20.
  - Each robot's state: its joint angles, and whether its gripper is open or closed. Done in step 44, in the manual control card, for the robot that is picked.
  - Manual control, asked for by the author on 2026-12-21 ("control the robots with keyboard or web page like I used to do it for my old framework"). The author's order: joints and grippers first, then the arrow keys.
    - [x] Joints and grippers, in steps, with buttons and letter keys. Done in step 44, `ui/components/manual_control.py`.
    - [ ] Cartesian mode: the arrow keys and PageUp/PageDown move the tool in x, y and z, as on the old page. Asked for by the author on 2026-12-21. It needs a solver that turns a movement of the tool into movements of the joints, which `move_cartesian` needs too.
    - [ ] Continuous mode: a joint, or the tool, moves at a set speed for as long as a key or a button is held, and stops when it is let go. The author said on 2026-12-21 that the robots should be controlled this way too, not only in steps. The old page had it ("smooth hold"), with a speed in mm/s and in °/s. It needs a safe stop for a release that the page never sees.
    - The card calls the simulation directly, a second exception to the rule in the last line of this list. Chosen by Claude in step 44 and not said before writing; for the author to keep or change.
  - Run one primitive by hand: pick `move_joints`, `move_cartesian`, `open_gripper` or `close_gripper`, fill in its parameters, and run it. The form is drawn from the robot's `primitives.json`. This takes the place of the old page's driving with the arrow keys.
  - A badge on each robot: "simulation" or "physical".
  - To run a primitive, the page does not talk to MuJoCo. It sends a request through the User agent to the robot's agent, and the robot's agent runs the primitive on the controller it has. This is the website's rule that pages act through the User agent. The exception, since step 20: Start, Stop and Reset call the simulation directly, because they belong to no single agent.
  - Real control later: one more controller file for each robot, with the same four primitives (for the UR5e, through the author's own RTDE server); one setting for each robot that says which controller it uses; and on the page, a confirmation before a primitive runs on a physical robot, and a stop button.
  - Not taken over from the old page (`ui/pages/control.py`, 8,091 lines): launching Gazebo variants, the form for the hardware IP addresses, the digital twin. MuJoCo runs inside the program, so there is nothing to launch or to clean up.
- [ ] Voice, `ui/components/voice.py` (README, "Plans for later").

## 3. MuJoCo

Proposed order. It does not depend on the LLM. It should come before the composition step, because the positions of the board and the parts come from MuJoCo's known poses (decided 2026-12-04).

- [x] Add `mujoco` to `requirements.txt` and `.venv`. Done in step 19: `mujoco==3.17.0`.
- [x] The UR5e's arm as a MuJoCo model, `resources/robot/ur5e/mujoco_model.xml`, made from Universal Robots' URDF by `simulation/converters/urdf_to_mujoco.py` (in `tools/` until step 25). Done in step 19; no gripper and no motors yet.
- [x] The UR5e's real look: its display meshes with their colours, in the model and on the control page. Done in step 24 (2026-12-21), after the author asked why the page did not show the actual robots.
- [x] The xArm 6's arm as a MuJoCo model, `resources/robot/xarm6/mujoco_model.xml`, made by the same converter from UFACTORY's `xarm_description`. Done in step 40 (2026-12-21), with its gripper; the six joint ranges equal those in its `primitives.json`. Its display meshes are STL files whose colour the URDF gives by name, which the converter reads since step 40. No motors yet.
- [x] The grippers. The OnRobot RG2 on the UR5e: done in step 39 (2026-12-21), in the UR5e's model file. The UFACTORY xArm Gripper on the xArm 6: done in step 40 (2026-12-21), in the xArm 6's model file; UFACTORY's own URDF holds it. Each has one motor since step 43.
- [ ] Motors for the joints, so that the arm holds a pose and moves to one. Decided by the author on 2026-12-21: motors, and not joint angles set directly; in each robot's model file; the arms holding first.
  - [x] A motor on each arm joint; started, both arms hold the home pose. Done in step 42 (2026-12-21).
  - [x] Motors for the grippers, asked for by the author on 2026-12-21. Done in step 43 (2026-12-21): one motor for each, on `ur5e_rg2_finger_joint` and `xarm6_drive_joint` as the scene names them.
  - [ ] A force limit for the RG2's motor, and gripping a part. Neither is tried yet.
  - [x] Something that changes a motor's target: `set_target()` in `simulation/simulation.py`, used by the manual control card. Done in step 44.
  - [ ] The controller, below, which changes the targets to run a primitive.
- [ ] **Scene:** `simulation/scene.xml`. Begun in step 38 (2026-12-21): one table and the UR5e on its middle, in the home pose. Since step 40 (2026-12-21): two tables side by side, the UR5e on one and the xArm 6 on the other, each in its home pose with its gripper open.
  - Said by the author on 2026-12-21: it does not have to look exactly like the old Gazebo simulation; a similar setup is wanted, starting with the UR5e on a table, in a pick and place pose. This settles the question left open earlier that day, which old setting was meant.
  - Chosen by Claude in step 38 and shown before writing: the layout of the old `ros2/cais_lab_robotics/worlds/single_table.world` with `launch/ur5e_rg2_gazebo.launch.py` (one table at the origin, the UR5e at (0, 0, 1.021) turned 180°), and that launch file's home pose, `UR5E_HOME_RAD`. Step 40 keeps the home pose and replaces the layout.
  - Said by the author on 2026-12-21: "Afterwards I want the xarm6 on the other table", and then "write the xarm and its gripper now".
  - Chosen by Claude in step 40 and shown before writing: the layout of the old two-robot world (described in the last line of this item): the tables at y = 0.40 and y = -0.40, the UR5e at (0, 0.50, 1.021) and the xArm 6 at (0, -0.50, 1.021), both turned 180°, and the old launch file's home pose for the xArm 6. This moved the UR5e and its table from step 38's place. The table is in a file of its own, `simulation/models/table.xml`, and the scene calls the two `table_1_` (the UR5e's) and `table_2_` (the xArm 6's).
  - [ ] Still to add, in the author's order (the RG2 gripper on the UR5e, asked for next by the author on 2026-12-21, is done in step 39, and the xArm 6 on the other table, asked for after it, in step 40): the board (the plate `GMC_Laser_Plate_Virtual`, the gear plate and its three shafts; the STL files are in `products/nist_task_board_1/cad/`); the loose parts and what they lie on. Not decided: where on the tables the board and the parts go; the old two-robot world has a place for each (the next line).
  - The old two-robot world, whose tables and robots are in the scene since step 40, and whose other things are not: `worlds/table_spec2primitives.world` with `launch/xarm6_ur5e_gazebo.launch.py`: two tables side by side at y = 0.40 and y = -0.40; the xArm 6 at (0, -0.50, 1.021) and the UR5e at (0, 0.50, 1.021), both turned 180° (this list said 0.62 before; the launch file says 0.50 on `main`, `icra-2027` and `recovery-framework-journal`); the board's plate in the middle with the gear plate and three shafts; three flat printer stand-ins with a camera over each, and an assembly camera; the loose parts (four square keys, four round pegs, three gears). That world names the table at y = +0.40 `table_xarm6`, although the UR5e stands on it.
- [ ] **Controller:** `resources/robot/ur5e/mujoco_controller.py` runs the four primitives. Run a hand-written list for the medium gear; this is also the worked example the README still owes.
- [x] The page's buttons to start, stop and reset the simulation. Done in step 20, on the control page.
- [ ] Settle the facts still `missing` in the two `primitives.json` files: `tcp_offset`, the gripper force, `named_poses`; for the xArm 6 also the closed gripper width.

To know beforehand:

- Since step 38 the simulation's model is the scene file, and the floor is in it. The start pose is the scene's key `home`: since step 39 thirteen numbers, the arm's six angles and the RG2's seven; since step 40 twenty-five, with the xArm 6's six angles and its gripper's six. Every joint added to the scene later (a loose part) needs its numbers there too.
- Seen in step 39, for the facts and the controller: the RG2's URDF puts its gripping point (`gripper_tcp`) 0.218 m beyond the flange; `tcp_offset` is still `missing` in the UR5e's `primitives.json`, and the old plant model had -0.218. The URDF's `finger_width` is an approximation of the opening: at 0.11 the model's finger tips are 97 mm apart, at 0.02 they are 21 mm apart, where `primitives.json` says 0.11 m open and 0.02 m closed. `finger_width` moves a link of one gram that the six finger joints are tied to; whether a motor on it moves the fingers well has to be seen with the motors.
- Seen in step 43, for the controller and for gripping. (1) The RG2's motor takes the angle of `rg2_finger_joint`, not the opening: angle = 0.785398 − 10.384705 × width, so 0.11 m open is −0.357 rad, the UR5e's `gripper_closed_width_m` of 0.02 m is 0.578 rad, and 0 m is 0.785 rad. The model holds the two numbers in the tie between `rg2_finger_joint` and `rg2_finger_width`, and `rg2_finger_width` reads the opening. The xArm Gripper's motor takes `drive_joint`'s angle, 0 open to 0.85 rad closed. For both, closed is the upper end of the motor joint's range. (2) The RG2's motor can push with up to 1000 N m, the maker's number for `finger_joint`, which is no limit. The maker's 40 N is on the width joint; through the tie's ratio it is 40 / 10.384705 = 3.85 N m on `finger_joint`. Not written; to settle when a part is gripped. (3) A gripper's fingers pass through each other, so closed on nothing they stop at the motor's target. (4) A motor's target set at once, as the check does, closes a gripper in about 0.8 s; the makers' top speeds (0.127 m/s for the RG2's width, 0.5 rad/s for `drive_joint`) are in the URDF files and not in the model. (5) Why a motor on `rg2_finger_width` failed: MuJoCo's tie pulls in proportion to the inertia of what it ties, and that joint's link is one gram. The added inertia of 0.005 kg m² at each tied joint is what makes the ties hold; half closed and pushed outward with 5 N at each fingertip link, the fingers gave 0.1 mm (RG2) and 0.2 mm (xArm Gripper).
- Seen in step 42, in trials outside the repository on 2026-12-21, for the steps that follow. (1) Started, the UR5e's tool dips 6.4 mm and the xArm 6's 3.5 mm; with each link's weight carried by the model (MuJoCo's `gravcomp` on each link) both were 0.00 mm. Not decided whether to add it. (2) The UR5e's first joint does not turn with its motor while its base and shoulder collision meshes collide: sent 0.8 rad away, it stayed. With that pair left out of collision it turned and arrived; step 44 leaves it out, for every robot's base and first link. MuJoCo leaves out the collision between a link and the link it is jointed to, but not when that link stands still, as a robot's base does. (3) With the touching finger pairs left out of collision, the xArm Gripper closed to 0.85 rad and opened to 0 with one motor on `drive_joint`, the five other joints following; MuJoCo Menagerie's xArm 7 model leaves out the same pairs. The RG2 did not work with one motor on `finger_width`: its finger joints did not follow that number. It needs a solution of its own. (4) Each arm's first and last joint, their targets moved 0.8 rad in 2 s, were within 0.0001 rad of the target two seconds later. (5) One stiffness and damping (2000, 400) held both arms; Menagerie uses smaller values for wrists, and an inertia of 0.1 for each motor's rotor (`armature`), which made no difference to holding here.
- Seen in step 40, for the facts and the controller: UFACTORY's URDF puts the xArm Gripper's gripping point (`link_tcp`) 0.172 m beyond the flange (`link_eef`); `tcp_offset` is still `missing` in the xArm 6's `primitives.json`. The gripper is open at `drive_joint` 0 and the joint goes to 0.85 rad; five finger joints follow it through ties. How wide the fingers are apart at 0 and at 0.85 has not been measured.
- Seen in step 40: in both grippers some finger links' collision meshes touch each other in the home pose (the RG2's inner finger and inner knuckle on each side; the xArm Gripper's inner knuckle with the finger and with the outer knuckle on each side). It has to be settled when the fingers get a motor, like the next line.
- Not written in step 40: a model check for the xArm 6. `tests/check_mujoco.py` looks at the UR5e's model only; the xArm 6's model is checked only through the scene, in `tests/check_simulation.py`.
- Seen in step 38: the UR5e's base and shoulder collision meshes touch each other in every pose (MuJoCo reports contacts between `base_link_inertia` and `shoulder_link`). It has been so since step 19. It rubs on the first joint, so it has to be settled with the motors.
- Open after step 19: whether the meshes go into git (392 KB for the UR5e, 2.4 MB for the xArm 6). Since step 24 the UR5e's folder is 6.3 MB, because it also holds the display meshes; since step 39 it is 8.4 MB, with the RG2's. Since step 40 the xArm 6's folder is 9.6 MB, with its gripper and the display meshes: for 13 of its 14 links the maker's one STL file is kept twice, once for colliding and once for showing. The UR5e's model turns the elbow ±180° where the manual says ±360°. The models say `tool0` and `joint1` where the `primitives.json` files say `ur5e_tool0` and `xarm6_joint1`, so the robot's name has to be put in front when the arm goes into the scene; step 38 does this for the UR5e, with `prefix="ur5e_"` in the scene file, and step 40 for the xArm 6, with `prefix="xarm6_"`. The reading of "reach" in `tests/check_mujoco.py` fits the UR5e and not the xArm 6.
- MuJoCo collides a mesh as its convex hull, so the board's holes and the gears' bores are solid unless the meshes are split. Attach and detach placement avoids this for the demonstration; low-level control is out of scope (decided 2026-12-15).
- The README drops the simulation if it is not running by 7 February 2027.

## 4. The method (the paper)

Proposed order, following "Proposed method" in [CONFERENCE_PAPER_SCOPE.md](CONFERENCE_PAPER_SCOPE.md).

- [ ] The product agent records the requirements for one instruction, such as "assemble the medium gear". Open again. Step 33 (2026-12-21) wrote it as self-communication, with a form whose fields were named for assembly, inside `product_agent.py`. The author said the same day that assembly is only one manufacturing process and that the framework must be general, so step 34 took it out. `ask_self()` in `agents/communication/self_communication.py` stays and names no process.
  - [ ] Not decided, the author's to settle: where the form of a record for one manufacturing process belongs, so that the agents' code stays general. See the README, "Decisions (2026-12-21)", "A general framework".
  - Kept from step 33's trials, for when this is taken up again: for the medium gear the manual gives no pair of features and no process in words; only Figure 1(b) shows where the gear ends up. "assemble the USB connector" gave the female connector being bolted to the board, which is building the board: the manual is fabrication instructions, and the testing procedures are "TBD" there. For a part the documents do not have, the sentence "If your documents have no such part, give no entry." was needed.
  - Stated by the author on 2026-12-21: this version must leave room for improvement when the ontology is integrated. See the README, "Decisions (2026-12-21)", "Room for the ontology".
  - Proposed: this also equips the product agent. The manual is read once, and each requirement is written to a file with the passage it came from, as the robots' facts are in `primitives.json`. Today the product agent keeps nothing: it sends the whole manual to the LLM with every question.
  - Proposed: sending the whole manual each time stays as a switch. It is the journal paper's column without the ontology.
- [ ] A CAD tool next to `tools/documents.py` (for example `tools/cad.py`). An STL cannot be given to the LLM like a PDF, so code measures each file (size, hole centres) and gives the LLM the numbers with the file as their source. The 34 STL files are in `spec2primitives/products/nist_task_board_1/cad/` since 2026-12-20.
- [ ] Matching requirements to resources in plain data (`requires`, `provides`, `isRealizedBy`). The names of the capabilities are still an open decision in the conference scope.
- [ ] The geometry function, and the resource agent's ordered list of resource primitives with a source for every value.
- [ ] The plain checks, including "every quoted passage appears in the document". Today nothing checks an LLM's answer against the manual.
  - Tried in a copy on 2026-12-21 with `pypdf`: of the sources recorded in step 33's trials, all 97 were in the manual's text, figure captions included. The check is not in the repository; it needs a package that reads a PDF's text.
  - These are the deterministic accept/reject checks of the conference claim (decided 2026-12-15). The LLM proposes, and fixed code accepts or rejects. Proposed checks: every primitive is in that robot's list, every value is inside the robot's limits, every requirement is either met or reported as unmet.
  - Proposed: the main number of the evaluation is what the checks caught, against a single LLM given the same information (that comparison is itself a proposal in the conference scope, not confirmed). Include at least one part that a robot cannot handle.
- [ ] The result written to a file.
- [ ] One example worked by hand (README, "Starting work", step 3). The checkpoint for it was 12 December 2026.

Checkpoints in the README: 10 January 2027, the code reproduces one example end to end; 31 January, all examples and one comparison have been run; 1 March, submission to CASE 2027.

## 5. Organization of files

Talked through on 2026-12-21, after the author asked whether the files were organized well. Each item is a code step of its own, shown first. None changes what the framework does, except the last.

Said by the author on 2026-12-21:

- `tools/` keeps its name. Turned down: `readers`, a top-level `scripts/`, `common`.
- The files that make a robot's MuJoCo model belong to the simulation.
- The texts given to an LLM go in a file inside `agents/`.
- A folder for communication, with names that are formal and general. Turned down: `asking`, `directory`, `operator_chat.py`, `agent_questions.py`, `cca_registration.py`. The author chose naming by who communicates, and pointed to the RCIM 2026 paper ("Adaptive task planning and coordination in multi-agent manufacturing systems using large language models") for the terms.

The steps:

- [x] `urdf_to_mujoco.py` and `display_meshes.py` from `tools/` to `simulation/converters/`. Done in step 25.
- [x] `agents/prompts.py`: the rules given to every agent's LLM (`RULES`, `ASK_RULE`, `NO_MORE_ASKS`), which were in `llm_agent.py`. Done in step 26.
- [x] `agents/communication/`, with the terms of Section 4.3 of the RCIM paper. Done in step 27. The two file names were proposed by Claude and shown to the author, who approved the step.
  - `human_to_agent.py`: the chat inbox and the conversation memory, from `llm_agent.py`.
  - `agent_to_agent.py`: one agent asks another, from `llm_agent.py`.
  - Registration with the CCA stays in `llm_agent.py`. The author asked whether it needs a file of its own; Claude recommended not. `llm_agent.py` went from 246 lines (257 before step 26) to 140.
  - All seven chat checks were run again after this step, and passed.
- [x] The CCA's instructions (258 words, which were in `central_controller_agent.py`) into `initialization/`, as a text file the CCA's setup names. Decided by the author on 2026-12-21; done in step 29.
- [x] The product and resource agents' own instructions, the same way: a text file that each setup file names. The author asked about them on 2026-12-21. In the RCIM paper each PA and each RA is initialized with instructions (its role and responsibilities). Done in step 30, with short texts by Claude that state the role each agent has today; they are to grow with the method (section 4).
  - [x] One instruction file for each resource and each product, as "Role" and "Responsibilities", one sentence or item to a line. Decided by the author on 2026-12-21; done in step 35.
- [x] The CCA's instructions in the same form. Said by the author on 2026-12-21: the text is too specific, it should be general and formal, and its passage on `pass_on`, `answer` and `ask` is about communication, not about the CCA's role. Done in step 37: the passage stays in the CCA's own file, under its responsibilities, in a concise wording the author asked for.
  - Claude first recommended `agents/prompts.py` for that passage. The author answered on 2026-12-21 that it is specific to the CCA, that it is the CCA's responsibilities for communication, and asked whether it is needed at all and whether it is formal and general. `prompts.py` holds the texts given to every agent, so that recommendation is withdrawn. Open: the passage as formal responsibilities in the CCA's own instruction file, and how much of it the program needs.
  - Tried in a copy on 2026-12-21: with the robot example taken out of the rule for a message that needs several agents, the CCA asked the operator "which robot" for "Which robot reaches further?" in 3 of 40 runs; with today's wording, 0 of 40. So the wording is to be measured before it is written.
  - "determine which agent answers it" is to be "handles it": a message can be an instruction to do something, not only a question.
  - Counted in a copy on 2026-12-21, at the author's request, to answer "do I need this?": five messages, 40 runs each, the CCA's decision asked for directly. Today's text: right 40 of 40 on all five, and every message passed on word for word. A short version (role, two responsibilities, and three lines "pass on", "answer", "ask"): "Which agents are running?" 40 of 40; "What is the joint range?" asked every time but named no agent, so there would be no buttons; the pegs question reached the product agent 6 of 40; "Which robot reaches further?" 0 of 40, the CCA answered itself. With one more line (a message that needs several agents goes to one of them): "reaches further" 40 of 40, the pegs question 35 of 40, still no agents named when asking, and the message passed on was reworded. So the content of today's passage is needed: which agents to name when asking, the message word for word, "clear which agent" and not "names the agent", and the line on several agents. Its wording and layout can change; its content cannot be dropped.
  - The CCA's role in step 37's text is "You hold the system-wide view of the multi-agent manufacturing system" (Claude's wording, approved with the text). In the recovery framework the CCA handles safety, and the author may use it for monitoring later: each would be one more line of responsibility, added when its code exists.
  - [ ] Not counted: how the CCA decides a message that is an instruction to do something, such as "move ur5e to its home pose". No agent can carry one out yet.
- [x] Small: `MODEL` and `TICK` from `simulation/simulation.py` into `settings.py`, as `SIMULATION_MODEL` and `SIMULATION_TICK`; `openai` out of `requirements.txt`. Done in step 28.
- [ ] Proposed, not talked through further: the checks' ports into `settings.py`, so that a check can run while the app is open, and the checks that call the LLM told apart from those that do not; the README's code-step table in a file of its own (it is more than half of the README).
- [x] `agents/communication/self_communication.py`: an agent asks itself (Section 4.3.1 of the RCIM paper). Done in step 33. Its first use then, the product agent's `record_requirements()`, was taken out in step 34, because its form was written for assembly. `tests.check_self` checks `ask_self()` with a robot's reach.
- [x] `agents/communication/agent_to_multiple_agents.py`: one agent puts a question to several agents and gathers their answers (Section 4.3.3 of the RCIM paper, used there for resource selection). Done in step 32, earlier than first planned, after the author pointed out that one agent needing several agents' answers is this way of communicating.
  - [ ] Its first use: the product agent asks the robots, when requirements are matched to resources (section 4). Nothing in the program calls `ask_agents()` yet.
  - [ ] Not designed: a tool with which an LLM asks several agents at once. Today an LLM's tool asks one agent at a time.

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
