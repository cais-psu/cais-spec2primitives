# cais-spec2primitives

This folder contains work for:

- **conference paper: Spec2Primitives: From Product Specifications to Resource Primitives in Manufacturing Systems** — [scope](CONFERENCE_PAPER_SCOPE.md). Venue: IEEE CASE 2027, submission deadline 1 March 2027.
- **journal paper: Ontology-Guided Agentic AI for Dynamic Primitive Composition in Multi-Agent Manufacturing Systems** — [scope](JOURNAL_PAPER_SCOPE.md). Venue: Advanced Engineering Informatics (AEI), target submission May 2027.

These documents are research scopes. Decisions made on 2026-11-25, 2026-12-04 and 2026-12-06 are recorded below and in each scope. Anything marked proposed or open is still work to investigate. Nothing here describes completed implementation or established results.

The decisions, proposals and open items of the chat sessions of 2026-12-14 to 2026-12-18 were merged into the two scopes on 2026-12-20, under "Decisions (2026-12-14 and 2026-12-15)" in each. They are not repeated in this file. Where this file and a scope differ, the scope is the newer one.

## Decisions (2026-11-25)

| Topic | Decision |
| --- | --- |
| Titles | As listed above. The journal title was previously "An Ontology-Guided Agentic Framework for Dynamic Primitive Composition in Multi-Agent Manufacturing Systems". Neither title contains "human". |
| Venues and dates | Conference paper: IEEE CASE 2027, 1 March 2027. Journal paper: Advanced Engineering Informatics (AEI), May 2027. |
| Basis | Multi-agent is the basis of both papers. |
| Ontology | Changed on 2026-12-04, replacing the decision of 2026-11-26. The conference paper does not use an OWL ontology. It matches requirements to resources with plain data, written in the exact terms of [spec2primitives_ppr_tbox.owl](references/ontology/spec2primitives_ppr_tbox.owl) and of the Capability–Skill–Service model (Köcher et al. 2023). The journal paper uses the ontology: the same terms move into it, its rules accept or reject, and its benefit is measured against the conference method, which is the baseline without ontology rules. |
| Size of the conference paper | Minimal. |
| Manufacturing examples | Conference paper: NIST Task Board #1. Journal paper: NIST Task Board #1 and NIST Task Board #2. |
| Product name | The product is called by its official name, NIST Task Board #1, not `assembly_board-v1`. The plant model copied from `cais-spade-llm` still uses `assembly_board-v1`. |
| Human | A human is part of the work, kept minimal. There are no human-subject experiments that need IRB review; only the author acts as the human. Humans can interact with the system in many different ways, and the ontology guardrails those interactions. |
| Worker coordinator | In the journal paper the human is a worker, represented by a worker coordinator. |
| Execution evidence | Changed on 2026-12-04 from Gazebo to MuJoCo. Conference paper: a simple MuJoCo simulation of one or two parts on NIST Task Board #1 (tentative). Journal paper: MuJoCo simulation of many parts on NIST Task Board #1 and NIST Task Board #2, with a physical run on NIST Task Board #1 as a bonus if possible. |
| Code | This folder becomes a new repository, kept as clean as possible, in which the author understands every line. Code is added in small steps that the author reviews (2026-12-04). |

The 1 March 2027 date is the one listed on the IEEE RAS events calendar on 2026-11-25. Confirm the date, the time zone and the page limit on the official CASE 2027 call for papers.

## Decisions (2026-12-04)

| Topic | Decision |
| --- | --- |
| Resource primitives | A resource primitive is a single operation of one resource, such as moving the arm or opening the gripper. Pedersen et al. (2016) call this layer device primitives. Each resource supplies its own list; the method does not create resource primitives. The result is an ordered list of resource primitives per part, with the source of every value. Definition and examples: [RESOURCE_PRIMITIVES.md](RESOURCE_PRIMITIVES.md). |
| UR5e | Four resource primitives: `move_joints`, `move_cartesian`, `open_gripper` and `close_gripper`, described in [spec2primitives/resources/robot/ur5e/primitives.json](spec2primitives/resources/robot/ur5e/primitives.json). The gripper is an OnRobot RG2. More may be added later. |
| Positions | No camera. Where the board and the parts are in the cell comes from MuJoCo's known poses. |
| Simulator | MuJoCo on Ubuntu 22.04. Gazebo Classic is not used. The benchmark behind this choice was moved out of this repository on 2026-12-06, to `/home/jongh/projects/cais-spec2primitives-sim_benchmark/`; its results are in `results/summary.md` there. |
| Matching | In both papers a requirement is matched to a resource through capabilities, in the relations of the Capability–Skill–Service model: `requires`, `provides` and `isRealizedBy`. A requirement that no resource can meet is reported with the reason. The conference paper does this with plain data; the journal paper does it with ontology rules. |
| Starting literature | Pedersen et al. (2016) and Hujo-Lauer et al. (2025). The papers are in `references/literatures/`, listed in its [INDEX.md](references/literatures/INDEX.md). |

## Decisions (2026-12-06)

| Topic | Decision |
| --- | --- |
| No nominal functions | In both papers no resource has nominal functions available. Each resource supplies only its resource primitives. The plant model's `functions` are kept apart as a reference result. |
| xArm 6 | One of the two arms is the xArm 6, because a real-robot implementation may be asked for. Its description file is written from the xArm manuals in `references/resources/robots/`. |
| How code is added | Claude shows each step's code in the conversation first, with the file it goes into. Claude writes it into the repository only after the author has understood and approved it. |
| User interface | The operator talks to the agents through a chat page in the browser, built with NiceGUI as the old `cais-spade-llm` UI was, typing on the keyboard for now. This replaces the terminal planned earlier the same day. The page calls the `User` agent directly, in the same event loop as the agents, so no bridge file is needed; a test on 2026-12-06 in a separate environment (NiceGUI 3.19.0, SPADE 4.1.4) ran the page, the XMPP server and the agents in one loop and exchanged messages. Plans for voice, automatic choice of agent and a MuJoCo button are under "Plans for later" below. |

