# Agentic DevSecOps — Phase 1: The Trust Layer

## Thesis

Code generation is commoditized. AI agents can produce code in minutes. The bottleneck is no longer writing code — it's **proving the code is trustworthy**. The teams that win will be the ones with the best, fastest, highest-confidence CI. They'll point swarms of agents at problems and click merge — not because the agents are smarter, but because the rails are better.

This project builds the trust layer that sits between AI-generated code and production: a CI pipeline that autonomously decides whether agent-generated code is safe, correct, compliant, and trustworthy enough to merge.

## Who I Am

Platform engineer with 25 years of experience. Deep background in traditional DevSecOps, CI/CD (GitLab, now learning GitHub Actions), Kubernetes, security, observability. New to AI agents and agentic workflows. Building this project to develop hands-on skills in agentic DevSecOps and to demonstrate that CI is becoming the most important layer in AI-driven software development.

## Architecture

```
AI Coding Agent (Claude Code, Copilot, etc.)
        │
        │  submits PR
        ▼
┌─────────────────────────────────────────────┐
│  GITHUB ACTIONS — THE TRUST GAUNTLET        │
│                                             │
│  ┌─────────────┐                            │
│  │ Gate 1      │ Code Quality               │
│  │ .prompt.md  │ Lint, type check, static   │
│  │             │ analysis                    │
│  └──────┬──────┘                            │
│         ▼                                   │
│  ┌─────────────┐                            │
│  │ Gate 2      │ Security & Supply Chain    │
│  │ .prompt.md  │ SAST, secrets, CVEs, SBOM  │
│  │             │ dependency diff, license    │
│  └──────┬──────┘                            │
│         ▼                                   │
│  ┌─────────────┐                            │
│  │ Gate 3      │ Intent Verification        │
│  │ .prompt.md  │ Does code match the PR     │
│  │             │ description? Tests exist?   │
│  │             │ Complexity reasonable?      │
│  └──────┬──────┘                            │
│         ▼                                   │
│  ┌─────────────┐                            │
│  │ Gate 4      │ Trust & Provenance         │
│  │ .prompt.md  │ Agent identity, metadata,  │
│  │             │ trust score, auto-merge     │
│  │             │ decision                    │
│  └──────┬──────┘                            │
│         ▼                                   │
│  ┌─────────────┐                            │
│  │ Observability│ Structured logs, gate     │
│  │             │ results, cost, trends       │
│  └─────────────┘                            │
└─────────────────────────────────────────────┘
        │
        ▼
   Merge (auto or human-approved based on trust score)
```

## Key Design Decisions

### Gates as Prompt Templates (`.prompt.md`)

Inspired by Microsoft's agentic platform engineering pattern. Each gate is defined as a markdown prompt template in `.github/prompts/`. The gate tells an LLM what to check and what the expected outcome should be. This makes gates configurable by editing markdown, not rewriting pipeline code. New compliance requirement? Add it to the prompt. No pipeline changes needed.

### Agent Definition as Markdown

The "CI Gatekeeper" agent is defined in `.github/agents/ci-gatekeeper.agent.md` with its role, diagnostic workflow, and safety constraints. Version-controlled, readable, auditable.

### Graduated Autonomy via Trust Scoring

PRs carry metadata about which agent generated them. Agents with a track record of passing all gates earn a higher trust score. High-trust PRs can auto-merge. Low-trust PRs require human review. Trust is earned, not assumed.

### Supply Chain from Day One

SBOM generation and dependency scanning are in the security gate, not deferred. AI agents are the most likely vector for introducing vulnerable or malicious dependencies because they lack the intuition a human developer has about package trustworthiness.

## Technology Stack

| Concern | Tool | Why |
|---------|------|-----|
| Pipeline | GitHub Actions | Industry standard, native to the ecosystem, portfolio-friendly |
| Sample app | Python (FastAPI) | Simple, widely understood, good tooling |
| Linting/types | ruff, mypy | Fast, modern, minimal config |
| SAST | Bandit or Semgrep | Python security scanning |
| Secret detection | Gitleaks or Trufflehog | Catch hardcoded credentials |
| Dependency audit | pip-audit, Trivy | CVE scanning on dependencies |
| SBOM | Syft or Trivy | Generate software bill of materials |
| License check | pip-licenses | Validate against an allowlist |
| LLM for eval gates | Claude API (Anthropic SDK) | Intent verification, LLM-as-judge |
| Observability | Structured JSON logs + summary comment on PR | Start simple |

