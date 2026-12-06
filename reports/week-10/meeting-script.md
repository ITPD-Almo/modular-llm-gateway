# Sprint 10 review and handoff script

## Context

Company operators need a gateway they can install, configure and diagnose, and this session checks whether the released build and the handoff material let the Customer operate it.

## Agenda

1. **5 minutes.** Nothing shown. Ask the permission questions before starting any recording. Questions 1–3.
2. **8 minutes.** Show the deployed release and compare its tag and commit to the VM receipt using the [production verification steps](../../docs/deployment.md#production-and-provider-profiles). Show how to reach health and open the product with the private test access. Question 4.
3. **24 minutes.** Run the [three acceptance journeys](../../docs/user-acceptance-tests.md#the-tests) on the tagged build, eight minutes each. Let the Customer run them; if they cannot reach the gateway, the team runs the same tests live for them to judge. Record a reason for any test that still cannot run. Questions 5–7.
4. **13 minutes.** Walk through the [handoff](../../handoff.md), including setup, operations, unresolved limitations, where the private values are supplied, and the Issues page. Confirm what the Customer needs for a first trial and how to handle access and any data export. Questions 8–9.
5. **5 minutes.** Show the [Week 8 carried actions](../week-08/meeting-report.md#action-points), [unresolved questions](../week-08/meeting-report.md#open-questions), [Week 9 handoff preparation](../week-09/README.md#handoff-preparation), and [UT-01 results](../../docs/usability-tests/ut-01/results.md). Check the review arrangement, independent-session evidence and deck/reflection status. Record any fresh decision on the adoption evidence, carried stories or trial settings that affects the handoff. Review only still-open [threshold goals](../../docs/threshold-of-success.md). The four currently recorded goals are `Missed`. Question 10.
6. **5 minutes.** Show the [handoff](../../handoff.md) and UAT record. Ask for the handoff decision, then read back the tested build, outcomes, decisions and each action with its owner and due date. Questions 11–12.

## Questions

1. **Closed.** May we record this meeting?
2. **Closed.** May we publish a sanitized transcript in the project repository?
3. **Closed.** If you decline publication, may we share the transcript or recording privately with the instructors?
4. **Closed.** Can you reach the deployed release with the test account?
5. **Closed.** Did the install-and-try journey produce the documented UAT-01 result?
6. **Closed.** Did the gateway run the configured plugins in order and produce the UAT-02 reply?
7. **Closed.** Did the two traces show the expected change after disabling the selected plugin in UAT-03?
8. **Open.** What instructions, access and data-handling arrangements do you need to operate this build?
9. **Open.** Which timeout, access, retention or masking setting would change the first trial?
10. **Open.** Which outstanding story criterion or piece of independent usability evidence would change whether you start the trial?
11. **Closed.** Do you accept the handoff with these results and limitations?
12. **Closed.** Does this readback match the decisions, outcomes and next actions?

## Roles

Ali12hamdan moderates and runs the tests if the Customer cannot reach the deployed build. Mohammed-Nour records the tag, runners, outcomes and decisions. Atkond2point0 observes and tracks the remaining questions and actions.

## Key improvements

- **Before** “Does the gateway work?” **After** “Did the gateway run the configured plugins in order and produce the UAT-02 reply?” The revised question ties the verdict to an observable result on the build shown.