## Research claims (recorded 2026-11-25)

**Overall.** A manufacturing system can take a product it has not seen before from its specifications to checked compositions of resource primitives, without a hand-written `processPlan` or hand-written functions. LLM agents only propose, an ontology's rules decide, and a worker handles what the rules cannot settle. Nothing is invented or skipped silently.

Each scope states its paper's claim, the evidence for it, and the result that would show it to be wrong.

Neither paper claims that the assembly always succeeds physically, that workers find the system usable, that the system is formally verified, or that it covers manufacturing in general.

## Proposed, not yet confirmed

- **Where the human part goes.** In the conference paper a person submits the order and receives the result and the unresolved requirements; nobody takes part during a run. The worker coordinator and the ontology rules belong to the journal paper.
- **Where the conference paper stops.** Settled on 2026-12-04: its result is an ordered list of resource primitives per part. Checking a composition with ontology rules, and revising it when conditions change, belong to the journal paper.
- **Old code as reference only.** New code is written here. The `icra-2027` code in `cais-spade-llm` is looked up, not copied.
- **Execution.** This repository writes its result to a file. How that file is run in MuJoCo is still to be designed. The old `cais-spade-llm` system ran in Gazebo Classic, which is no longer used.
- **Case study.** One order for NIST Task Board #1 with a gear, a peg and a nut. In the conference paper the gear and the peg are met, and the nut is reported as unmet because no resource provides threading. In the journal paper a worker provides it, through the worker coordinator.
- **Coordinates.** A geometry function in the framework computes each pose from inputs that have a source. The LLM does not do the arithmetic. See [RESOURCE_PRIMITIVES.md](RESOURCE_PRIMITIVES.md).
- **Resources in the conference paper.** The UR5e only, unless a list of resource primitives is written for the xArm 6. A list was drafted on 2026-12-06 in [spec2primitives/resources/robot/xarm6/primitives.json](spec2primitives/resources/robot/xarm6/primitives.json), with the UR5e's four primitive names. The author confirmed on 2026-12-06 that the lab's xArm 6 has the UFACTORY xArm Gripper. Still open there: the open width (84, 85 or 86 mm by source), the closed width, the TCP offset and the named poses.
- **Challenges and contributions.** Each scope lists the proposed ones for its paper.

## Relationship between the papers

The proposed focus of **Spec2Primitives: From Product Specifications to Resource Primitives in Manufacturing Systems** is how product specifications lead to resource primitives, including the resource information needed to support that derivation.

The proposed focus of **Ontology-Guided Agentic AI for Dynamic Primitive Composition in Multi-Agent Manufacturing Systems** is how an ontology guides agents in composing primitives and revising a composition when relevant conditions change.

Decided on 2026-12-04: the journal paper reuses the conference paper's resource primitives and its matching terms, and uses the conference method as its baseline without ontology rules. Stated by the author on 2026-12-06: the ontology is what separates the two papers. The `User` agent and its chat page are in both (a browser page, changed from a terminal on 2026-12-06). The journal paper needs its own questions and evidence concerning ontology guidance, agent interaction, and dynamic primitive composition.

| | Conference paper | Journal paper |
| --- | --- | --- |
| Question | Which resource primitives does this product need? | Is a composition valid, and still valid after a change? |
| How requirements are matched | Plain data | Ontology rules |
| When | Before a run | During a run as well |
| A requirement no robot can meet | Reported as unmet, with the reason | Assigned to a worker when the worker provides it |

Both papers are multi-agent (decided 2026-11-25). The journal paper's own contribution therefore rests on ontology guidance and on revising a composition when conditions change. The journal paper is planned for submission while the conference paper is still under review, so the two contributions must stay distinct and the conference submission must be disclosed to the journal.

## Terminology

- Do not canonicalize, normalize, generalize, or rename any terms.
- Do not replace specific names with generic labels.
- Do not introduce new abstractions, categories, or standardized forms.
- Keep all identifiers, variable names, and domain-specific wording exactly as provided.
- If a term is ambiguous or inconsistent, leave it unchanged instead of correcting it.
- Treat all tokens (actions, resources, states, predicates) as fixed symbols in a formal system.

The scope documents do not establish an ontology, agent names, action names, resource names, states, predicates, or a specification format. Add those only from explicitly supplied definitions or later project decisions, preserving their exact wording.

These terms are to be used exactly: worker, worker coordinator, virtual supervisor, intelligent product, product controller, and customer/manufacturer. Their source is recorded in `private/`, which is not in git. The worker coordinator is decided for the journal paper (2026-11-25). Which of the other terms name agents in this project is still open.

## File map

Agreed on 2026-12-06. It follows the layout of `cais-spade-llm`, with the same folder, file and class names, but each file starts small. What the running framework reads is inside `spec2primitives/`, as in the old package; what only serves the papers is in `references/` (decided 2026-12-06). Every file in the map was created on 2026-12-06 as a placeholder with no code. Each Python file holds one comment line saying what goes into it and in which code step; each new JSON file holds `{}`. The code is added in its code step, shown in the conversation first and written only after the author approves it.

Changed on 2026-12-06 at the author's request: each resource now has its own folder under `resources/`, holding its primitives and, in a later step, its controllers, as `cais_spade_llm/resources/robot/` held the robot primitives and the Gazebo and hardware controllers. The product's files moved to `products/`. `initialization/` keeps only which agents start. `resource_primitives/` and `specification/` were removed after the moves.

