# The AI-Ready Brief — template

Before you let an AI agent write code, write this. One line of prompt
gets you one line of thinking. Fifteen lines of brief gets you an
engineer's result.

```
GOAL
One sentence. What exists when this is done?

CONTEXT
What must the agent read first? (README, CLAUDE.md/GEMINI.md, the
issue, specific files)

ACCEPTANCE CRITERIA
Numbered. Each one testable. Include error cases.

OUT OF SCOPE
What the agent must NOT touch.

CONSTRAINTS
Project standards, allowed dependencies, style rules.

VERIFICATION
The exact command that proves it's done (e.g. python -m pytest).
```

## Filled example (a different feature, so you write Issue #7 yourself)

```
GOAL
`log` command can filter by member: `log --member amit` shows only
expenses amit participated in or paid for.

CONTEXT
Read README.md, GEMINI.md, hisaab/cli.py (cmd_log), hisaab/core.py.

ACCEPTANCE CRITERIA
1. `log --member amit` lists expenses where amit is payer OR participant.
2. Unknown member name raises HisaabError with a clear message.
3. `log` without the flag behaves exactly as before.
4. New tests cover: filter match, payer-only match, unknown member.

OUT OF SCOPE
Balances, settlements, storage format.

CONSTRAINTS
Stdlib only. No floats near money. Small diff. Follow GEMINI.md.

VERIFICATION
python -m pytest   → all green, including the new tests.
```

Steal this structure for every project you ever build with an AI agent.
