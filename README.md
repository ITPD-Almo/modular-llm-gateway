# Modular LLM Gateway

Corporate IT teams need to manage employee access to LLM providers while applying company-specific security, filtering, routing, and logging policies. The Modular LLM Gateway is a Python gateway with a small core and replaceable plugins: every request and response passes through the plugin chain you configure, so you can add authentication, sensitive-data masking, token tracking or provider routing without touching the core.

Status: [v0.9.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.9.0) is the latest published release; the final MVP release `REL-10` is being cut this week. No user story has a recorded Customer acceptance yet.

## Get started as a user

On Linux or macOS, install the gateway with one command and run the offline demo — no Git, Python or Docker needed in advance:

```bash
curl -fsSL https://raw.githubusercontent.com/ITPD-Almo/modular-llm-gateway/main/install.sh | bash
llmgw demo
```

Then connect your own provider account with `llmgw setup` and start serving with `llmgw serve`. The [terminal walkthrough](docs/terminal.md) covers the full flow, and the [setup guide](docs/setup.md) covers running from source, configuration and the plugin contract.

## Get started as an operator

Separate staging and production deployments run on the university VM behind a private HTTPS/code gate; the [deployment runbook](docs/deployment.md) covers the environments, the manual deploy, campus verification and rollback. Access details are supplied privately through the course submission.

## What the gateway does

- Runs your plugin chain in the order you set, with per-plugin hooks on requests and replies — see the [plugin contract](docs/plugins.md).
- Supervises each request with deadlines and recovery when a plugin hangs.
- Answers the "what happened to my request" question from correlated diagnostics and the [operating guide](docs/operations.md).
- Ships a deterministic fake provider so you can test and demo without spending tokens.

The full capability list is in [docs/features.md](docs/features.md); the [documentation index](docs/index.md) leads to the architecture, quality requirements and glossary.

## Documentation site

The rendered documentation is at [itpd-almo.github.io/modular-llm-gateway](https://itpd-almo.github.io/modular-llm-gateway/). The [project plan](docs/project-plan.md) holds the sprints and releases, and the [product backlog](https://github.com/ITPD-Almo/modular-llm-gateway/issues?q=is%3Aissue%20is%3Aopen%20no%3Amilestone) holds the unscheduled work.

## Contribution workflow

For a runnable plugin-extension and recovery walkthrough, follow the [developer demo](docs/demo.md).

Create a branch, make a focused change, and open a pull request. Another team member reviews and approves it before merging to `main`.

## License

[MIT](LICENSE).

## Course information

This product was built for the ITPD course by **Team 9** of organization [ITPD-Almo](https://github.com/ITPD-Almo): @Ali12hamdan, @Mohammed-Nour, @atkond2point0. It is a work in progress developed over ten weekly sprints. The final project report is at [reports/week-10/README.md](reports/week-10/README.md).