```
cais-spec2primitives/
├── README.md, CONFERENCE_PAPER_SCOPE.md,
│   JOURNAL_PAPER_SCOPE.md, RESOURCE_PRIMITIVES.md   the research scopes
├── JOURNAL_ONTOLOGY_BASIS.md              the repository the journal paper's ontology builds on (written 2026-12-20)
├── TODO.md                                the implementation steps still to do (written 2026-12-20)
├── requirements.txt                       code step 1: the Python packages; code step 5b added nicegui;
│                                          6 added openai and python-dotenv
├── spec2primitives/                       CODE
│   ├── __init__.py                        code step 1
│   ├── __main__.py                        code step 1: the entry file (python -m spec2primitives);
│   │                                      from code step 5a it only calls ui_main.py, as in the old package
│   ├── ui_main.py                         code step 5a: starts the XMPP server and the agents;
│   │                                      5b: NiceGUI starts, then the XMPP server and the agents in its loop;
│   │                                      10: the central controller agent (CCA) starts first
│   ├── agent_creator.py                   code step 4: agent initialization; 10: create_cca()
│   ├── agents/
│   │   ├── shared_information/
│   │   │   ├── llm_agent.py               code step 1: LlmAgent, the SPADE agent the others build on;
│   │   │   │                              5c: answers "chat" with "chat_reply"; 6: ask_llm(), the one place the LLM is called;
│   │   │   │                              7: sends the agent's documents with each message;
│   │   │   │                              10: registers with the CCA when it starts;
│   │   │   │                              11: remembers the conversation (self.conversation, remember(), forget());
│   │   │   │                              12: ask_llm() can ask for an answer in a form; a passed-on message
│   │   │   │                              is answered to the one who asked (reply_to);
│   │   │   │                              13a: ask_agent() asks another agent; a "question" inbox answers one;
│   │   │   │                              13b: the LLM's tool to ask another agent, and the directory from the CCA
│   │   │   └── user.py                    code step 5a: User, the human operator's agent; 5c: say() and chat_log;
│   │   │                                  11: forget() empties chat_log;
│   │   │                                  16: self.waiting and waiting_for(), the agents a reply is awaited from
│   │   ├── central_controller/            the folder name of the old package
│   │   │   └── central_controller_agent.py
│   │   │                                  code step 10: CentralControllerAgent (CCA), which speaks for the system
│   │   │                                  as a whole and holds the directory of the agents that are running;
│   │   │                                  12: decides who answers the operator: passes the message on, answers, or asks;
│   │   │                                  13b: sends the directory to every agent;
│   │   │                                  16: its "Passed on to ..." reply carries the addresses it passed the message on to
│   │   ├── intelligent_product/
│   │   │   └── product_agent.py           code step 3: ProductAgent, holds the product's manuals;
│   │   │                                  7: names its folder as its documents folder
│   │   └── resource_agent/
│   │       ├── resource_agent.py          code step 2: ResourceAgent, holds one resource's primitives;
│   │       │                              6: information(), the whole primitives.json for its LLM
│   │       └── robot_agent.py             code step 2: RobotAgent, a ResourceAgent that is a robot arm
│   ├── ui/                                THE WEBSITE: no bridge; it imports the agents, and nothing imports it
│   │   ├── app.py                         code step 5b: the page, as in the old ui/app.py; 5d: adds the chat panel;
│   │   │                                  8: only registers the pages (create_pages); 14: registers "/resources";
│   │   │                                  15: registers "/products", and the addresses that send a product's manual or CAD file
│   │   ├── layout.py                      code step 8: the frame every page shares: header, sidebar, colours;
│   │   │                                  9: the state colours; 14: the colour of a missing fact, and the sidebar's "resources" link;
│   │   │                                  15: the colour of a part in the 3D view, and the sidebar's "products" link
│   │   ├── pages/                         one file per page; a page only arranges components
│   │   │   ├── dashboard.py               code step 8: "/", the agents and the chat; 9: the agents as cards
│   │   │   ├── resources.py               code step 14: "/resources", one card for each resource
│   │   │   └── products.py                code step 15: "/products", one card for each product
│   │   └── components/                    one file per reusable piece; knows nothing about pages
│   │       ├── agent_chat.py              code step 5d: the chat panel; pick an agent, type, read the replies, as the old agent_chat.py;
│   │       │                              11: the "New conversation" button; 12: "auto", the CCA, is the first choice;
│   │       │                              16: answers drawn with their formatting, and a waiting sign
│   │       ├── agent_card.py              code step 9: one agent's icon, name, address and state
│   │       ├── status_badge.py            code step 9: a coloured badge for a state
│   │       ├── resource_card.py           code step 14: one resource's state, its facts with their sources, and its primitives
│   │       ├── product_card.py            code step 15: one product's state, its manuals as links, and its CAD files
│   │       ├── cad_preview.py             code step 15: a window with a 3D view of one CAD file
│   │       ├── voice.py                   later: speech in and out through ElevenLabs (plan)
│   │       └── simulation_controls.py     later: the MuJoCo start button, the old file name (plan)
│   ├── tools/                             COMMON TOOLS: used by every agent, part of none; as tools/ in the old package
│   │   ├── documents.py                   code step 7: finds the PDF files in a folder and writes one as text for the LLM
│   │   └── cad.py                         code step 15: reads a part's size from its STL file
│   ├── initialization/                    AGENT SETUP ONLY: which agents start
│   │   ├── products/
│   │   │   └── nist_task_board_1.json     code step 3
│   │   └── resources/
│   │       ├── robot_ur5e.json            code step 2: name, jid, password, path to its primitives
│   │       └── robot_xarm6.json           code step 2b
│   ├── resources/                         DATA AND CONTROLLERS: one folder per resource, as in the old resources/robot/
│   │   └── robot/
│   │       ├── ur5e/
│   │       │   ├── primitives.json        what the UR5e can do; read by its agent
│   │       │   ├── mujoco_controller.py   later step: runs the primitives in MuJoCo (name provisional)
│   │       │   └── hardware_controller.py later step: runs them on the real UR5e through the RTDE server (name provisional)
│   │       ├── xarm6/
│   │       │   ├── primitives.json        code step 2b: written from the xArm manuals
│   │       │   ├── mujoco_controller.py   later step (name provisional)
│   │       │   └── hardware_controller.py later step: the real xArm 6 through UFACTORY's xArm Python SDK (name provisional)
│   │       └── kmr/                       later: the KMR, with its own primitives.json and controllers (plan)
│   └── products/                          DATA: one folder per product; read by the product agent; no controller
│       └── nist_task_board_1/
│           ├── NIST_assembly_instructions.pdf
│           └── cad/                       the NIST CAD files, the source of part dimensions: 34 STL files, copied on
│                                          2026-12-20 and not in git; their source is in references/README.md
├── references/                            FOR THE PAPERS ONLY: never read by the code; see references/README.md
│   ├── products/                          the order with the hand-written processPlan: the reference result
│   ├── resources/                         robot, printer and material manuals; the source of each primitives.json
│   ├── plant_models/                      the old plant model; its functions are a reference result
│   ├── ontology/                          the PPR ontology; moves into spec2primitives/ when the journal code uses it
│   └── literatures/                       papers, listed in INDEX.md
├── private/                               CONFIDENTIAL: listed in .gitignore, never in any repository
└── tests/                                 added when a step has logic worth checking, such as the plain checks
    ├── check_chat.py                      code step 5c: every agent answers a chat message (python -m tests.check_chat);
    │                                      6: waits for the LLM's answers
    ├── check_manual.py                    code step 7: the product agent answers from its manual (python -m tests.check_manual)
    ├── check_cca.py                       code step 10: every agent registers with the CCA (python -m tests.check_cca)
    ├── check_memory.py                    code step 11: a follow-up question needs the memory (python -m tests.check_memory)
    ├── check_auto.py                      code step 12: the CCA decides who answers (python -m tests.check_auto)
    ├── check_ask.py                       code step 13a: one agent asks another (python -m tests.check_ask)
    └── check_asking.py                    code step 13b: an LLM asks another agent when it needs to (python -m tests.check_asking)
```

