# Week 9 customer review script

## Context

Company operators need a gateway they can install, configure and diagnose, and we expect the plugin workflow to support that, so this review will check the deployed candidate, discuss the quality evidence and agree what the customer needs at handoff.

## Agenda

1. **2 minutes.** Nothing shown. Ask the three permission questions and confirm the rescheduled review arrangements from the [Week 8 action points](../week-08/meeting-report.md#action-points). Questions 1–3.
2. **3 minutes.** Show the Sprint 9 candidate on the university VM from the campus network. Show the source ref and one configured chat through the [production verification route](../../docs/deployment.md#production-and-provider-profiles). If the VM is unavailable to the team, show the local build and the [deployment plan](../../docs/deployment.md), then record the deviation. Question 4.
3. **12 minutes.** On the reviewed build, give the customer the test account and run [UAT-01 through UAT-03](https://github.com/ITPD-Almo/modular-llm-gateway/issues/160) from their documented start states. If the customer cannot reach the deployment, the team runs them live on that build for the customer to judge. Record any check that cannot run and its reason. Walk through the criteria for any story shown as ready and ask for its verdict. [Carried story questions](../week-08/meeting-script.md#questions). Questions 5–8.
4. **4 minutes.** Show the [quality testing plan](../../docs/project-plan.md#quality-requirement-testing-plan), the deployed [usage](../../docs/analytics.md) and [observability](../../docs/observability.md#sli-01) dashboards, the [dated QR-08 campus result](../week-06/README.md#qr-08-qrt-01-campus-run) and the [sanitized UT-01 evidence](../../docs/usability-tests/ut-01/results.md) for QR-09. Confirm the carried usability action's status. Compare any open [threshold goal](../../docs/threshold-of-success.md) against its existing measure and show the recorded statuses. Question 9.
5. **6 minutes.** Show the [setup](../../docs/setup.md) and [deployment](../../docs/deployment.md) guides as the starting handoff material. Confirm what the customer needs to operate the gateway. If time permits, show the [drop-in plugin preview workflow](https://github.com/ITPD-Almo/modular-llm-gateway/issues/175) locally with synthetic data and collect feedback on it. Questions 10–12.
6. **3 minutes.** Nothing shown. Read back each actual UAT outcome and runner, the story verdicts, the handoff expectations and the next actions with owners and due dates. Check the disposition of the deck and reflection update with the team. Question 13.

Plan 30 minutes and ask for up to 60 if the customer can give it. Use the extra time for the live UATs and the criteria for the carried stories.

## Questions

1. **Closed.** May we record this meeting?
2. **Closed.** May we publish a sanitized transcript in the project repository?
3. **Closed.** If you decline publication, may we share the transcript or recording privately with the instructors?
4. **Open.** What would an operator need to get started with this build from a campus workstation?
5. **Closed.** Did the install-and-try journey reach the documented UAT-01 result on the reviewed build?
6. **Closed.** Did the gateway use the configured plugin order and produce the UAT-02 result?
7. **Closed.** Did the two traces show the expected change after disabling the chosen plugin for UAT-03?
8. **Closed, per demonstrated story.** Having seen its criteria, do you accept this story? Record the criteria behind any rejection.
9. **Open.** What would our usability tasks, participant profile and pass bar need to show before you try the gateway with an operator?
10. **Open.** What instructions, access and evidence would you need at the Sprint 10 handoff to operate the gateway yourself?
11. **Open.** Which company rule would you try first, and which synthetic cases should it pass?
12. **Open.** Which timeout, caller access, provider limits, policy-version and data-retention settings matter for that trial?
13. **Closed.** Does this readback match the outcomes, decisions and next actions we agreed?

## Roles

Ali12hamdan moderates and runs the demonstration. Mohammed-Nour notes the tested ref, actual runners, UAT outcomes and customer decisions. Atkond2point0 observes, tracks unanswered questions and notes evidence for the Week 9 report.

## Key improvements

- **Before** “Are the docs good?” **After** “What instructions, access and evidence would you need at the Sprint 10 handoff to operate the gateway yourself?” The revised question asks for the materials the customer needs for a concrete job.
