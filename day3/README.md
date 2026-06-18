# Day 3 — Agent Skills

_June 17, 2026 · long-term memory & state, long-context/token strategy, building skills for agent frameworks._

## Materials
- [Whitepaper: Agent Skills](https://www.kaggle.com/whitepaper-agent-skills)
- [Summary podcast (YouTube)](https://www.youtube.com/watch?v=uYURYHhpmKc)

## Hands-on tasks
- [X] [Codelab: Getting started with Antigravity Skills](https://codelabs.developers.google.com/getting-started-with-antigravity-skills?hl=en#4) — installed + tested 4 skills (see [tests below](#tests))
- [X] [Codelab: Agents CLI + ADK lifecycle](https://codelabs.developers.google.com/agents-cli-adk-lifecycle#0) — scaffolded [`customer-support-agent/`](customer-support-agent/), an ADK 2.0 graph workflow (classify → route → shipping FAQ / decline)

## Notes

### Tests
Skills live at repo-root [`.agents/skills/`](../.agents/skills/). Outputs from triggering each:

| Skill | Artifact |
| --- | --- |
| git-commit-formatter | [`git_test/`](git_test/) — `auth.py` + `GITLOG.txt` (`feat(auth): …` commit) |
| license-header-adder | [`my_script.py`](my_script.py) — Apache header prepended |
| json-to-pydantic | [`product.json`](product.json) → [`product_model.py`](product_model.py) |
| database-schema-validator | [`bad_schema.sql`](bad_schema.sql) → [`schema_report.md`](schema_report.md) |

### Lab 2 — customer-support-agent
Built via `agents-cli` + ADK 2.0 (`uvx google-agents-cli setup`). Graph: `START → save_user_query → classifier → route_query → {shipping_faq_agent | decline_node}`.

Verified locally (no Gemini quota needed): `agents-cli lint` passes (ruff + codespell + `ty`) and `app.agent` imports cleanly.

Two fixes applied to the generated `app/agent.py` (Antigravity emitted a deprecated API):
- Conditional edges → ADK 2.0 routing-map form `(route_query, {"shipping_related": ..., "unrelated": ...})`.
- Routing/state via the `Context` (`ctx.route = …`, `ctx.state[…] = …`) instead of unsupported `Event(route=…, state=…)` kwargs.

⏳ Live playground + CLI run deferred — Gemini individual quota hit mid-session (resets ~June 23).
