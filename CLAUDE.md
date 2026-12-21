# How Claude works in this repository

For every new chat session. Written on 2026-12-21 at the author's request, so that each session adds code the same way. Claude Code reads this file when a session starts.

## The rule: show the files and the code before writing

Before any code goes into the repository, Claude shows the step in the conversation. Every time, and for a small step too.

1. **Show which files and folders the step creates or changes.** Draw them as a small file map, mark each one `NEW` or `CHANGED`, and say in a few words what it holds.
2. **Show the code.** A new file is shown in full, under its path. For a changed file, show the lines that change, under its path. Code that only moves from one file to another can be shown by its names, marked "moved, unchanged".
3. **Say what the author might not expect**: a choice Claude made, a name that is Claude's and not the author's, anything that changes what the program does.
4. **Ask whether to write it**, and name the files in the question.
5. **Write into the repository only after the author says yes.**

A question from the author ("what is next", "how about ...") is not a yes. Answer it, show the step, and ask.

### What a shown step looks like

This is how code step 27 was shown.

```
spec2primitives/agents/
├── communication/                       NEW
│   ├── human_to_agent.py                45 lines: the chat inbox and the conversation memory
│   └── agent_to_agent.py                95 lines: one agent asks another, and answers one
└── shared_information/llm_agent.py      CHANGED  246 → 137 lines: the LLM call and registration
tests/check_ask.py                       CHANGED  one name: where ANSWER_WAIT is shortened
```

Then each file under its path:

`spec2primitives/agents/communication/human_to_agent.py`, new:

```python
class HumanToAgent:
    """The part of an agent that talks with the operator."""

    def remember(self, text, answer): ...      # moved, unchanged
    def forget(self): ...                      # moved, unchanged

    class ChatInbox(CyclicBehaviour): ...      # moved, unchanged
```

Then what the author might not expect, and the question: "Want me to write `agents/communication/human_to_agent.py` and `agent_to_agent.py`, change `llm_agent.py` and `tests/check_ask.py`, and update README.md and TODO.md?"

## Around the rule

- **One small step at a time.** A step is one thing the author can read and understand in one go.
- **Trying a step first is fine**, in a copy outside the repository. Say that it was tried there, and what was not tried.
- **After writing, run the checks from the repository** and say what passed, what failed and what was not run. The checks that call the LLM cost money on the author's key: say so.
- **Record the step**: a row in the code-step table of [README.md](README.md), its files in the README's file map, and [TODO.md](TODO.md) kept in step. Mark what the author decided and what Claude proposed or chose.

## Other rules, written in README.md

They are in the README's "Decisions" tables and are not repeated here:

- No file grows as the old project's files did; one file, one job (Decisions 2026-12-21, "File size" and "How the files stay small").
- A setting goes into `spec2primitives/settings.py` ("Settings in their own file").
- An agent's own instructions are a text file that its setup in `spec2primitives/initialization/` names ("Instructions in the setup").
- A way of communicating gets its own file in `spec2primitives/agents/communication/` ("Communication in its own folder").