| Code step | Files | What can be run afterwards |
| --- | --- | --- |
| 1 (done 2026-12-06) | `requirements.txt`, `.venv/`, `__init__.py`, `__main__.py`, `llm_agent.py` | One agent starts and reports "ready". |
| 2 (done 2026-12-06) | `resource_agent.py`, `robot_agent.py`, `robot_ur5e.json`; `__main__.py` starts the UR5e's agent | The UR5e's agent starts and lists its four primitives. |
| 2b (done 2026-12-06) | `resources/robot/xarm6/primitives.json`, `robot_xarm6.json`; `__main__.py` starts both robots' agents until code step 4. The agent classes do not change. The UR5e's `joint_range` became a list of six, and its `move_cartesian` refers to `facts.controlled_point`, so both files have the same form. | Both robots' agents start and list their primitives. |
| 3 (done 2026-12-06) | `product_agent.py`, `nist_task_board_1.json` (it points to the product's folder); `__main__.py` also starts the product agent until code step 4 | The product agent starts and lists its manuals and CAD files. |
| 4 (done 2026-12-06) | `agent_creator.py`, with `get_init_files`, `create_resource_agents` and `create_product_agents` as in the old package; `__main__.py` no longer names any agent. An unknown `"type"` stops the program; the old code printed a warning and skipped the agent. | All agents are created from `initialization/` and start together. Removing `robot_xarm6.json` removes the xArm 6's agent with no code change. |
| 5a (done 2026-12-06) | `user.py`, `ui_main.py`, `create_user()` in `agent_creator.py`; `__main__.py` becomes one call to `ui_main.main()`, as in the old package | The User agent starts with the others. No messages yet. |
| 5b (done 2026-12-07) | `ui_main.py` starts NiceGUI, and in its loop the XMPP server and the agents; `ui/app.py`; `nicegui` in `requirements.txt`; the `ui/terminal.py` placeholder is removed. The XMPP server takes over Ctrl+C when it starts, so `ui_main.py` gives it back to NiceGUI. The page listens on 127.0.0.1 only, since NiceGUI's default is every network address. | F5 opens the page in the browser, which lists the running agents. Ctrl+C or Shift+F5 stops the agents and the XMPP server. No messages yet. |
| 5c (done 2026-12-07) | A `"chat"` inbox in `llm_agent.py` that answers with a `"chat_reply"`, from `describe()` until the LLM is added; `describe()` in `resource_agent.py` and `product_agent.py`; `chat_log`, `say()` and a chat behaviour in `user.py`; `tests/check_chat.py`. A reply has its own type, as in the old code (`plan_safety_check` → `plan_safety_result`), so two agents chatting cannot answer each other's answers forever. `say()` sends through the User's behaviour, since in SPADE 4 only a behaviour can send. Split from the planned code step 5c on 2026-12-07, to keep the steps small. | `.venv/bin/python -m tests.check_chat` sends "Who are you?" to every agent; each replies with its primitives or its files, and the exchange shows in the terminal. Exit code 0 when all reply. |
| 5d (done 2026-12-07) | `ui/components/agent_chat.py`; `ui/app.py` adds the chat panel. The panel sends through `User.say()` and shows `User.chat_log`, so the page never messages an agent itself. The dropdown fills as the agents start, and the messages are redrawn only when the log grows. | After F5, the operator picks an agent on the page, types, and reads its reply. The reply is still `describe()`, whatever is typed, until the LLM is connected. |
| 6 (done 2026-12-20) | `ask_llm()` in `llm_agent.py`, the one place the LLM is called: the `"chat"` inbox answers with the LLM's answer instead of `describe()`. The LLM is given three fixed rules (`RULES`), the agent's `instructions` and its `information()`. `information()` in `resource_agent.py` is the whole `primitives.json`; the product agent's is still its file names. The model is one setting, `LLM_MODEL`, now `gpt-6.1-terra`. The key is read from `.env` with `python-dotenv`; without a key the program stops at start. A failed call is answered with "LLM error: …", so the page does not stay silent. `openai` and `python-dotenv` in `requirements.txt`. `tests/check_chat.py` waits up to 60 seconds for the answers and fails on an LLM error. Each message is answered on its own; an agent does not remember earlier messages. | After F5, the operator asks an agent a question and its LLM answers from the agent's information, or says that it is missing. `.venv/bin/python -m tests.check_chat` now makes three paid LLM calls; on 2026-12-20 all three agents answered through `gpt-6.1-terra`. |
| 7 (done 2026-12-20) | `tools/documents.py`, common to every agent: `pdf_files()` finds the PDF files in a folder and `as_base64()` writes one as text. `llm_agent.py` takes a `documents_folder`, keeps the files in `self.documents`, and `ask_llm()` sends them with each message, before the operator's text; the form OpenAI takes a file in stays in `llm_agent.py`. `product_agent.py` only names its product folder as its documents folder. `RULES` now names the documents. The whole PDF is sent, so the LLM gets the text and an image of each page. `tests/check_manual.py`. Moved out of the product agent at the author's request on 2026-12-20: document reading is a common tool, as `tools/document_evidence/` was in the old package. The CAD files are not read yet. Nothing checks the LLM's answer against the document yet. | After F5, the operator asks `nist_task_board_1` about the board and its LLM answers from `NIST_assembly_instructions.pdf`, or says that the answer is missing. `.venv/bin/python -m tests.check_manual` asks to what length the prismatic pegs are cut and passes when the reply contains "50"; one paid LLM call. Each message to the product agent sends the whole manual, about 15,700 input tokens. |
| 8 (done 2026-12-20) | The website gets the look of the old `cais-spade-llm` site without its `ui/bridge.py`. `ui/layout.py`: `frame()` draws the header (the title "Penn State CAIS Lab Multi-Agent Manufacturing System" and a Running / Starting / Stopped dot) and the sidebar; `system_state()` reads the state from the agents; the colours are named there and nowhere else. `ui/pages/dashboard.py`: the agent list and the chat, moved from `ui/app.py` and put in two cards. `ui/app.py` only registers the pages; `create_page` became `create_pages`, also in `ui_main.py`. Rules agreed on 2026-12-20: no bridge, pages read the agents directly and act through the `User` agent; `ui/` imports the agents and nothing imports `ui/`; the website keeps no data of its own; one file, one job; colours in one place. The old header's logo and mode badge are left out for now. | After F5 the page has the dark header with the title and the state dot, the sidebar with the "dashboard" link, and the Agents and Chat cards. Nothing new works yet. Checked on 2026-12-20 with stand-in agents on a spare port, not yet with the real agents. |
| 9 (done 2026-12-20) | `ui/components/status_badge.py` and `ui/components/agent_card.py`; `ui/pages/dashboard.py` draws a row of agent cards in place of the plain list, and draws them again only when an agent starts or stops. A card has the agent's icon, name, address and a "running" or "stopped" badge; the icon is chosen by the name of the agent's class, so the card does not import the agent classes. `ui/layout.py` names the state colours once (`STATE_COLOURS`), for the header's dot and the badges, and `system_state()` returns only the state. | After F5 the dashboard shows one card per agent, with a green or red badge. Checked on 2026-12-20 with stand-in agents on a spare port, not yet with the real agents. |
| 10 (done 2026-12-20) | `agents/central_controller/central_controller_agent.py`: `CentralControllerAgent`, an `LlmAgent` named `cca` that speaks for the system as a whole. It holds `self.directory`, one line for each agent that is running, and its `information()` is that directory. It holds no product's and no resource's information, so a question about one of them has to go to that agent. `llm_agent.py`: `CCA_JID`, and a `Register` behaviour that every `LlmAgent` runs once when it starts; it sends a message of type `"register"` with the agent's name, the name of its class and its `describe()`. `create_cca()` in `agent_creator.py`; `ui_main.py` starts the CCA first, so that it is there when the others register. An icon for `CentralControllerAgent` in `ui/components/agent_card.py`. The `User` agent is not an `LlmAgent` and does not register. Decided by the author on 2026-12-20: a new agent is where the chat will enter, which replaces the plan of 2026-12-06 under "Automatic choice of agent"; the passing on of messages is a later step (`TODO.md`, step 12). Also decided by the author on 2026-12-20: the agent is called the central controller agent (CCA), the name used in the author's earlier work and in the old package (`agents/central_controller/central_controller_agent.py`); it was written the same day as `SystemAgent`, named `system`, and renamed. In the old package the CCA checks safety. Here it does not check or decide anything yet: it only holds the directory and answers for the system. Still open: an agent that stops is not removed from the directory, and both robots give the same `describe()` line. | `python -m tests.check_cca` (one small paid LLM call): every agent with an LLM is in the directory, and asked "Which agents are running?" the CCA names each of them. Run on 2026-12-20 on spare XMPP ports, because the app was running on the usual ones: `cca`, `ur5e`, `xarm6` and `nist_task_board_1` registered and were named. After F5 the dashboard shows a `cca` card and the chat's agent picker lists `cca`; not yet seen with the real agents. |
| 11 (done 2026-12-20) | Conversation memory. `llm_agent.py`: `self.conversation`, a list of the last messages and answers as text, oldest first; `ask_llm()` sends it to the LLM before the newest message and calls `remember()` after each answer; `MEMORY_LENGTH` (10) is how many exchanges are kept; `forget()` empties the list. The documents are not kept in the list: a PDF is sent once, with the newest message. `RULES` is unchanged. `user.py`: `forget()` empties `chat_log`, so every agent has a `forget()`. `ui/components/agent_chat.py`: a "New conversation" button that calls `forget()` on every agent. `tests/check_memory.py`. The memory is one list per agent, held only while the program runs: nothing is saved to a file or kept by the LLM provider, and a restart empties it. This is the memory of the journal paper's version without the ontology. Still open: a reply that is still being written when "New conversation" is pressed appears afterwards and is remembered; one list per agent, not one per partner. | `python -m tests.check_memory` (two small paid LLM calls): `ur5e` is asked "What is the joint speed?" and then "And of the tool?", and the second reply must give the tool speed, 1 m/s. Run on 2026-12-20 on spare XMPP ports: passed. Tried the same day without the memory: the second question alone was answered "Which property of the tool do you mean?". Also tried: told "From now on the joint speed is 500°/s", `ur5e` still answered 180°/s from its sources. The button was clicked by a headless browser on a test page with agents that were not started: the chat log and the memory were emptied. After F5 a follow-up question is understood and the button empties the chat; not yet seen with the real agents. |
| 12 (done 2026-12-20) | "auto": the CCA decides who answers the operator. `central_controller_agent.py`: the CCA has its own `ChatInbox`, which takes the place of `LlmAgent`'s. For each `"chat"` message, `decide()` asks the LLM to fill in a form, `DECISION`: an `action` (`pass_on`, `answer` or `ask`), a list of `agents`, and a `text`. With `pass_on` the CCA sends the message to each named agent as a `"chat"` message with the metadata `reply_to`, and tells the operator "Passed on to ...". With `answer` or `ask` it replies with the `text`: its own answer, or a clarification question. A plain check comes before passing on: every named agent must be in the directory and must not be the CCA itself; otherwise the operator is told that it could not be passed on. `self.addresses` keeps each registered agent's address. `llm_agent.py`: `ask_llm()` takes an optional `form`, a JSON schema that the LLM's answer must fit; `ChatInbox` sends its reply to `reply_to` when the message has one, so an agent answers the operator directly and the CCA does not see the answer. `ui/components/agent_chat.py`: the CCA's entry in the agent picker is shown as "auto" and is the choice the page starts with; with "auto" the panel shows the whole conversation, each reply with its sender's name. `tests/check_auto.py`. Decided by the author on 2026-12-20: when a message has no subject and several agents fit, the CCA asks a clarification question, and the operator can answer `both`. Chosen by Claude and shown to the author before writing: agents answer the operator directly; the "Passed on to ..." note; no separate `cca` entry in the picker; no buttons for the choices. The CCA's memory holds the operator's messages and its own decisions, not the agents' answers. Every "auto" message costs one more small LLM call, for the decision. Still open: a question that needs two agents' facts together gets two separate answers (step 13 in `TODO.md`); an agent that has stopped stays in the directory, so a message passed on to it gets no answer; who answers is decided by the LLM and checked only against the directory. | `python -m tests.check_auto` (seven paid LLM calls; the last sends the manual): four messages to the CCA. "Which agents are running?": the CCA answers itself. "What is the joint range?": the CCA asks which robot. "both": `ur5e` and `xarm6` each answer. "To what length are the prismatic pegs cut?": `nist_task_board_1` answers. Run on 2026-12-20 on spare XMPP ports: all four passed. `check_cca`, `check_memory` and `check_chat` were run again in a copy and passed. The page was looked at on a test page with agents that were not started and a conversation filled in beforehand: the picker starts on "auto" and the whole conversation shows. After F5, type without picking an agent; not yet seen with the real agents. |
| 13a (done 2026-12-20) | One agent can ask another. `llm_agent.py`: `ask_agent(jid, text)` sends a `"question"` message marked with a new thread, through a `Question` behaviour, and waits for the `"answer"` with the same thread; it returns the answer, or `None` after `ANSWER_WAIT` (60) seconds without one. Every `LlmAgent` has a `QuestionInbox` that answers each `"question"` with its LLM. A question is answered on its own: `ask_llm()` takes `memory=False`, so the conversation with the operator is not sent and the exchange is not remembered by either agent. `tests/check_ask.py`. This step is the messaging only: nothing calls `ask_agent()` yet except the check, the asking agent has to be given the other agent's address, and there is no limit on passing a question on. Those come with step 13b (`TODO.md`). | `python -m tests.check_ask` (one small paid LLM call): `ur5e` asks `xarm6` "What is your reach?" and gets "700 mm"; neither agent remembers the exchange; asking an agent that is not there returns `None`. Run on 2026-12-20 on spare XMPP ports: passed. `check_memory` and `check_cca` were run again in a copy and passed. |
| 13b (done 2026-12-20) | An agent's LLM decides when to ask another agent. `llm_agent.py`: `ASK_TOOL`, the one tool an LLM is given, `ask_agent`, with an agent's name and a question; `ask_llm()` takes `may_ask` and, with it, adds `ASK_RULE` and the lines of the other agents to the instructions and offers the tool. `ask_llm()` now loops: while the LLM asks for the tool, `ask_by_name()` sends each question with `ask_agent()` (step 13a) and the answers go back to the LLM, until it answers; after `MAX_ASKS` (3) rounds the tool is withdrawn and it has to answer. A plain check in `ask_by_name()`: an LLM can ask only an agent that is in the directory and is not itself. `ChatInbox` calls `ask_llm(..., may_ask=True)`; `QuestionInbox` does not, so an agent that is answering another agent cannot ask further and a question is passed on at most once. Every `LlmAgent` now has `self.directory` and `self.addresses`, filled by a `DirectoryInbox` that accepts a `"directory"` message only from the CCA. `central_controller_agent.py`: after each registration the CCA sends the directory and the addresses to every agent; its `INSTRUCTIONS` gain a paragraph: a message that needs several agents' facts together goes to one agent only, which asks the others. `tests/check_asking.py`. Chosen by Claude and shown to the author before writing: the limit by construction and not by a count; `MAX_ASKS`; the CCA pushing the directory. Still open: an LLM sometimes asks an agent that has nothing to add; the product agent's manual is sent again in every round of the loop; an answer between agents is an LLM's sentence, and the method needs the same messages to carry a fixed form that code can check. | `python -m tests.check_asking` (about four small paid LLM calls): every agent has the directory; asking "nobody" is refused by the plain check; "Which robot reaches further?" goes through the CCA to one robot, which asks the other and replies with both reaches, 850 mm and 700 mm. Run on 2026-12-20 on spare XMPP ports: all three passed. Tried the same day in a copy: "Can the ur5e grip the medium gear?" went to `ur5e`, which asked `nist_task_board_1` and answered that it cannot be determined, because the manual gives the gear's part number and not its dimensions. Before the new paragraph in the CCA's instructions, the CCA asked "Do you mean ur5e, xarm6, or both?" for the reach question and sent the gear question to two agents. `check_auto`, `check_cca`, `check_memory`, `check_ask` and `check_chat` were run again in a copy and passed. |
| 14 (done 2026-12-20) | The resources page. `ui/components/resource_card.py`: `resource_card(agent)` draws one resource's card from the description the agent holds, its `primitives.json`: the name, a line that counts the facts, the missing facts and the primitives, and the "running" or "stopped" badge; a table of the facts with the columns Fact, Value and Source, where a fact whose value is `missing` gets an orange badge and a list is written on one line; and each primitive as an item that opens to its parameters, `needs`, `changes` and `limits`. `ui/pages/resources.py`: the page at `/resources`, one card for each `ResourceAgent`, drawn again only when a resource starts or stops, as the dashboard does. `ui/layout.py`: `MISSING`, the badge's colour, and the "resources" link in `PAGES`. `ui/app.py` registers the page. The page only reads; it changes nothing and sends no message. Decided by the author on 2026-12-20: the web pages come before the method, and this page first; a code step numbered 14 that recorded requirements was written earlier that day and taken out again. Chosen by Claude and shown to the author before writing: the card leaves out each fact's `note`, the file's `sources` list and `status` line, and `changes_from_the_old_code`. Still open: a page for the products; the card expects the keys that both robots' files have today, so a file without `facts` or `primitives` would stop the page. | No check file, as for steps 8 and 9. Looked at on 2026-12-20 on a test page on a spare port, with the real agent objects not started and shown as running: `/` and `/resources` both opened, the sidebar had the "resources" link, and each robot's card showed 14 facts, 3 missing and 4 primitives, as its file has. After F5, click "resources" in the sidebar; not yet seen with the real agents. |
| 15 (done 2026-12-20) | The products page, with a 3D view of each CAD file. `ui/components/product_card.py`: `product_card(agent)` draws one product's card from the files in its product folder: the name, a line that counts the manuals and the CAD files, and the "running" or "stopped" badge; each manual's name as a link that opens the PDF in a new tab, with the file's size; and the CAD files' names with their sizes, in three columns. Clicking a CAD file's name opens the window of `ui/components/cad_preview.py`: a NiceGUI 3D scene that loads the STL file, scaled so that the part's longest side is 1 and moved so that its centre is in the middle, with a line that gives the part's size. `tools/cad.py`: `stl_bounds(path)` reads a binary STL file and returns the lowest and the highest corner of the part; the view needs them because 28 of the 34 parts lie where they are on the board, not at zero, and their longest sides are between 8 and 384 units. `ui/pages/products.py`: the page at `/products`, one card for each `ProductAgent`, drawn again only when a product starts or stops. `ui/app.py` registers the page and two addresses, `/products/{product}/manuals/{manual}` and `/products/{product}/cad/{cad_file}`, because a browser can open only a file that the site sends; each sends a file only when a product agent lists it as one of its manuals or of its CAD files, so no other file can be asked for. `ui/layout.py`: `PART`, the part's colour, and the "products" link in `PAGES`. No new library: the STL file is read with Python's `struct`. Asked for by the author on 2026-12-20: the 3D view on clicking a file. Chosen by Claude and shown to the author before writing: the two addresses that read from the agents and not a folder served whole; the size line; a window and not a new page. A further product needs a folder in `spec2primitives/products/` and a file in `initialization/products/`, and no change to the code. Still open: an STL file carries no unit, so the size line gives none (the numbers look like millimetres); a text-form STL file raises an error on clicking; reading the size of the largest file (13.4 MB) takes about 0.4 s, during which the agents wait; with several products the page gets long; `products.py` repeats the pattern of `resources.py`. | No check file, as for steps 8, 9 and 14. Looked at on 2026-12-20 on a test page on a spare port, with the real agent objects not started and shown as running: `/`, `/resources` and `/products` opened; the manual's address sent the PDF, and the browser is told to show it, not to download it; addresses for a file that is not a manual or not in `cad/`, for a robot, and for a path that climbs out of the folder were refused (404). A headless browser clicked `Gear_Medium.STL` and then `KET8_Square_8mm.STL`: the window opened each time, gave the sizes 42.0 x 42.0 x 20.0 and 8.0 x 7.0 x 50.0, and drew the part. Tried the same day in a copy: a second, stand-in product got its own card; the largest file drew. Not checked: turning the part with a real mouse. After F5, click "products" in the sidebar, then the manual and a CAD file; not yet seen with the real agents. |
| 16 (done 2026-12-20) | Chat polish: formatted answers and a waiting sign. `ui/components/agent_chat.py`: an agent's answer is drawn as Markdown (`ui.markdown`, with NiceGUI's cleaning of HTML left on, its default; the cleaning itself was not tried), so `**850 mm**` shows as bold and a list as a list; the operator's own message is drawn as plain text, exactly as typed. Below the conversation, a row with moving dots and "Waiting for ur5e (12 s)" shows while a reply is awaited, with one entry for each awaited agent and its seconds counting up; with one agent picked, only that agent's wait is shown. The page keeps no data of its own, so the User agent holds the waits. `user.py`: `self.waiting`, the address of each agent a reply is awaited from and when the wait began; `say()` begins a wait, a reply from that agent ends it, `waiting_for()` returns the waits with their seconds, and `forget()` empties them. `central_controller_agent.py`: the CCA's "Passed on to ..." reply carries the metadata `passed_on`, the addresses it passed the message on to as JSON; the User begins a wait for each of them, because with "auto" the CCA's note arrives first and the answer comes later. Chosen by Claude and shown to the author before writing: the waits held by the User; the `passed_on` metadata; the seconds; no time limit. Still open: when an agent never answers (it has stopped, or it failed without sending a reply) the sign keeps counting until "New conversation" is pressed; a second message to an agent that is still answering shares one wait, which ends at the first reply; a reply that arrives after "New conversation" still appears and is still remembered by the agent (noted at step 11); the buttons for the choices of a clarification question are not part of this step. | No check file. Tried on 2026-12-20 with the real agents on spare XMPP ports (about seven small paid LLM calls), following whom the User waits for after each message: through "auto" about one robot, `cca`, then `ur5e`, then nobody; to `xarm6` directly, `xarm6`, then nobody; through "auto" to both robots, `cca`, then `ur5e` and `xarm6`, then `xarm6`, then nobody; answered by the CCA itself, `cca`, then nobody; after `forget()`, nobody. Looked at the same day on a test page with agents that were not started and a conversation written in beforehand: bold text and a list were drawn as such, a typed `<b>` and `**` stayed as typed, the sign showed both awaited agents, lost one entry when that agent's reply was added, and went away when the conversation was emptied. After F5, ask a question through "auto" and watch the sign; not yet seen with the real agents. |

