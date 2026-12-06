# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.10.0](https://github.com/ITPD-Almo/modular-llm-gateway/tree/v0.10.0) - 2026-12-06

### Changed

- The Python package version now tracks the release tag (`0.10.0` instead of the stale `0.7.0`) so `llmgw --version` and the release page agree. Gateway API and plugin behavior are unchanged from v0.9.0; existing deployments need no configuration migration or mandatory upgrade.

## [0.9.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.9.0) - 2026-11-29

### Changed

- Refresh the compiled runtime dependency pins (`fastapi` 0.165.0, `pydantic` 2.14.4 with `pydantic-core` 2.50.5); existing v0.8.0 deployments need no configuration migration or mandatory upgrade. Gateway API/plugin behavior and Python package version 0.7.0 are unchanged.

## [0.8.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.8.0) - 2026-11-21

### Changed

- Refresh the compiled runtime dependency pins; existing v0.7.0 deployments need no configuration migration or mandatory upgrade. Gateway API/plugin behavior and Python package version 0.7.0 are unchanged.

## [0.7.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.7.0) - 2026-11-15

### Added

- Deploy a selected gateway image with Docker Compose and rehearse the usability session on a separate fake-provider staging instance.

### Fixed

- Keep usability-test chats out of the usage metrics while preserving the private session export.

## [0.6.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.6.0) - 2026-11-08

### Added

- Opt-in analytics for configured chat usage, with a separate staging smoke source and a private trial dashboard for each environment.
- Opt-in OpenObserve export of chat outcomes and latency, with separate staging and production configuration and a documented staging diagnosis check.

### Fixed

- Use full-width panels on the telemetry dashboards and readable outcome labels on the request diagnosis chart.

## [0.5.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.5.0) - 2026-10-31

### Added

- A [features page](docs/features.md) that lists what the gateway lets you do, in plain words, with links to the stories and requirements behind each capability.
- Guided `llmgw setup` with hidden API-key entry, read-only DeepSeek model discovery, private local persistence, provider status and logout; no `.env` editing is needed.
- An opt-in DeepSeek adapter using the saved model, a 128-output-token cap, no automatic retries and a separate supervised provider deadline, while `llmgw demo` remains offline.
- An installed `llmgw` terminal command for serving, chat, health checks, plugin inspection, workspace creation and a self-contained five-scenario demo.
- A Linux/macOS installer that provisions an isolated Python runtime without requiring Git, system Python, Docker, sudo or a provider key; runtime dependencies are pinned for the installer.

### Fixed

- Ship the default plugin configuration and demo plugins inside the Python package, so an installed wheel works outside a repository checkout.

## [0.2.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.2.0) - 2026-10-25

### Added

- Content-free plugin lifecycle events and gateway-generated `X-Request-ID` correlation for chat results and handled failures; see the [operating guide](docs/operations.md).
- Supervised request workers with configurable hook deadlines, bounded admission, worker termination/reaping and safe malformed-output errors.
- A third-party A/B example plugin loaded by configuration, a slow-plugin demo example, a step-by-step [demo](docs/demo.md), and a fuller [plugin guide](docs/plugins.md) and [setup guide](docs/setup.md) with a reset procedure.

### Changed

- Invalid chat bodies return a fixed HTTP 422 detail and a gateway-generated request ID without echoing input values.
- Default admission is four concurrent request workers per application process; even healthy traffic above capacity can receive HTTP 503 rather than waiting in a queue.
- Plugin instances are shared between the hooks of one request and reset for each new request, isolating failure recovery from later requests.

## [0.1.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.1.0) - 2026-10-17

### Added

- A FastAPI gateway with JSON-configured request and response plugins.
- Metadata and uppercase example plugins, with request and response audit entries.
- A deterministic fake provider, setup documentation, a plugin contract, and five automated tests.
- A public documentation site with the project plan, risks, and workflow documents.

Customer validation was not completed for this release. The three candidate stories remain open for a later verdict.

<!-- markdownlint-disable-file MD024 -->
