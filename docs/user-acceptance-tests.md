# User acceptance tests

## The Tests

| Test              | Journey                                                           | Status | SPRINT-09                | SPRINT-10                 |
|-------------------|-------------------------------------------------------------------|--------|--------------------------|---------------------------|
| [UAT-01](#uat-01) | Install and try the gateway with one command                      | Active | [Not run][week09-review] | [Not run][week10-handoff] |
| [UAT-02](#uat-02) | Start the gateway with my plugins in the order I set              | Active | [Not run][week09-review] | [Not run][week10-handoff] |
| [UAT-03](#uat-03) | See what each plugin did to my request and skip a disabled plugin | Active | [Not run][week09-review] | [Not run][week10-handoff] |

[week09-review]: https://github.com/ITPD-Almo/modular-llm-gateway/blob/cc088cfa73432d5bf84e80e9df7e1373c22aa3ab/reports/week-09/README.md#deviations
[week10-handoff]: https://github.com/ITPD-Almo/modular-llm-gateway/blob/main/reports/week-10/README.md#deviations

## UAT-01

Install and try the gateway with one command on a clean account, without preparing Git, Python or Docker first, and confirm the deployed production candidate answers.

**Status:** Active

**Start state:** The reviewed candidate source SHA is deployed to production and reachable at `https://<production-url>:8002` from a campus client, with the private curl configuration (demo CA plus the owner code) supplied through the Moodle wrapper. Synthetic seed data and the fake provider are in use.

**Steps:** On a clean machine, run the terminal installer pinned to the same reviewed source SHA per [the terminal walkthrough](terminal.md#one-line-installation), then export the PATH line it prints and run `llmgw demo`. Confirm the installed ref against the VM's `current-ref` receipt under `$DEPLOY_ROOT/production/`; do not rely on `llmgw --version`, which is shared across commits. Then exercise the deployed candidate with the private curl configuration: `GET https://<production-url>:8002/health` and one `POST /v1/chat/completions` synthetic chat. Record the compared receipt SHAs as the build identifier.

**Expected result:** All five demo scenarios pass, the installer receipt and the VM `current-ref` receipt both equal the reviewed source SHA, authenticated health returns HTTP 200 with `{"status":"ok"}`, and the chat reply carries the fake provider answer with an `X-Request-ID` header.

| Sprint    | Date       | Runner | Build   | Result  | Evidence                                                                                                                                                                                       | DEC-nnn |
|-----------|------------|--------|---------|---------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------|
| SPRINT-10 | 2026-12-06 | —      | v0.10.0 | Not run | [Sprint 10 review report](https://github.com/ITPD-Almo/modular-llm-gateway/blob/main/reports/week-10/meeting-report.md#user-acceptance-tests): the live review and handoff did not take place. | —       |

## UAT-02

Start the gateway with my plugins in the order I set.

**Status:** Active

**Start state:** The test instance runs on the university VM under the reviewed source SHA, using the fixture `$DEPLOY_ROOT/production/releases/<source-sha>/source/examples/ab-plugins.json`, which lists `gateway.plugins.add_metadata.MetadataPlugin` first and `examples.ab_plugin.ABReplacePlugin` second.

**Steps:** In the isolated VM test shell, set `PYTHONPATH` to the reviewed `source/` directory from the fixture path above. Run `llmgw plugins --config <fixture>` to show the configured order, start the isolated instance with `llmgw serve --provider fake --config <fixture>`, and send `llmgw chat "hello"` from another terminal.

**Expected result:** `llmgw plugins` prints the two entries in fixture order, the trace shows `metadata` applied first and `ab_replace` applied second, and the final reply is `BBBB`.

| Sprint    | Date       | Runner | Build   | Result  | Evidence                                                                                                                                                                                       | DEC-nnn |
|-----------|------------|--------|---------|---------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------|
| SPRINT-10 | 2026-12-06 | —      | v0.10.0 | Not run | [Sprint 10 review report](https://github.com/ITPD-Almo/modular-llm-gateway/blob/main/reports/week-10/meeting-report.md#user-acceptance-tests): the live review and handoff did not take place. | —       |

## UAT-03

See what each plugin did to my request and skip a disabled plugin.

**Status:** Active

**Start state:** An isolated instance runs on the university VM under the reviewed source SHA with the fixture `$DEPLOY_ROOT/production/releases/<source-sha>/source/examples/slow-plugins.json`: `gateway.plugins.add_metadata.MetadataPlugin`, then `examples.slow_plugin.SlowPlugin`, then `gateway.plugins.uppercase.UppercasePlugin`, using synthetic seed data.

**Steps:** In the isolated VM test shell, set `PYTHONPATH` to the reviewed `source/` directory from the fixture path above. Start `llmgw serve --provider fake --config <fixture>` and send one `llmgw chat "hello"` request. Record the `X-Request-ID`, reply trace and hook events for that request ID in the operator log per [the event contract](operations.md#event-contract). Copy the fixture, remove the `gateway.plugins.uppercase.UppercasePlugin` entry, stop the instance, start it again in the same shell with `llmgw serve --provider fake --config <edited-fixture>` and send the same request.

**Expected result:** The first reply shows the trace `metadata → uppercase` with `fake: HELLO`; the second reply shows `metadata` only with `fake: hello`, the `uppercase` hook is absent from its trace, and `SlowPlugin` still runs on both requests although it adds no reply trace — prove it with its `request`-stage hook events keyed to each request ID in the operator log.

| Sprint    | Date       | Runner | Build   | Result  | Evidence                                                                                                                                                                                       | DEC-nnn |
|-----------|------------|--------|---------|---------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------|
| SPRINT-10 | 2026-12-06 | —      | v0.10.0 | Not run | [Sprint 10 review report](https://github.com/ITPD-Almo/modular-llm-gateway/blob/main/reports/week-10/meeting-report.md#user-acceptance-tests): the live review and handoff did not take place. | —       |
