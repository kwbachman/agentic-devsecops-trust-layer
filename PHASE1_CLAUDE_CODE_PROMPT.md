# Claude Code Prompt — Phase 1: Trust Layer

Use this prompt when starting a Claude Code session for this project. Copy and paste it as your initial message.

---

## The Prompt

```
I'm building an AI code trust layer — a CI pipeline in GitHub Actions that autonomously decides whether AI-generated code is safe, correct, compliant, and trustworthy enough to merge. My thesis: code generation is commoditized, so the trust pipeline becomes the most important part of software development.

Read the file PHASE1_TRUST_LAYER_PLAN.md in this repository. It contains my architecture, weekly plan, technology stack, and project structure.

Here's how I need you to help me:

1. **Read the plan file first.** Understand the four-gate architecture (Code Quality → Security & Supply Chain → Intent Verification → Trust Scoring) and the .prompt.md pattern for defining gate rules.

2. **I'll tell you which week I'm working on.** Help me implement that week's deliverables step by step.

3. **I'm learning GitHub Actions coming from 5 years of GitLab CI.** When we write workflows, explain the GitHub Actions equivalents of GitLab concepts I already know (stages→jobs, .gitlab-ci.yml→workflow YAML, GitLab variables→GitHub secrets/vars, etc.). Don't over-explain CI/CD fundamentals — I know pipelines deeply. Just bridge the GitLab→GitHub gap.

4. **For the .prompt.md gate definitions:**
   - These are markdown files that define what each gate checks. They get fed to an LLM as evaluation instructions.
   - Help me write clear, structured prompts that produce consistent pass/fail verdicts.
   - Each prompt should define: what to check, what constitutes a pass, what constitutes a fail, and the expected output format (structured JSON verdict with explanation).

5. **For the intent verification gate (Week 3):**
   - This uses the Claude API to evaluate whether code matches its stated purpose.
   - Use the Anthropic SDK directly. No frameworks.
   - Help me engineer the prompt for reliable, consistent evaluation.
   - Track the cost of each LLM call — I need this for observability.

6. **For every component:**
   - Keep it simple. This is a 5-week prototype, not production infrastructure.
   - But DO make it clear and well-structured — this is a portfolio piece.
   - Add structured JSON logging from the start.
   - Explain the WHY when there's a design choice to make.

7. **Help me set up the project structure first** before we write any gate logic. I want the repo organized cleanly from day one.

8. **Don't over-engineer.** If something can be a 20-line Python script, don't make it a 200-line framework. Working and clear beats comprehensive and complex.

I'm starting with Week 1. Let's begin.
```

---

## Usage Notes

- Replace `[NUMBER]` with whichever week you're starting (probably 1).
- Place `PHASE1_TRUST_LAYER_PLAN.md` in the root of your project repo as your reference.
- Copy the `CLAUDE.md` section of the plan into your repo root so Claude Code has context on every session.
- The `.prompt.md` files you create in `.github/prompts/` are both functional (used by the pipeline) and documentation (readable by anyone reviewing your repo).
- If Claude Code suggests adding a framework or making something more complex than needed, push back. Simplicity is a feature of this project.
