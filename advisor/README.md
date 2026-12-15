# AI Strategy Advisor · V3

[Recorded seven-step execution](https://simronmeher-git.github.io/closed-loop-marketing/advisor/) · [Back to Closed-Loop Marketing](../README.md) · [Commercial case study](CASE_STUDY.md) · [V3 regression suite](backend/integration.test.mjs)

**GitHub Pages is read-only.** It displays the recorded V3 Work-operated execution, not live autonomous inference. The local backend is source code for a loopback prototype; it requires Node.js and a compatible LLM runtime/operator to run agent actions. This is a self-directed synthetic portfolio, not client or employer work.

## Architecture
```mermaid
flowchart LR
  H[Human: review exact objective and constraints] --> O[Objective contract]
  O -->|Confirmed| A[Work operator or compatible local LLM]
  O -->|Ambiguous, prohibited, contradictory| N[Hold for clarification]
  A -->|Tools: audit, KPI, limits, evaluate| M[Deterministic calculator and original synthetic seed]
  M -->|Feasibility and scenario evidence| A
  A -->|Evaluation reference + qualitative risk codes| G[Recompute, verify, separate financial evidence]
  G --> S[Simulated human review, no live writes]
  G --> R[Recorded trace]
  R --> V[Static GitHub Pages viewer]
```

- **Objective alignment:** an exact supported structured objective or unchanged validated preset and explicit contract confirmation are prerequisites. Ambiguous free text (including a prohibition on budget transfers) is held. Clarification creates a new objective rather than authorizing a blocked session. Single same-month transfer only; configured cap, route, minimum allocation, revenue target and positive Base modeled contribution must be respected.
- **Grounding:** the backend recalculates the referenced deterministic evaluation. Final amounts and scenario deltas come from that result. The model chooses qualitative risk codes with fixed explanations, separate from verified evidence. Unknown fields, invented financial outcomes and guaranteed returns are rejected. Raw rationale is diagnostic, not evidence.
- **Data lineage:** only the original synthetic seed is used. It is not synchronized to the portfolio's mutable browser state, local storage, new allocations or ledger. Simulations and human approval are synthetic; there is no live financial write.

## Use the local prototype
Node.js 20+; start at the repository root:
```sh
node advisor/backend/server.mjs
```
Open http://127.0.0.1:8765/advisor/. In Work mode a compatible LLM operator must be able to call the local HTTP tools; standalone mode uses a separately installed compatible Ollama model on loopback. Set OLLAMA_MODEL to the installed tag. No API keys or hosted model are configured. A recorded run does not imply that a local model was validated here.

## Reproduce the validation
From the repository root:
```sh
npm test
cd advisor/backend
node --test engine/upstream/tests/model.test.mjs engine/advisor.test.mjs integration.test.mjs
python http_test.py
```
The original model, seed, model tests and package manifest are exact upstream snapshots under backend/engine/upstream. The original root modules are unchanged. The V3 suite contains 51 checks covering original financial behavior, historical fixtures, grounding, objective gating and V3 replay. HTTP tests exercise the loopback interface and adversarial payloads. Public copies of the recorded JSON omit the session ID and confirmation token; the tool evaluations and results are unchanged. They are not stored in the live session directory. Historical V1/V2 fixtures and viewers are clearly labeled pre-remediation and are not active recommendations. [V3 recorded trace](backend/evidence/v3-work-trace.json) · [Regression output](backend/evidence/v3-validation-test-output.txt).

### Limits
Modeled attributed uplift is not causal, realized or guaranteed. Fixed CPA/order-value assumptions do not model saturation and cross-channel effects. There is no deployed autonomous inference, real financial approval, identity boundary, production monitoring or immutable audit ledger. The local prototype is single-user and loopback-only. Application compatibility and independently validated financial calculations do not establish autonomous-model reliability; the optional local Ollama QA and browser test scripts require their respective runtimes. V1/V2 evidence is historical; the V3 control path is the remediated implementation.
