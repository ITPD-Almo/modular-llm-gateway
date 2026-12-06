# Sprint 10 retrospective

## What Went Well

| What went well                                                                                                                                  |
|-------------------------------------------------------------------------------------------------------------------------------------------------|
| The user README was rewritten for product users with a pinned, copy-pasteable install path and an honest limits section.                        |
| `REL-10` was cut and published as the final MVP tag even without a live review, so the frozen product state has a protected identifier.         |
| The team showed a recorded product demo to the Customer on 2026-12-04. DEC-014 allowed recorded demos when a live review could not be arranged. |
| The team verified the tagged release in staging and production over Tailscale and recorded which campus checks remain pending.                  |

## What Did Not

| Problem                                                                                                   | Root cause                                                                                                           |
|-----------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------|
| The combined live review and handoff did not take place, so no UAT ran and no acceptance decision exists. | The team did not confirm a live handoff slot.                                                                        |
| `QR-09 QRT-01` stayed `Not verified`, leaving the usability quality claim without evidence.               | No eligible, independently attempted session was verified. The two guided pilots did not meet the counting protocol. |
| Several Sprint 10 tasks still had no GitHub assignees on the due date.                                    | The team did not consistently assign owners in the sprint milestone.                                                 |

## Actions

| Action                                                                                                         | Owner          | Impact | Reason                                                                                               | Carried |
|----------------------------------------------------------------------------------------------------------------|----------------|--------|------------------------------------------------------------------------------------------------------|---------|
| Record release verification and Customer acceptance separately in the release log.                             | @Ali12hamdan   | High   | Operator checks and a recorded demo do not provide evidence of Customer acceptance.                  | No      |
| Maintain a handoff package with setup instructions, links and unresolved limitations.                          | @Mohammed-Nour | Medium | The documentation gives the Customer a usable starting point when a live walkthrough is unavailable. | No      |
| Start participant recruitment two weeks before any counted usability session and treat it as a scheduled task. | @atkond2point0 | High   | Counted sessions need confirmed participants, consent and independent attempts.                      | No      |

## Carried Actions

| Action                                                                                                                                                                                                                                                    | Outcome                                                                                                        |
|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|
| [Week 9](../week-09/sprint-retrospective.md#actions): "Hold sprint planning on the first day, set estimates/owners and confirm a review slot before work starts."                                                                                         | `Not done`: the Sprint 10 plan merged on the due date, and no combined live review took place.                 |
| [Week 9](../week-09/sprint-retrospective.md#actions): "Post a mid-sprint state on every scheduled task and reassign any task without a pull request two days before the due date."                                                                        | `Not done`: GitHub still showed scheduled tasks without assignees on the due date.                             |
| [Week 9](../week-09/sprint-retrospective.md#actions): "Prepare the review script two days before the rescheduled review, rehearse the full evidence flow on the presentation machine, and book the Customer slot inside the first two days of Sprint 10." | `Not done`: the script merged before the deadline. There is no confirmed early booking or completed rehearsal. |
| [Week 9](../week-09/sprint-retrospective.md#actions): "Show every carried story AC by AC at the rescheduled review, run UAT-01 to UAT-03 on the deployed build, and record real DEC verdicts and run rows the same day."                                  | `Not done`: there was no live review and the UATs did not run. No verdict was recorded.                        |

With no later sprint, `Not done` actions stay here as their own outcomes and are not re-listed in `## Actions`; all new actions above carry `Carried: No`. Causes and actions are a written evidence review, not an individual performance assessment.
