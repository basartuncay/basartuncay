<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/evidence-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/evidence-light.svg">
  <img src="assets/evidence-dark.svg" width="100%" alt="Live evidence board for Basar Tuncay, agent security and automation. A scheduled GitHub Action rebuilds it every day from each repository's CI: tests passing in the last green run, which repositories are green right now, and Firebreak's published attack results. The data is in evidence.json; links to every source follow below.">
</picture>

<sub>The board above is rebuilt every day by <a href=".github/workflows/evidence.yml">a scheduled Action</a> from each repository's CI logs (<a href="scripts/evidence.py">script</a>, <a href="evidence.json">raw data</a>). A red run shows as red.</sub>

I build **security layers for LLM agents** and **back-office automations that run unattended**. Computer science student at KIT, Karlsruhe. English, German, Turkish.

I am a working student in application development at Omexom (since 2026). Before that I spent a year at 1&1 as a working student in quality assurance and test automation.

Every number on this page links to the place where you can check it.

### Agent security

[**Firebreak**](https://github.com/basartuncay/firebreak) &nbsp;[![CI](https://github.com/basartuncay/firebreak/actions/workflows/ci.yml/badge.svg)](https://github.com/basartuncay/firebreak/actions/workflows/ci.yml) [![Compatibility matrix](https://github.com/basartuncay/firebreak/actions/workflows/compat.yml/badge.svg)](https://github.com/basartuncay/firebreak/actions/workflows/compat.yml)<br>
A gateway for MCP that stops untrusted tool output from turning into agent actions. Deterministic rules, human approval for the rest.<br>
[468 tests](https://github.com/basartuncay/firebreak/tree/main/tests) · [63 of 73 attacks blocked; of 220 benign tasks 62 are held, and the page says which](https://github.com/basartuncay/firebreak/blob/main/docs/results.md) · [tested weekly against eleven real MCP servers, failures listed](https://github.com/basartuncay/firebreak/blob/main/docs/compatibility.md) · [comparison with other guards pre-registered before any run](https://github.com/basartuncay/firebreak/blob/main/docs/benchmark-preregistration.md) · [threat model](https://github.com/basartuncay/firebreak/blob/main/docs/threat-model.md) · [every bypass found so far, in the changelog](https://github.com/basartuncay/firebreak/blob/main/CHANGELOG.md) · [npm](https://www.npmjs.com/package/mcp-firebreak)

[**Cordon**](https://github.com/basartuncay/Cordon) &nbsp;[![CI](https://github.com/basartuncay/Cordon/actions/workflows/ci.yml/badge.svg)](https://github.com/basartuncay/Cordon/actions/workflows/ci.yml)<br>
A CaMeL-style mail and calendar agent: provenance tracking plus a policy engine without an LLM in the decision.<br>
[378 tests](https://github.com/basartuncay/Cordon/tree/main/tests) · [results, negative findings included](https://github.com/basartuncay/Cordon/blob/main/docs/results.md) · [predictions registered before the runs](https://github.com/basartuncay/Cordon/blob/main/docs/preregistration-v0.2.1.md)

[**CodeAtlas**](https://github.com/basartuncay/CodeAtlas) &nbsp;[![CI](https://github.com/basartuncay/CodeAtlas/actions/workflows/ci.yml/badge.svg)](https://github.com/basartuncay/CodeAtlas/actions/workflows/ci.yml)<br>
Dependency graph, coupling and Git churn fused into one hotspot score. A validator rejects LLM findings whose cited module or number does not match the computed model.<br>
[108 tests](https://github.com/basartuncay/CodeAtlas/actions/workflows/ci.yml) · [4 decision records](https://github.com/basartuncay/CodeAtlas/tree/main/docs/adr) · analyses itself in CI

What I claim and what I do not: these tools reduce a measured attack rate on a published corpus. None of them "solves" prompt injection, and each README has a limits section.

### Infrastructure tools

[**certcadence**](https://github.com/basartuncay/certcadence) &nbsp;[![ci](https://github.com/basartuncay/certcadence/actions/workflows/ci.yml/badge.svg)](https://github.com/basartuncay/certcadence/actions/workflows/ci.yml)<br>
Says which of your domains will break when TLS certificate lifetimes shrink (200, 100, 47 days), read from Certificate Transparency logs and a live handshake. Python standard library only.<br>
[72 tests](https://github.com/basartuncay/certcadence/tree/main/tests) · [how the inference works, and its limits](https://github.com/basartuncay/certcadence#how-the-inference-works)

[**kvport**](https://github.com/basartuncay/kvport) &nbsp;[![test](https://github.com/basartuncay/kvport/actions/workflows/test.yml/badge.svg)](https://github.com/basartuncay/kvport/actions/workflows/test.yml)<br>
Moves Deno KV apps to Cloudflare: a `Deno.Kv`-compatible client on a SQLite Durable Object, plus a CLI to scan, export, import and verify.<br>
[153 conformance cases run against real Deno and against workerd](https://github.com/basartuncay/kvport/blob/main/COMPAT.md) · 274 Deno tests and 212 workerd tests

### Automation

**[Watch 16 systems running](https://basartuncay.github.io/automation/)**: each one recorded from the real software and tested end to end in Docker. The source of all 31 projects is open: [47 CI jobs](https://github.com/basartuncay/automation-portfolio/actions/workflows/tests.yml), 236 unit tests plus the Docker end-to-end runs.

| System | What it does |
|---|---|
| [**Ops Agent**](https://github.com/basartuncay/automation-portfolio/tree/main/projects/ops-agent) | Back-office agent on Claude tool use: refunds and restocks with limits enforced in code, manager approvals, evals |
| [**Paymatch**](https://github.com/basartuncay/automation-portfolio/tree/main/projects/paymatch) | Bank statements (CAMT.053) matched to invoices with explained scores; reminders for the rest |
| [**Sync Hub**](https://github.com/basartuncay/automation-portfolio/tree/main/projects/sync-hub) | Two-way store and CRM sync: OAuth, signed webhooks, conflicts sent to a person, dead-letter replay |
| [**Stock Sync**](https://github.com/basartuncay/automation-portfolio/tree/main/projects/stock-sync) | One stock ledger for Shopify, Amazon and the warehouse |

All of them: [automation-portfolio](https://github.com/basartuncay/automation-portfolio).

### Also open

- [**scamcheck**](https://github.com/basartuncay/scamcheck) ([live](https://flatscamcheck.de)): paste a flat ad or a message and see which known rental-scam patterns it contains, each with an official source. Runs fully in the browser and sends nothing anywhere.
- [**untrusted-notes-hook**](https://github.com/basartuncay/untrusted-notes-hook): a Claude Code hook that tells the agent when a note came from the web, so its text is treated as data. Standard library only, [13 tests](https://github.com/basartuncay/untrusted-notes-hook/actions/workflows/ci.yml).
- [**EconoAgent**](https://github.com/basartuncay/EconoAgent): an agent on Claude tool use that fetches market data, fits ARMA-EGARCH and writes a report. [43 tests](https://github.com/basartuncay/EconoAgent/actions/workflows/ci.yml). Research and education only.
- [**PlaylistBridge**](https://github.com/basartuncay/PlaylistBridge): moves a YouTube Music playlist to Spotify with fuzzy matching and resumable runs. [67 tests](https://github.com/basartuncay/PlaylistBridge/actions/workflows/ci.yml).

### A product, code private

[**KeepPrice**](https://github.com/basartuncay/keepprice-showcase): an inventory and pricing panel for Amazon sellers. The code stays private; the [build log](https://github.com/basartuncay/keepprice-showcase/blob/main/BUILD-LOG.md) shows the work: 344 commits on 15 days, 1,740 automated tests, 57 migrations.

### Outside this account

Firebreak is listed in two awesome-mcp-servers lists ([TensorBlock](https://github.com/TensorBlock/awesome-mcp-servers/pull/8039), [Sagargupta16](https://github.com/Sagargupta16/awesome-mcp-servers/pull/733)) and on the [awesome-ai-security-tools watchlist](https://github.com/scadastrangelove/awesome-ai-security-tools/blob/c2cb23483db469e7bd9925a81119591198b0edd7/WATCHLIST.md#L87); the six-reviews note is in [awesome-mcp-security](https://github.com/Puliczek/awesome-mcp-security/pull/515). While building kvport I found that Deno KV's `enqueue()` writes `keysIfUndelivered` keys that `get()` and `delete()` then reject: [denoland/deno#37311](https://github.com/denoland/deno/issues/37311).

### Writing

[I had my own security tool audited before opening it. It took six reviews.](https://basartuncay.github.io/notes/firebreak-six-reviews/) · [I measured before building, and the data stopped my project](https://basartuncay.github.io/notes/measured-before-building/) · [all notes](https://basartuncay.github.io/notes/)

### How I work

I direct AI coding agents (Claude Code) and hold the result to tests, review and written limits. Before a repository here is opened, it goes through a secret scan of its full history, a file-by-file privacy review and a code security audit; what the audit found and fixed is in each release's notes. The reviewers are separate AI agents that did not write the code. No outside person has audited these tools yet; an outside review of Firebreak is the next goal.

### Contact

Open an issue on any repository above, or start from [basartuncay.github.io](https://basartuncay.github.io/#contact).
