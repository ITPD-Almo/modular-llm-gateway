# Sprint 10 review and handoff script

## Context

- Company operators need a gateway they can install, configure and diagnose from the released build.
- **Participants:** Customer, @Ali12hamdan, @Mohammed-Nour, @atkond2point0.
- **Format:** In person on campus, with the deployed build on the university VM.
- **Goal:** Check the MVP `REL-10` with the customer and obtain the handoff decision.
- **Materials:** Build `v0.10.0` deployed on the university VM, the [handoff package](../../handoff.md), the [UAT record](../../docs/user-acceptance-tests.md), and the [threshold goals](../../docs/threshold-of-success.md).

## Agenda

1. 5 minutes.
   Ask the three permission questions and confirm the deployed tag and commit against the VM receipt.
2. 30 minutes.
   Give the customer the test access and run [UAT-01 through UAT-03](../../docs/user-acceptance-tests.md) from their documented start states; if the customer cannot reach the deployment, a teammate runs each test live for the customer to observe and judge.
3. 15 minutes.
   Walk through the [handoff package](../../handoff.md): setup, terminal and deployment guides, limitations, the Issues page link and the private values agreed for `## For customer`.
4. 5 minutes.
   Compare the still-open threshold goals with their recorded outcomes.
5. 5 minutes.
   Read back the UAT outcomes and runners, ask for the handoff decision, and close with the action points and the open-issues link.

## Questions

1. **Closed.** May we record this meeting?
2. **Closed.** May we publish a sanitized transcript in the project repository?
3. **Closed.** If you decline publication, may we share the transcript or recording privately with the instructors?
4. **Open.** Starting from the test account, what happens in UAT-01, UAT-02 and UAT-03 on the deployed `v0.10.0`?
5. **Open.** What instructions, access and evidence would you need to operate the gateway yourself after the handoff?
6. **Closed.** Can you accept the handoff with these results and the recorded limitations?

## Roles

- @Ali12hamdan moderates and runs the demonstration; @Mohammed-Nour records the tested tag, actual runners, UAT outcomes and the customer's decision; @atkond2point0 observes and tracks unanswered questions.
- The Customer runs the tests.
  If access fails at the handoff, @Ali12hamdan runs the remaining tests live for the customer to judge.

## Key improvements

- **Before** "Does the gateway work?" **After** "Starting from the test account, what happens in UAT-01, UAT-02 and UAT-03?" The revised question asks for observable outcomes on the released build, not an overall judgement.
- **Before** "Are the docs good?" **After** "What instructions, access and evidence would you need to operate the gateway yourself after the handoff?" The revised question collects the handoff materials for a concrete job.
