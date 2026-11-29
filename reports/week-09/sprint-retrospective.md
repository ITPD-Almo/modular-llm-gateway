# SPRINT-09 retrospective

Written closeout from repository evidence; it does not assert that a separate team retrospective meeting occurred.

## What Went Well

| Strength | Evidence |
| --- | --- |
| The three acceptance journeys were defined, reviewed three times against measured fixture runs, and merged with runnable VM steps. | [#178](https://github.com/ITPD-Almo/modular-llm-gateway/pull/178), [docs/user-acceptance-tests.md](../../docs/user-acceptance-tests.md) |
| The missing review was recorded compliantly the same week, with the UAT index linking the deviation instead of inventing results. | [#180](https://github.com/ITPD-Almo/modular-llm-gateway/pull/180), [the Week 9 deviations](README.md#deviations) |
| The Sprint 9 review script was merged ready for the rescheduled meeting. | [#179](https://github.com/ITPD-Almo/modular-llm-gateway/pull/179) |
| Dependency maintenance landed cleanly, including resolving a circular pydantic/pydantic-core pair. | [#153](https://github.com/ITPD-Almo/modular-llm-gateway/pull/153) to [#157](https://github.com/ITPD-Almo/modular-llm-gateway/pull/157) |

## What Did Not

| Problem | Evidence-based cause / limit |
| --- | --- |
| The Sprint 9 review did not take place by the due date. | No confirmed Customer meeting slot during the week; the sprint closed without verdicts or UAT results. |
| Sprint planning landed at closeout instead of at the start of the week. | The planning task had no owner activity until the closeout draft. |
| `QR-09 QRT-01` again got no result. | No counted usability sessions ran, so the sample/instrumentation shortfall persists. |
| Two of the eight scheduled process tasks had no owner movement during the week. | Only the tasks with merged PRs (#160, #161, #163) closed; see the contribution table in the report. |

## Actions

| Action | Owner | Impact | Reason | Carried |
| --- | --- | --- | --- | --- |
| Book the rescheduled Sprint 9 review inside the first two days of Sprint 10 and confirm the Customer slot before any other Sprint 10 work starts. | Ali12hamdan | High | Every Sprint 10 artifact (UAT runs, verdicts, handoff) depends on this meeting. | No |
| Run UAT-01 to UAT-03 on the deployed build at the rescheduled review and record each run row with its actual runner and DEC-nnn the same day. | Mohammed-Nour | High | The UAT record must gain real results before the handoff. | No |
| Schedule the QR-09 counted sessions now, with the verification gate from #135, so the verdict cannot slip a third sprint. | Mohammed-Nour | High | The testing plan has carried this row since SPRINT-08. | Yes |
| Post a mid-sprint state on every scheduled task and reassign any task without a pull request two days before the due date. | Ali12hamdan | High | This week two ownerless tasks proved that unowned work does not move. | Yes |

## Carried Actions

| Week 8 action | Outcome |
| --- | --- |
| “Hold sprint planning on the first day, set estimates/owners and confirm a review slot before work starts.” | Not done: planning fields landed at closeout and no review slot was confirmed. Carry forward. |
| “Post a mid-sprint state on each task and reassign a task with no PR two days before the deadline.” | Not done as a verified routine; ownerless tasks stayed idle. Carry forward. |
| “Prepare the review script two days before the call and rehearse the full evidence flow on the presentation machine.” | Partially done: the script merged on the due date itself, but no review followed it to rehearse against. Carry forward. |
| “Show every carried story AC by AC, record real DEC verdicts, and retain the original independent usability protocol.” | Not done: no Customer meeting took place, so no verdicts exist. Carry forward. |

Every row above traces to [the Week 8 actions](../week-08/sprint-retrospective.md#actions); the corresponding action remains listed with Carried: Yes. Causes and actions are a written evidence review, not an individual performance assessment.
