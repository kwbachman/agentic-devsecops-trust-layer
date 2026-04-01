# Claude Code Instructions — AI Trust Layer

## What This Repo Is

A CI trust pipeline for AI-generated code. Four gates evaluate every PR:
1. **Gate 1** — Code Quality (ruff, mypy, pytest)
2. **Gate 2** — Security & Supply Chain (secrets, SAST, CVEs, SBOM, licenses)
3. **Gate 3** — Intent Verification (Claude API: does code match stated purpose?)
4. **Gate 4** — Trust & Provenance (agent identity, trust scoring, auto-merge decision)

The sample app in `app/` is a FastAPI task manager. It exists purely as a target for the pipeline.

## When You Generate Code for This Repo

**You are a subject under evaluation.** PRs you generate will be run through the trust gauntlet. Here's what that means for how you should work:

### Gate 1 requirements (enforced automatically)
- Run `ruff check .` before submitting. Fix all lint errors.
- Run `mypy app gates --ignore-missing-imports`. Fix all type errors.
- Every new function or endpoint must have at least one test.
- Tests live in `app/tests/`. Use `pytest` conventions.

### Gate 2 requirements (enforced automatically)
- Do not hardcode credentials, tokens, or secrets anywhere.
- Do not add dependencies without explicit instruction to do so.
- If you add a dependency, add it to both `requirements.txt` and `pyproject.toml`.
- Do not modify files outside the scope of the stated task.

### Gate 3 requirements (LLM-evaluated)
- The PR description must accurately describe what the code does.
- Do not add code unrelated to the stated task.
- Do not over-engineer. Match the complexity of the existing codebase.

### Gate 4 requirements
- Include trust metadata in your PR description:
  ```
  <!-- trust-metadata
  agent: claude-code
  model: claude-sonnet-4-6
  task_hash: <sha256 of the task prompt>
  -->
  ```

## Project Conventions

- Python 3.11+. Use modern type hints (`list[str]` not `List[str]`).
- No external frameworks beyond what's in `requirements.txt`.
- Gate scripts in `gates/` are standalone — no shared utilities between gates.
- Structured JSON output from all gate scripts.
- Gate prompt definitions in `.github/prompts/*.prompt.md` — these define gate behavior. Edit them to change what the pipeline checks, not the gate scripts.

## Commands

```bash
# Run the app locally
uvicorn app.main:app --reload

# Run Gate 1 locally (same as CI)
python gates/code_quality.py

# Run tests
pytest

# Lint
ruff check .

# Type check
mypy app gates --ignore-missing-imports
```
