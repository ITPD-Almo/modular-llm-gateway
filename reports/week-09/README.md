# Week 9 — Modular LLM Gateway — Team 9

## Summary

The Sprint 9 increment defined the three acceptance journeys, prepared the customer review, and recorded the sprint closeout evidence; no product code changed beyond dependency maintenance.
The in-person Sprint 9 review did not take place by 2026-11-29, so `UAT-01` through `UAT-03` are recorded `Not run` with no Sprint 9 results, story verdicts or handoff expectations (see [Deviations](#deviations)).
The quality plan keeps `QR-01`, `QR-02` and `QR-08` at `Passes` from their dated runs, and `QR-09 QRT-01` remains `Not verified` with the declared sample/instrumentation shortfall because no eligible evidence was recorded this week.
No threshold goal was reviewed at a meeting; all four goals keep their recorded `Missed` outcomes.
The handoff preparation therefore rests on artifacts only: the setup, terminal and deployment documentation are ready, while the Customer's expectations, the UAT results and `handoff.md` remain open.
Sprint 10 must reschedule the review, run the three UATs on the deployed build, settle the carried story verdicts, cut `REL-10`, deliver the handoff package, the deck and the reflection, and reach the final repository state.

## Quality plan results

| Test         | Result       | Last check | Evidence                                                                                                                       |
| ------------ | ------------ | ---------- | ------------------------------------------------------------------------------------------------------------------------------ |
| QR-01 QRT-01 | Passes       | SPRINT-09  | [102 tests in 18.37 seconds on the released commit](https://github.com/ITPD-Almo/modular-llm-gateway/actions/runs/46285968035) |
| QR-02 QRT-01 | Passes       | SPRINT-05  | [Testing plan](../../docs/project-plan.md#quality-requirement-testing-plan)                                                    |
| QR-08 QRT-01 | Passes       | SPRINT-06  | [Testing plan](../../docs/project-plan.md#quality-requirement-testing-plan)                                                    |
| QR-09 QRT-01 | Not verified | —          | [Testing plan](../../docs/project-plan.md#quality-requirement-testing-plan)                                                    |

`QR-09 QRT-01` was planned for SPRINT-09 but no eligible evidence was recorded, so it is neither a failed check nor a result; the shortfall is declared here and carried into Sprint 10.
A failed check and a check without a result are distinguished deliberately: only the first three rows have dated results.

## Threshold review

No Sprint 9 review took place, so no threshold goal was assessed against new data this week.
[TOS-01](../../docs/threshold-of-success.md#tos-01), [TOS-02](../../docs/threshold-of-success.md#tos-02), [TOS-03](../../docs/threshold-of-success.md#tos-03) and [TOS-04](../../docs/threshold-of-success.md#tos-04) keep their recorded `Missed` outcomes unchanged.

## Handoff preparation

Ready: the three acceptance journeys with runnable steps on the VM build ([docs/user-acceptance-tests.md](../../docs/user-acceptance-tests.md)), the [Sprint 9 review script](meeting-script.md) for the rescheduled meeting, and the operator-facing [setup](../../docs/setup.md), [terminal](../../docs/terminal.md) and [deployment](../../docs/deployment.md) guides.
Missing: the Customer's handoff expectations (no meeting took place), the UAT run results, the story acceptance verdicts, `handoff.md`, and the `REL-10` release with its deployment.
The rescheduled review will use the merged script; the handoff package itself is Sprint 10 work per Assignment 10.

## Deployment evidence

The tagged build `e26a699` is installed on university-VM staging. The isolated installed-package demo passed all five scenarios. From the submission workstation the gateway rejected anonymous access and returned 200 with the test credentials. Production still serves its previous build: the required campus staging check for promotion was not available. These are operator checks, so the three customer UATs remain `Not run` and the [Deviations](#deviations) entry stands.

## Coverage

| Deliverable          | Where                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Sprint plan          | [docs/project-plan.md#sprint-09](../../docs/project-plan.md#sprint-09), [docs/project-plan.md#sprint-10](../../docs/project-plan.md#sprint-10)                                                                                                                                                                                                                                                                                                                                 |
| UAT record           | [docs/user-acceptance-tests.md](../../docs/user-acceptance-tests.md)                                                                                                                                                                                                                                                                                                                                                                                                           |
| Sprint 9 UAT run     | None: the review did not take place; see [Deviations](#deviations) and the UAT index.                                                                                                                                                                                                                                                                                                                                                                                          |
| `REL-09`             | [v0.9.0](https://github.com/ITPD-Almo/modular-llm-gateway/releases/tag/v0.9.0), the [released changelog](https://github.com/ITPD-Almo/modular-llm-gateway/blob/46ef35c78c9825692223e55f19235c07ce443d75/CHANGELOG.md#090---2026-11-29), [merged PR #183](https://github.com/ITPD-Almo/modular-llm-gateway/pull/183) and [the REL-09 plan section](https://github.com/ITPD-Almo/modular-llm-gateway/blob/d19bdca547449838f5abf8e0d27dfdebbda6cfbb/docs/project-plan.md#rel-09). |
| Meeting script       | [reports/week-09/meeting-script.md](meeting-script.md)                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Meeting report       | None: the Sprint 9 review did not take place; see [Deviations](#deviations).                                                                                                                                                                                                                                                                                                                                                                                                   |
| Meeting transcript   | None: there is no meeting recording because no meeting took place.                                                                                                                                                                                                                                                                                                                                                                                                             |
| Sprint retrospective | [reports/week-09/sprint-retrospective.md](sprint-retrospective.md)                                                                                                                                                                                                                                                                                                                                                                                                             |
| AI usage             | [reports/week-09/ai-usage.md](ai-usage.md)                                                                                                                                                                                                                                                                                                                                                                                                                                     |

## Contribution

| GitHub username | Contribution                                                                                                                                                                                                                                                                                         |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| @Mohammed-Nour  | [The UAT definitions #178](https://github.com/ITPD-Almo/modular-llm-gateway/pull/178) and, as fallback coverage, the Sprint 9/10 planning fields [#181](https://github.com/ITPD-Almo/modular-llm-gateway/pull/181) and this report [#182](https://github.com/ITPD-Almo/modular-llm-gateway/pull/182) |
| @Ali12hamdan    | [The review script #179](https://github.com/ITPD-Almo/modular-llm-gateway/pull/179), [the missing-review record #180](https://github.com/ITPD-Almo/modular-llm-gateway/pull/180), and three review rounds on #178 with measured fixture outputs                                                      |
| @atkond2point0  | Assigned tasks #159 and #165 were handed over during the week; the merged work landed through fallback owners: [#181](https://github.com/ITPD-Almo/modular-llm-gateway/pull/181) and this report. The Week 10 planning issues remain available for pickup.                                           |

## Repository evidence

Merged pull requests: [#178](https://github.com/ITPD-Almo/modular-llm-gateway/pull/178), [#179](https://github.com/ITPD-Almo/modular-llm-gateway/pull/179), [#180](https://github.com/ITPD-Almo/modular-llm-gateway/pull/180), [#181](https://github.com/ITPD-Almo/modular-llm-gateway/pull/181), [#183](https://github.com/ITPD-Almo/modular-llm-gateway/pull/183) and [#184](https://github.com/ITPD-Almo/modular-llm-gateway/pull/184). Green checks on the latest `main`: [Markdown check](https://github.com/ITPD-Almo/modular-llm-gateway/actions/runs/46289559669), [Check Markdown links](https://github.com/ITPD-Almo/modular-llm-gateway/actions/runs/46289559653), [Actionlint](https://github.com/ITPD-Almo/modular-llm-gateway/actions/runs/46289559668), [Tests](https://github.com/ITPD-Almo/modular-llm-gateway/actions/runs/46289559603) and [Terminal installation](https://github.com/ITPD-Almo/modular-llm-gateway/actions/runs/46289559648).

## Deviations

The Sprint 9 in-person customer review did not take place. UAT-01 through UAT-03 have no Sprint 9 results, and the review produced no customer verdicts or handoff decisions. The team will carry the missed review, the outstanding tests, and the discussion of what the Customer needs at handoff into Sprint 10.

## Privacy

No private-only material was committed to the repository.
