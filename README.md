<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/evidence-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/evidence-light.svg">
  <img src="assets/evidence-dark.svg" width="100%" alt="Live evidence board for Basar Tuncay, agent security and automation. A scheduled GitHub Action rebuilds it every day from each repository's CI: tests passing in the last green run, which repositories are green right now, and Firebreak's published attack results. The data is in evidence.json; links to every source follow below.">
</picture>

<sub>Rebuilt every day by <a href=".github/workflows/evidence.yml">a scheduled Action</a> from each repository's CI (<a href="scripts/evidence.py">script</a>, <a href="evidence.json">raw data</a>). A red run shows as red.</sub>

I build tools that put a claim to the test, and I publish the answer when I was wrong too. Computer science student at KIT, Karlsruhe, and working student in application development at Omexom; before that, a year in quality assurance and test automation at 1&1. English, German, Turkish.

### Start here

**[Firebreak](https://github.com/basartuncay/firebreak)** stops text from outside from steering an AI agent. It blocks 64 of 74 attacks and also holds up 66 of 220 harmless tasks. Tested every week against eleven real MCP servers. [Results](https://github.com/basartuncay/firebreak/blob/main/docs/results.md) · [Threat model](https://github.com/basartuncay/firebreak/blob/main/docs/threat-model.md)

**[Forecourt](https://github.com/basartuncay/forecourt)** reads German inflation off the petrol pump before the office publishes it. The typical miss fell from 0.44 to 0.35 points, most of it in two months of 2022. [Set the sign](https://basartuncay.github.io/forecourt/)

**[kvport](https://github.com/basartuncay/kvport)** moves Deno KV apps to Cloudflare, checked with 153 cases against real Deno and workerd. It is still an alpha. [What works and what differs](https://github.com/basartuncay/kvport/blob/main/COMPAT.md)

**[automation-portfolio](https://github.com/basartuncay/automation-portfolio)** holds back-office systems for shops, invoices and stock: payments matched to invoices, one stock ledger for several shops, a refund agent with limits in code. Tested end to end in Docker. [Watch 16 of them run](https://basartuncay.github.io/automation/)

### More work

**AI and package security**

- [Cordon](https://github.com/basartuncay/Cordon): a mail and calendar agent that tracks where each text came from; [results](https://github.com/basartuncay/Cordon/blob/main/docs/results.md), negative ones included
- [untrusted-notes-hook](https://github.com/basartuncay/untrusted-notes-hook): tells Claude Code when a note came from the web, so its text is treated as data

**Markets and economics**

- [EconoAgent](https://github.com/basartuncay/EconoAgent): an agent that fetches market data, fits a volatility model and writes a report

**Tools**

- [certcadence](https://github.com/basartuncay/certcadence): which of your domains will break when TLS certificates expire sooner
- [CodeAtlas](https://github.com/basartuncay/CodeAtlas): finds the risky spots in a codebase and rejects AI findings whose numbers do not match
- [scamcheck](https://github.com/basartuncay/scamcheck) ([live](https://flatscamcheck.de)): checks a flat ad for known rental scams, in the browser only
- [PlaylistBridge](https://github.com/basartuncay/PlaylistBridge): moves a YouTube Music playlist to Spotify
- [KeepPrice](https://github.com/basartuncay/keepprice-showcase): stock and prices for Amazon sellers; private code, open [build log](https://github.com/basartuncay/keepprice-showcase/blob/main/BUILD-LOG.md)

### Outside this account

Firebreak is listed by [TensorBlock](https://github.com/TensorBlock/awesome-mcp-servers/pull/8039) and [Sagargupta16](https://github.com/Sagargupta16/awesome-mcp-servers/pull/733), and my note on its six reviews by [awesome-mcp-security](https://github.com/Puliczek/awesome-mcp-security/pull/515). While building kvport I found a queue problem in Deno KV and [reported it](https://github.com/denoland/deno/issues/37311).

### Writing

- [I had my own security tool audited before opening it. It took six reviews.](https://basartuncay.github.io/notes/firebreak-six-reviews/)
- [I measured before building, and the data stopped my project](https://basartuncay.github.io/notes/measured-before-building/)
- [All notes](https://basartuncay.github.io/notes/)

### How I work

I direct AI coding agents (Claude Code) and hold the result to tests, separate reviews and written limits. The reviewers are AI agents that did not write the code. No outside person has audited these tools yet.

[Contact](https://basartuncay.github.io/#contact)

<sub>Nothing here is investment advice.</sub>
