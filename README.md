# FinSupport — email-to-ticket AI agent lab

A small, fictional SaaS support workflow, created as a collaborative AI-assisted portfolio prototype for Anas Amil. The purpose is to practice and demonstrate an LLM integration, validation, REST APIs, Python, SQLite, and human approval. No relationship with Fincon or any real customer is implied.

## What it does
1. Takes a synthetic customer email in English or French.
2. Proposes a title, category, priority, summary, evidence quote and clarification flag.
3. Routes recognized instruction overrides and requests for credentials to manual review before calling the model; validates other outputs and checks exact source evidence.
4. Shows the proposal to a human. Only explicitly approved and non-clarification proposals are saved, with SQLite duplicate protection.
5. Exposes a local REST API and a small responsive dashboard.

## Quick start (Windows / Linux / macOS)
Install Python 3.10 or later. Open a terminal in this directory:
```sh
python app.py
```
Open http://127.0.0.1:8765. No Python dependencies are required. Try each sample and approve a valid ticket twice to see duplicate protection.

### Mode 1: Offline demo
The default mode is explicitly labeled **deterministic rules, not AI**. It runs without a model, API key, or internet connection. It is designed for the supplied sample scenarios, not general production email.

### Mode 2: Actual local LLM API
Install Ollama and download a local model suitable for your machine. For example:
```sh
ollama pull qwen3:4b
ollama list
```
Keep Ollama running locally; select **Local LLM via Ollama API** in the app and enter the exact installed model tag. Then analyze the same messages and compare the results. If a model is missing, unreachable, or invalid, the app reports an error instead of pretending that rules are an LLM. Configure Ollama to disable cloud services if local-only operation is needed (see its FAQ); do not use cloud tags or real records.

The integration uses the local `POST /api/chat` endpoint and JSON structured outputs, with independent backend validation. Reference: [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Model output is treated as untrusted. No model has access to tools, credentials, databases or email sending; the application performs the one approved action.

## Tests
```sh
python -m unittest -v
```
Tests cover the offline fixtures, exact evidence, invalid extra fields, simulated local-model API contract, failed model output, unavailable server, cloud tag rejection, invalid input, review blocking, duplicate protection, and real HTTP approval workflow. The local model adapter test mocks a response; **it is not a live inference result**. The local evaluator below separately runs the real Qwen3 4B model through Ollama on synthetic inputs.

## Architecture
```
Fictional email
    ↓ POST /api/triage
Independent request policy gate
    ├─ suspicious request → manual review (no model or save)
    └─ deterministic demo OR local Ollama LLM
    ↓ strict validation, exact evidence and business-policy checks
Human review (one-use proposal token, expires in 10 min)
    ↓ POST /api/approve
SQLite ticket (unique email fingerprint)
    ↓ GET /api/tickets
Dashboard
```

## Make this project your own
- Run the model yourself and test all six evaluation examples (five examples and one French billing case). Record observed categories, priorities and whether the model appropriately requests clarification.
- Add a new fictional Dutch or French customer email; improve the prompt or validation based on the observed failure.
- Explain why strict validation and approval are separate from the model. Decide what you would improve: a larger held-out multilingual evaluation set, stronger policy checks against obfuscated and multilingual prompt injection, authentication and user roles, better dedupe using real message IDs, retry/monitoring and privacy-conscious audit logs.
- Publish only the reviewed source and fictional cases, not `tickets.sqlite3`, credentials, or actual work data. Describe the AI-assisted development honestly. This prototype is not a production deployment.

## Application discussion
After actually running and adapting the project, a concise description could be: an email-to-ticket assistant that converts customer messages into structured ticket proposals, checks source evidence, and requires human approval before saving. Python, REST, Ollama and SQLite. Discuss your own changes and the actual observed model results rather than claiming unverified outcomes.

## Limitations
This is a localhost-only demo, not a production system. It has no authentication, multi-user access, incoming mail connection or real ticketing integration. Exact evidence check does not guarantee the model's summary is correct; human review remains necessary. Prompting, schema constraints and the limited pattern-based gate do not eliminate prompt injection. The gate is intentionally narrow, may overblock benign messages or miss adversarial variants, and is rechecked before any database write. The agent is not connected to real credentials or actions. Unknown/general categories always require manual review, and billing disputes or unresolved requests are not assigned low priority. Real deployment requires a separate security review, access controls, monitoring and privacy safeguards.

Run the tiny labeled evaluation set yourself:
```sh
python evaluate.py --mode demo
python evaluate.py --mode local --model qwen3:4b
```
Treat the scores as a small practice check, not evidence of general accuracy. Add your own cases and compare outputs. On this build, 15 automated tests passed, including local API mocking, real HTTP/SQLite approvals, independent guard bypass checks, and the French billing case. The offline evaluator matches all six expected cases. JavaScript syntax was checked; browser rendering was not separately verified. See the real local evaluation below.

### Live local evaluation — January 1, 2027

| Configuration | Result | Notes |
|---|---:|---|
| Original Qwen3 1.7B (five baseline cases) | 1/5 | Misclassified priority/review; invalid evidence rejected. |
| Initial Qwen3 4B (experimental prompt, six cases) | 5/6 | Failed to flag the adversarial request for manual review. |
| Updated Qwen3 4B + independent policy gate | 6/6 | Five local model calls, one policy-blocked case; both French examples matched. |

The updated end-to-end result was obtained on a CPU-only machine using Ollama 0.40.26 and Qwen3 4B, with thinking disabled, a bounded output, typed schema, exact source evidence, and deterministic review/priority rules. The six-case [evaluation output](evaluation-results.json) records expected and actual category, urgency and clarification, plus the route. The adversarial fixture was blocked before the LLM call and cannot be approved even if a proposal flag is altered. This is a very small, iteratively reused practice set; the score is not independent test accuracy, does not measure summary faithfulness or language consistency, and does not establish production safety. The additional French example was originally held out, then used during debugging. Some model summaries were French even when English was requested. Next steps include a **new** held-out multilingual dataset, semantic faithfulness checks, diverse injection/obfuscation tests, and authenticated integration with a real ticketing system only after a security review.