Not in the map yet: the journal paper's ontology code and worker coordinator, the MuJoCo scene with both arms, the board and the tray, and the LLM prompts. The controllers have places in the map, but their names and contents are decided in their own step. `nist_task_board_1` is a proposed name, for the setup file, the product's folder and the product agent; the old code used `assembly_board-v1`.

## Plans for later (recorded 2026-12-06)

Stated by the author on 2026-12-06 as plans, to be built step by step later, each shown in the conversation before it is written. For now the operator chats by keyboard on the browser page.

- **LLM.** For now OpenAI's GPT-6.1 Terra (`gpt-6.1-terra`), chosen by the author on 2026-12-20 when the LLM step was built. This replaces "GPT 6.2 Terra", recorded on 2026-12-06, which is not in OpenAI's model list; there the 6.2 model is GPT-6.2 Sol. Later Claude Opus 5.5 (`claude-opus-5-5`). The LLM is called in one place, in `llm_agent.py`, so changing the model changes one setting and no agent. API keys are kept in environment variables, never in git. For the papers: the exact model ID is recorded with every result; each run is repeated, because the same input can give different answers; and a subset is repeated with the second model, to show whether results depend on the LLM. Only manuals and the agents' own data are sent to the LLM, never anything from `private/`.
- **Voice.** Speech in and out through ElevenLabs (speech-to-text and text-to-speech), in `ui/components/voice.py`. Typing stays available. Spoken words become the same text that typing gives, so the agents do not change. Audio and reply text are sent to ElevenLabs.
- **Automatic choice of agent.** An "auto" choice in the chat's agent picker, later the default. The message goes to the product agent, whose LLM reads every agent's `describe()`, asks the agents that can answer, and replies to the operator. No new agent is added, and the `User` agent stays without an LLM. Changed on 2026-12-20: the author decided that a new agent, the central controller agent (`cca`), receives the message, not the product agent; code step 10 adds that agent and its directory, code step 12 adds "auto" and the clarification question, and `TODO.md` lists the steps that follow. For the journal paper, the ontology could look up or check which agent should answer, which is one more place for the comparison with and without the ontology.
- **MuJoCo start button.** On the page, in `ui/components/simulation_controls.py`, the old file name.
- **Real resources.** The UR5e (through the RTDE server), the xArm 6 (through UFACTORY's xArm Python SDK) and the KMR (interface still to be decided), each through its `hardware_controller.py`. A resource has the same primitives in MuJoCo and on the real robot; its setup file in `initialization/` chooses `"simulation"` or `"physical"`, as `execution_mode` did in the old code. So the composition does not change between the two; only the controller underneath does. The robots' SDK calls wait until a motion ends, so the controllers run them beside the event loop, and the page and the agents keep running. The page is not a safety device: each robot's physical emergency stop remains it. Real runs are confirmed by the operator before anything moves, run at low speed, and move one robot at a time.

## Starting work

1. Define what resource primitives means for NIST Task Board #1, using the intended project wording and two or three examples. Done on 2026-12-04: [RESOURCE_PRIMITIVES.md](RESOURCE_PRIMITIVES.md).
2. Supply a description of each resource primitive: what it needs and what it does. The plant model lists names only. Drafted for the UR5e on 2026-12-04: [spec2primitives/resources/robot/ur5e/primitives.json](spec2primitives/resources/robot/ur5e/primitives.json).
3. Work a gear, a peg and a nut from NIST Task Board #1 by hand. Record every fact needed and the passage it came from, or that it is missing.
4. Resolve the remaining open decisions in the conference scope, then write the first code.
5. Identify the changes that require dynamic primitive composition for the journal paper.

Proposed checkpoints for the conference paper:

| By | Done |
| --- | --- |
| 12 December 2026 | Open decisions resolved; one example worked by hand |
| 10 January 2027 | Code reproduces that example end to end |
| 31 January 2027 | All examples and one comparison have been run |
| 7 February 2027 | The MuJoCo simulation runs, or it is dropped |
| 1 March 2027 | Submission |

Keep paper drafts, implementation, and experimental evidence distinguishable as the folder develops. The venues, deadlines, manufacturing examples and simulation environment are selected above. No implementation or evaluation results exist yet.
