# FinSupport — email-to-ticket AI agent lab

A small, fictional SaaS support workflow, created as a collaborative AI-assisted portfolio prototype for Anas Amil. The purpose is to practice and demonstrate an LLM integration, validation, REST APIs, Python, SQLite, and human approval. No relationship with Fincon or any real customer is implied.

## What it does
1. Takes a synthetic customer email in English or French.
2. Proposes a title, category, priority, summary, evidence quote and clarification flag.
3. Validates the model's output against a strict field contract and checks the evidence is an exact quote.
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
Tests cover the offline fixtures, exact evidence, invalid extra fields, simulated local-model API contract, failed model output, unavailable server, cloud tag rejection, invalid input, review blocking, duplicate protection, and real HTTP approval workflow. The local model adapter test mocks a response; **it is not a live inference result**. Complete a real model run before describing this as a tested LLM project in an application.

## Architecture
```
Fictional email
    ↓ POST /api/triage
Deterministic demo OR local Ollama LLM
    ↓ strict validation + exact evidence check
Human review (one-use proposal token, expires in 10 min)
    ↓ POST /api/approve
SQLite ticket (unique email fingerprint)
    ↓ GET /api/tickets
Dashboard
```

## Make this project your own
- Run the model yourself and test all five samples. Record observed categories, priorities and whether the model appropriately requests clarification.
- Add a new fictional Dutch or French customer email; improve the prompt or validation based on the observed failure.
- Explain why strict validation and approval are separate from the model. Decide what you would improve: a labeled multilingual evaluation set, stronger policy checks against prompt injection, authentication and user roles, better dedupe using real message IDs, retry/monitoring and privacy-conscious audit logs.
- Publish only the reviewed source and fictional cases, not `tickets.sqlite3`, credentials, or actual work data. Describe the AI-assisted development honestly. This prototype is not a production deployment.

## Application discussion
After actually running and adapting the project, a concise description could be: an email-to-ticket assistant that converts customer messages into structured ticket proposals, checks source evidence, and requires human approval before saving. Python, REST, Ollama and SQLite. Discuss your own changes and the actual observed model results rather than claiming unverified outcomes.

## Limitations
This is a localhost-only demo, not a production system. It has no authentication, multi-user access, incoming mail connection or real ticketing integration. Exact evidence check does not guarantee the model's summary is correct; human review remains necessary. Prompting and schema constraints do not eliminate prompt injection. Real deployment requires a separate security review, access controls, monitoring and privacy safeguards.

Run the tiny labeled evaluation set yourself:
```sh
python evaluate.py --mode demo
python evaluate.py --mode local --model qwen3:4b
```
Treat the scores as a small practice check, not evidence of general accuracy. Add your own cases and compare outputs. On this build, the 10 automated tests passed, including the local API mock and actual HTTP/SQLite workflow, and all five offline sample labels matched. JavaScript syntax was checked. A browser rendering check could not be completed in the build environment, and no local model was installed there.
