# Project reflection

## Lessons learned

## Lesson 1

**What happened:** From Sprint 4 to Sprint 10 the team's records improved every time a decision or claim was tied to reproducible evidence — measured fixture outputs behind UAT criteria, dated CI runs behind QR results, commit permalinks behind reports — and every record that relied on memory or verbal claims needed rework. The [Week 9 report](../week-09/README.md) and this week's release record work precisely because they link completed checks to replayable evidence and identify missing results.

**Lesson:** Reproducible checks save time when a teammate needs to confirm a release or investigate a regression.

**Next time:** Make "link the reproducible run" the first field of every result table, before writing any prose summary around it.

## Lesson 2

**What happened:** Two customer reviews slipped ([Week 9 deviation](../week-09/README.md#deviations), this week's missing live handoff), and each slip propagated: `Not run` entries in the UAT index, no story verdicts, and zero recorded story points for both sprints. The team prepared the handoff documents without receiving a Customer decision. The cost appeared weeks later in records that had nothing to do with the meeting itself.

**Lesson:** A missed review leaves story acceptance and UAT results unresolved, even when the team can publish the release.

**Next time:** Treat booking the customer session as a Definition-of-Done item for the first day of the sprint, with a fallback written into the plan the moment the slot is not confirmed.

## Lesson 3

**What happened:** Reporting gaps honestly — declaring the missing review instead of substituting generated outcomes, distinguishing "failed check" from "check without a result" in the quality plan — kept the submission consistent and reviewable, while earlier weeks' optimistic wording had to be corrected later.

**Lesson:** An honest declaration costs one section; an optimistic claim costs a correction chain across every artifact that reused it.

**Next time:** Keep declaring deviations in the same sentence structure as the requirement they answer, so instructors can match the gap to the evidence required.

## Lesson 4

**What happened:** Pinning evidence to commits and tags (permalinks, SHA-pinned install commands, tagged source trees in changelog headings) made the final snapshot self-explanatory; unpinned links drifted or failed the link check exactly when the deadline compressed.

**Lesson:** A release tag and commit hash let the reviewer find the same code and evidence after main changes.

**Next time:** Pin submission evidence at creation time and check the links in CI from Week 1.
