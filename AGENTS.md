# Agent Instructions

The course requirements are routed from [`SKILL.md`](https://github.com/inno-itpd/itpd/blob/main/SKILL.md); read the rule before you change an artifact it checks.

## Layout

- `gateway/` is the product: one FastAPI application.
  - `cli.py` and `__main__.py`: installed `llmgw` and module commands.
  - `setup.py` and `credentials.py`: guided hidden-input setup and private per-user provider profile.
  - `deepseek.py`: fixed-origin HTTPS adapter and safe provider failures; never add keys to plugin dictionaries.
  - `demo.py`: isolated real HTTP demo with ephemeral ports and cleanup.
  - `data/`: default configuration shipped in the wheel.
  - `main.py`: app factory and HTTP endpoints.
  - `config.py`: plugin loading.
  - `execution.py`: supervised request-local worker pipeline and cleanup.
  - `validation.py`: chat/plugin output shape and JSON-size validation.
  - `provider.py`: the deterministic fake provider.
  - `diagnostics.py`: lifecycle events.
  - `analytics.py`: opt-in core-task events with a bounded exporter.
  - `observability.py`: opt-in, content-free request logs and latency histogram for OpenObserve.
  - `plugins/`: the `Plugin` protocol in `base.py` and the bundled plugins.
  - The [testability requirement](docs/quality-requirements/qr/QR-01.md) names the critical modules it covers.
- `config/plugins.json` is the default plugin list; `GATEWAY_CONFIG` selects another file.
- `install.sh` bootstraps the Linux/macOS terminal tool into user-owned directories;
  `requirements-runtime.txt` pins its runtime dependencies. `docs/terminal.md` owns that install/demo recipe.
- `Dockerfile` packages the same CLI with pinned runtime dependencies. `compose.yaml` starts the selected local image on a loopback port.
- `examples/` holds the third-party A/B and slow-hook examples and their configuration files; they load without editing gateway core.
- `tools/customer_console/` is the browser playground for trying reviewed plugins in isolated local Docker containers. Its `drop-in-plugins/` directory is ignored. See the [browser console guide](docs/customer-console.md).
- `tests/` holds the pytest suite; tests use synthetic plugins, fake providers and mocked transports, never a real provider key or an external API call. Isolate XDG_CONFIG_HOME when exercising CLI provider selection so a developer's saved profile cannot trigger a paid call.
- `docs/` holds the maintained artifacts and the documentation site:
  - the vision, the plan and the decisions
  - [configuration-plan.md](docs/configuration-plan.md): the maintained configuration inventory, owners, connections and review date
  - the assumptions and the research
  - `features.md`: user-facing capabilities linked to their stories, requirements and architectural decisions
  - `quality-requirements/`, `functional-requirements/` and the glossary
  - the setup, plugin, operations and demo guides
  - `deployment.md`: the four environments, private VM configuration, manual promotion, campus verification and rollback
  - `ut01-staging.md`: the isolated usability fixture, UTC-window export and offline custom-plugin probe
  - `deployment-tools/`: isolated installer/access-gate helpers, OpenObserve analytics and observability configuration, client evidence collectors and the public-only demo CA certificate
  - `usability-tests/`: maintained usability-test records; identities, recordings, raw notes and private telemetry stay outside the repository.
  - `architecture/`: the container view (`container.svg` source and rendered `container.png`) and the decision records in `architecture/adr/`, with `TEMPLATE.md` for a new `ADR-nnn`

  New maintained documents go here, never into `reports/` first.
- `reports/week-NN/` holds each week's evidence and report, and is not rewritten after its week.
- `.github/` holds the CI workflows, the issue forms and the pull request template.
- `.claude/skills/itpd/` is the course repository as a Git submodule.

Keep this map and the documentation entry points current in the same pull request that introduces a module, example directory or guide; do not describe an unmerged path as already present.

## Checks

| Command | What it checks | CI workflow |
| --- | --- | --- |
| `python -m pytest` | Tests | `tests.yml` |
| `npx markdownlint-cli2 "**/*.md"` | Markdown, with the rules in `.markdownlint-cli2.jsonc` | `markdown.yml` |
| `lychee --exclude-path .claude/skills/itpd './**/*.md'` | Links, using the root `lychee.toml` request and immutable-evidence policy. It fetches external links, so it needs the network; it is the Rust lychee CLI, not the npm package | `lychee.yml` |
| `python -m mkdocs build --strict` | Documentation site; run it after `pip install -r requirements-docs.txt` | `pages.yml`, which builds and deploys from `main` |

Install the tools with `python -m pip install -e ".[test]"` in a Python 3.12 virtual environment, as [`docs/setup.md`](docs/setup.md) describes.

## Conventions

- **Branches:** `<issue-number>-<short-description>` from `main`. One task gets one branch and one pull request; review fixes are new commits on that branch. No stacked, integration, spike or fix-up pull requests. One pull request closes exactly one task issue with `Closes #<number>`, and never a user story.
- **Dependencies:** wait until a required change is on `main`, then merge `main` into the task branch without rewriting history and rerun the checks. A task closes only after its implementation merges into `main` and its acceptance criteria hold; document any agreed deferred operational closure in the current week's report.
- **Commit messages:** one imperative line of at most 72 characters, starting with a capital letter and ending without a full stop; add a body when the reason is not obvious.
- **Pull requests:** use `.github/pull_request_template.md`. The task's `Accountable` member reviews and merges, and the author never approves their own pull request.
- **Links:** in issues and pull requests, link a repository file by its full `https://github.com/ITPD-Almo/modular-llm-gateway/blob/main/...` URL. Inside `docs/`, use relative links. Link a file outside `docs/` by its GitHub URL.
- **Identifiers:** `FR-nnn`, `ADR-nnn` and `DEC-nnn` take three digits and `QR-nn`, `US-nn`, `ASM-nn` and `CFG-nn` two; an identifier is never reused or renumbered.
- **Code:** Python 3.12 with type hints. Plugin hooks are synchronous, take one dictionary and return a new one.
- **Changelog:** a user-visible change adds its line under `[Unreleased]` in `CHANGELOG.md`.
- **Secrets:** no real provider key, prompt, recording or personal data in any file.

The same conventions are written for members in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Do Not Edit

- `.claude/skills/itpd/` is the course's material. Never edit it. A member updates the submodule pin only when the team adopts a new course revision.
- `reports/week-NN/` of a past week is historical evidence. A later correction goes into the current week's report.
- Released sections of `CHANGELOG.md` and published `REL-nn` lines in `docs/project-plan.md` describe tags that already exist. Only the release task's member changes them.
- `docs/decisions.md` is edited only by the member who owns the Customer evidence. Hand over proposed decision text instead.
- `.github/workflows/` is changed in its own pull request, so a broken gate cannot hide inside a feature change.
