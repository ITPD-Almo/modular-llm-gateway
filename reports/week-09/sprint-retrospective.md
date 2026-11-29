# SPRINT-09 retrospective

Written closeout from repository evidence; it does not assert that a separate team retrospective meeting occurred.

## What Went Well

| What went well                                                                                                                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The three acceptance journeys were defined, reviewed three times against measured fixture runs, and merged with runnable VM steps in [#178](https://github.com/ITPD-Almo/modular-llm-gateway/pull/178). |
| The missing review was recorded compliantly the same week, with the UAT index linking the deviation instead of inventing results.                                                                       |
| The Sprint 9 review script was merged ready for the rescheduled meeting in [#179](https://github.com/ITPD-Almo/modular-llm-gateway/pull/179).                                                           |
| Dependency maintenance landed cleanly, including resolving a circular pydantic/pydantic-core pair.                                                                                                      |

## What Did Not

| Problem                                                                                            | Root cause                                                                                                                                                                               |
| -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The Sprint 9 review did not take place by the due date.                                            | Confirmed: no meeting occurred and no replacement date is recorded; the cause of the miss is not established by the available evidence.                                                  |
| `QR-09 QRT-01` again got no result.                                                                | Confirmed: no eligible counted-session evidence was recorded during the sprint window.                                                                                                   |
| Two assigned process tasks (#159, #165) closed through fallback rather than their assigned owners. | Confirmed: the tasks were handed over during the week and the merged work landed under fallback owners ([#181](https://github.com/ITPD-Almo/modular-llm-gateway/pull/181), this report). |

## Actions

| Action                                                                                                                                                                                            | Owner          | Impact | Reason                                                                                            | Carried |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- | ------ | ------------------------------------------------------------------------------------------------- | ------- |
| Hold sprint planning on the first day, set estimates/owners and confirm a review slot before work starts.                                                                                         | @Ali12hamdan   | High   | Planning again landed at closeout; this is the carried Week 8 action.                             | Yes     |
| Post a mid-sprint state on every scheduled task and reassign any task without a pull request two days before the due date.                                                                        | @Ali12hamdan   | High   | Ownerless tasks stayed idle this week; this is the carried Week 8 action.                         | Yes     |
| Prepare the review script two days before the rescheduled review, rehearse the full evidence flow on the presentation machine, and book the Customer slot inside the first two days of Sprint 10. | @Mohammed-Nour | High   | The script merged only on the due date and no review followed; this is the carried Week 8 action. | Yes     |
| Show every carried story AC by AC at the rescheduled review, run UAT-01 to UAT-03 on the deployed build, and record real DEC verdicts and run rows the same day.                                  | @Mohammed-Nour | High   | No verdicts or UAT results exist; this is the carried Week 8 action extended with the UAT runs.   | Yes     |

## Carried Actions

| Action                                                                                                                                                                       | Outcome                                                                                                                              |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| [Week 8](../week-08/sprint-retrospective.md#actions): “Hold sprint planning on the first day, set estimates/owners and confirm a review slot before work starts.”            | Not done: planning fields landed at closeout and no review slot was confirmed. Re-listed above with Carried: Yes.                    |
| [Week 8](../week-08/sprint-retrospective.md#actions): “Post a mid-sprint state on each task and reassign a task with no PR two days before the deadline.”                    | Not done: no verified team-wide routine; ownerless tasks stayed idle. Re-listed above with Carried: Yes.                             |
| [Week 8](../week-08/sprint-retrospective.md#actions): “Prepare the review script two days before the call and rehearse the full evidence flow on the presentation machine.”  | Not done: the script merged on the due date itself and no review followed it to rehearse against. Re-listed above with Carried: Yes. |
| [Week 8](../week-08/sprint-retrospective.md#actions): “Show every carried story AC by AC, record real DEC verdicts, and retain the original independent usability protocol.” | Not done: no Customer meeting took place, so no verdicts exist. Re-listed above with Carried: Yes.                                   |

Causes and actions are a written evidence review, not an individual performance assessment.