## Weekly Plan

### Week 1: Pipeline Skeleton and Code Quality Gate

**Goal:** A working pipeline that triggers on PR and blocks merge on code quality failures.

**Build:**
- Create a GitHub repo with a small Python FastAPI application (3-5 endpoints)
- Set up GitHub Actions workflow that triggers on pull request
- Build Gate 1 — Code Quality:
  - Linting (ruff)
  - Type checking (mypy)
  - Existing tests pass (pytest)
  - Define the gate rules in `.github/prompts/code-quality-gate.prompt.md`
- Generate a test PR using Claude Code or another AI coding tool
- Pipeline blocks merge if gate fails

**Learn:**
- GitHub Actions workflow syntax (coming from GitLab, focus on the differences: jobs vs stages, `uses` for reusable actions, secrets handling)
- The `.prompt.md` pattern for defining gate behavior as markdown

**Success criteria:** An AI-generated PR gets submitted. The code quality gate runs. If linting or tests fail, the PR is blocked with a clear comment explaining why.

---

### Week 2: Security and Supply Chain Gate

**Goal:** Catch security issues and dangerous dependency changes before they can merge.

**Build:**
- Gate 2 — Security & Supply Chain:
  - Secret detection (Gitleaks) — did the agent hardcode any credentials?
  - SAST scanning (Bandit or Semgrep) — common Python security issues
  - Dependency audit (pip-audit) — are there known CVEs in anything the agent added?
  - SBOM generation (Syft or Trivy) — produce a software bill of materials for every PR
  - License compliance — check new dependencies against a license allowlist
  - **Dependency diff** — flag any new dependencies the agent introduced that weren't in the previous lockfile. This is the most valuable check for AI-generated code.
  - Path protection — did the agent modify files it shouldn't have touched? (simple allowlist/denylist of paths)
- Define gate rules in `.github/prompts/security-gate.prompt.md`

**Learn:**
- How AI agents introduce supply chain risk differently than human developers
- SBOM generation and how it fits into a trust pipeline

**Success criteria:** An AI-generated PR that introduces a vulnerable dependency, a hardcoded secret, or modifies a protected file gets blocked automatically. SBOM is generated and attached as a build artifact.

---

### Week 3: Intent Verification Gate (The Novel Gate)

**Goal:** Verify that AI-generated code actually does what was asked — not just that it passes tests.

**Build:**
- Gate 3 — Intent Verification:
  - Extract the PR description (the stated intent)
  - Extract the code diff (the implementation)
  - Call Claude API to evaluate:
    - Does the code change fulfill the described intent?
    - Are there new tests for new functionality?
    - Is the complexity delta reasonable? (did the agent over-engineer or introduce unnecessary changes?)
    - Are there any obvious logic errors that tests wouldn't catch?
  - Return a structured verdict: pass / fail / needs-review with explanation
- Define gate rules in `.github/prompts/intent-verification-gate.prompt.md`
- The prompt template is the key artifact here — it defines what "intent match" means and how to evaluate it

**Learn:**
- Using LLM-as-judge for code evaluation
- Prompt engineering for structured, reliable evaluation output
- Cost tracking for LLM calls in CI (this is your first observability data point)

**Success criteria:** A PR that passes all tests but doesn't fulfill the stated intent gets flagged. A PR that implements the intent but lacks tests gets blocked. The LLM evaluation produces consistent, explainable verdicts.

---

### Week 4: Trust Scoring and Graduated Autonomy

**Goal:** The pipeline makes different merge decisions based on agent trust levels.

**Build:**
- Gate 4 — Trust & Provenance:
  - Require trust metadata on every PR: which agent generated it, model version, timestamp, prompt hash
  - Validate metadata is present and well-formed
  - Simple trust scoring mechanism:
    - New/unknown agents start at low trust → require human review
    - Agents with a track record of passing all gates accumulate trust → higher score
    - PRs above a configurable trust threshold can auto-merge
    - PRs below threshold get a "needs human review" label
  - Store trust scores (can be as simple as a JSON file in the repo or a GitHub Actions artifact)
