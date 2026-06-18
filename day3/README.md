# Day 3 — Agent Skills

_June 17, 2026 · long-term memory & state, long-context/token strategy, building skills for agent frameworks._

## Materials
- [Whitepaper: Agent Skills](https://www.kaggle.com/whitepaper-agent-skills)
- [Summary podcast (YouTube)](https://www.youtube.com/watch?v=uYURYHhpmKc)

## Hands-on tasks
- [X] [Codelab: Getting started with Antigravity Skills](https://codelabs.developers.google.com/getting-started-with-antigravity-skills?hl=en#4) — installed + tested 4 skills (see [tests below](#tests))
- [ ] [Codelab: Agents CLI + ADK lifecycle](https://codelabs.developers.google.com/agents-cli-adk-lifecycle#0)

## Notes

### Tests
Skills live at repo-root [`.agents/skills/`](../.agents/skills/). Outputs from triggering each:

| Skill | Artifact |
| --- | --- |
| git-commit-formatter | [`git_test/`](git_test/) — `auth.py` + `GITLOG.txt` (`feat(auth): …` commit) |
| license-header-adder | [`my_script.py`](my_script.py) — Apache header prepended |
| json-to-pydantic | [`product.json`](product.json) → [`product_model.py`](product_model.py) |
| database-schema-validator | [`bad_schema.sql`](bad_schema.sql) → [`schema_report.md`](schema_report.md) |
