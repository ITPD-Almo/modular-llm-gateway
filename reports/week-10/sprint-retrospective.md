# Sprint 10 retrospective

## What Went Well

| What went well                                                                                                                          |
|-----------------------------------------------------------------------------------------------------------------------------------------|
| The user README was rewritten for product users with a pinned, copy-pasteable install path and an honest limits section.                |
| `REL-10` was cut and published as the final MVP tag even without a live review, so the frozen product state has a protected identifier. |
| The recorded demo was shown to the Customer asynchronously on 2026-12-04 under DEC-014, keeping the customer evidence chain alive.      |
| The Week 10 evidence set (report, script, handoff, retrospective, AI usage) merged with green Markdown, link and product CI on `main`.  |

## What Did Not

| Problem                                                                                                   | Root cause                                                                                                                       |
|-----------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------|
| The combined live review and handoff did not take place, so no UAT ran and no acceptance decision exists. | The review slot was never booked inside the sprint; the missed Sprint 9 review repeated because booking stayed a carried action. |
| `QR-09 QRT-01` stayed `Not verified`, leaving the usability quality claim without evidence.               | UT-01 never recruited valid participants; recruitment was deferred while meeting preparation consumed the sprint.                |
| Several Sprint 10 tasks had no owner for most of the week and landed at the deadline.                     | The mid-sprint state-posting routine from the Week 8 retrospective was never adopted team-wide.                                  |

## Actions

| Action                                                                                                          | Owner          | Impact | Reason                                                                                       | Carried |
|-----------------------------------------------------------------------------------------------------------------|----------------|--------|----------------------------------------------------------------------------------------------|---------|
| Book the next customer session the moment a sprint opens, before any issue work starts.                         | @Ali12hamdan   | High   | This is the third sprint where the meeting slipped because the slot was not confirmed early. | No      |
| Keep a ready-to-run handoff package updated from Week 8 on, so a lost meeting costs evidence rather than scope. | @Mohammed-Nour | Medium | The handoff package was assembled in the final days while the release was being cut.         | No      |
| Start participant recruitment two weeks before any counted usability session and treat it as a scheduled task.  | @atkond2point0 | High   | `QR-09 QRT-01` ended unverified because recruitment never became a scheduled, owned task.    | No      |

## Carried Actions

| Action                                                                                                                                                                                                                                                    | Outcome                                                                                                                                 |
|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------|
| [Week 9](../week-09/sprint-retrospective.md#actions): "Hold sprint planning on the first day, set estimates/owners and confirm a review slot before work starts."                                                                                         | `Not done`: planning merged on day one, but no review slot was ever confirmed and the combined meeting did not take place.              |
| [Week 9](../week-09/sprint-retrospective.md#actions): "Post a mid-sprint state on every scheduled task and reassign any task without a pull request two days before the due date."                                                                        | `Not done`: no team-wide routine was adopted; several tasks were ownerless until the deadline closeout.                                 |
| [Week 9](../week-09/sprint-retrospective.md#actions): "Prepare the review script two days before the rescheduled review, rehearse the full evidence flow on the presentation machine, and book the Customer slot inside the first two days of Sprint 10." | `Not done`: the script merged before the deadline, but the slot was not booked and no live review followed to rehearse against.         |
| [Week 9](../week-09/sprint-retrospective.md#actions): "Show every carried story AC by AC at the rescheduled review, run UAT-01 to UAT-03 on the deployed build, and record real DEC verdicts and run rows the same day."                                  | `Not done`: there was no live review, so no runner, build or verdict exists for any UAT; the runs are recorded `Not run` in the record. |

With no later sprint, `Not done` actions stay here as their own outcomes and are not re-listed in `## Actions`; all new actions above carry `Carried: No`. Causes and actions are a written evidence review, not an individual performance assessment.