- Define the CI Gatekeeper agent in `.github/agents/ci-gatekeeper.agent.md`:
  - Role: evaluate PRs from AI coding agents for trustworthiness
  - Workflow: run all gates, aggregate results, compute trust decision
  - Constraints: never auto-merge PRs that touch security-sensitive paths regardless of trust score
- Wire up the auto-merge / request-review decision

**Learn:**
- Graduated autonomy as a design pattern
- Agent identity and provenance tracking
- The crawl-walk-run model: start with everything requiring review, earn auto-merge

**Success criteria:** Two different "agents" submit PRs. The high-trust one auto-merges after passing all gates. The low-trust one passes all gates but gets flagged for human review. A PR that touches a protected path never auto-merges regardless of trust score.

---

### Week 5: Observability, Documentation, and Portfolio

**Goal:** Make the system's decisions visible and document your thesis.

**Build:**
- Observability:
  - Structured JSON logs across all gates
  - Summary comment posted to every PR showing: which gates passed/failed, time through each gate, cost of any LLM eval calls, trust score and merge decision
  - A markdown report generated per run (stored as GitHub Actions artifact) showing gate results and trends
  - If time permits: a simple dashboard or summary of gate pass rates over time
- Documentation:
  - README that explains the project and your thesis clearly
  - Architecture decision record: why prompt templates for gates, why supply chain scanning from day one, why graduated autonomy
  - What you'd build in phase 2 (runtime governance, MCP integration, Kubernetes operator, Kyverno policies)
  - Lessons learned

**Learn:**
- Observability for LLM-integrated CI pipelines
- Writing architecture documentation that communicates systems thinking

**Success criteria:** Someone who reads your repo understands your thesis, can see how the pipeline makes trust decisions, and can fork and run it themselves. Every PR gets a clear, readable summary of why it was approved or blocked.

---

## Project Structure

```
agentic-devsecops-trust-layer/
├── .github/
│   ├── agents/
│   │   └── ci-gatekeeper.agent.md       # Agent definition
│   ├── prompts/
│   │   ├── code-quality-gate.prompt.md   # Gate 1 rules
│   │   ├── security-gate.prompt.md       # Gate 2 rules
│   │   ├── intent-verification-gate.prompt.md  # Gate 3 rules
│   │   └── trust-scoring-gate.prompt.md  # Gate 4 rules
│   └── workflows/
│       ├── trust-gauntlet.yml            # Main pipeline
│       └── trust-score-update.yml        # Trust score tracking
├── app/                                   # Sample FastAPI application
│   ├── main.py
│   ├── routes/
│   └── tests/
├── gates/                                 # Gate implementation scripts
│   ├── code_quality.py
│   ├── security_supply_chain.py
│   ├── intent_verification.py
│   └── trust_scoring.py
├── config/
│   ├── allowed-licenses.yml              # License allowlist
│   ├── protected-paths.yml               # Files agents cannot modify
│   └── trust-scores.json                 # Agent trust data
├── docs/
│   ├── architecture-decision-record.md
│   ├── phase-2-roadmap.md
│   └── lessons-learned.md
├── CLAUDE.md                              # Claude Code instructions
└── README.md                              # Project overview and thesis
```

## What This Is NOT

- Not a full agentic platform with MCP servers, multi-agent orchestration, or Kubernetes operators. That's phase 2.
- Not production-hardened. It's a working prototype that demonstrates the concept.
- Not framework-dependent. No LangChain, CrewAI, or agent frameworks. Just GitHub Actions, Python scripts, and Claude API calls.
- Not a demo of AI code generation. The AI-generated code is the input. The trust pipeline is the output.

## Phase 2 Roadmap (After This Works)

Once the trust layer is working and demonstrated:
- MCP server exposing pipeline state to agents
- Runtime governance (admission-controller-style policy engine for agent actions)
- Kyverno policies for Kubernetes-level agent governance
- Multi-agent coordination through the pipeline
- Agent-to-agent communication (A2A)
- Kubernetes operator for AgentPolicy CRDs
- Threat modeling for agentic attack surfaces
- Claude Code hook integration with the same policy rules

## Resume Line

"Designed and built a CI trust layer for AI-generated code using GitHub Actions with LLM-powered validation gates, supply chain security (SBOM/CVE scanning), intent verification, and graduated autonomy — enabling autonomous merge decisions based on agent provenance and earned trust scores."
