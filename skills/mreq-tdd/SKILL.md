---
name: mreq-tdd
description: Fix a bug test-first. Write the smallest test that fails for the bug's reason, see it fail, fix the cause, then see it pass, under the test rules of mreq-testguard. When a test would be expensive, integration-heavy or unclear, use the closest check you can run instead. mreq-apply reads it for each task that fixes a bug. Use for /mreq-tdd.
argument-hint: "[<bug>]"
disable-model-invocation: true
---

# mreq-tdd

Run only when the user invoked this skill: typed `/mreq-tdd` (any prefix counts), or asked for it by name. `mreq-apply` and its implementer may also send you here: they work a bug fix the user started. If you are reading this file on your own, stop and ask the user to run `/mreq-tdd <bug>`.

Make the bug executable before you change the production code. The result is one focused regression test that fails before the fix and passes after it.

**Input**: Optional. The bug: a description, an error, an issue, or the `.mreq/` document and task that `mreq-apply` works. When there is none, it is the bug this conversation is about.

## Language

Write and reply in the language the agent instruction files (`AGENTS.md`, `CLAUDE.md`, ...) set. When they set none, use the language the user writes in.

## The test rules

Before step 1, load the `mreq-testguard` skill the way your agent allows, then come back to step 1 here and follow its rules in every step:
- **With a skill tool** (Claude Code: the Skill tool): call it by the name your skill list shows: `mreq:mreq-testguard` when mreq is installed as the Claude Code plugin, `mreq-testguard` otherwise. When the call fails with `Unknown skill` and names the skill to use (`Did you mean ...`), call that name once.
- **Without one** (Codex, Grok, Antigravity, or a subagent with no skill tool): when your agent's skill list already gives `mreq-testguard`'s absolute path, read that file; otherwise read `${CLAUDE_SKILL_DIR}/../mreq-testguard/SKILL.md` in full. `${CLAUDE_SKILL_DIR}` is the directory that holds this SKILL.md. When the variable is left as written, put the absolute path of this SKILL.md's directory in its place yourself: the directory of the path you loaded this file from. Never read a path that still holds `${`. Write every path with `/`, never with `\`, on Windows too. In that file, the skill-directory variable means that skill's directory, not this one.

When the skill is not installed (the skill tool knows no such skill and names no other, or its SKILL.md does not exist), say so once, and go on under "Guardrails". When the call is denied, give the user the Claude Code allow rule for the name you called, for example `Skill(mreq:mreq-testguard)`, then go on under "Guardrails", and say in the report that the test rules were not loaded.

Its "Failures that were there before" comes before step 3: the new test is a change too.

## Steps

1. **Understand the bug.** Name the expected behavior and where the spec says it, the actual behavior, the code path, and the smallest input that shows the bug. An `issue` document holds them in `## Symptom` (Repro, Expected, Actual).
2. **Pick the narrowest check you can run.** Prefer the kind of test, and the test file, that already covers this code path: unit, component or integration. When no cheap test path exists, go to "When a test costs too much". Build no new harness only for this step.
3. **Write the failing test.** Write the smallest test that would have caught the bug. Drive the code through its public interface, and take the expected value from the spec. Do not copy the current implementation into the test.
4. **Run it before the fix.** It must fail, and for the bug's reason: the assertion on the wrong value, not an import error, a typo or a missing fixture. When it passes, or fails for another reason, correct the test or the reproduction first. Change no production code in this step.
5. **Fix the cause.** Make the smallest change to the production code that gives the expected behavior. Keep the contracts of the code around it. Change no test in this step.
6. **Run it after the fix.** The test passes. Then run the related tests.
7. **Finish.** Do "Before you say done" of `mreq-testguard`, then report as "The report" gives.

## When a test costs too much

Do not force a test when it needs a broad harness, brittle mocks, a slow end-to-end setup, state that only production has, unclear repro steps, or large fixture changes that have nothing to do with the bug. Use the closest check you can run instead: a script, a repro command, browser automation, a snapshot comparison, a log assertion, or one focused integration test. Run it before and after the fix, as steps 4 and 6 give.

No new test is better than a bad test. A bad test mostly tests mocks, copies the current implementation, depends on timing or unrelated global state, needs expensive infrastructure for a small fix, or is deleted right after it proves the fix.

## A flaky bug

Make the test deterministic: control the time, the order, the random seed and the shared state that the bug depends on. Name in the report the signal that the test locks down.

## A class of bugs

When the bug shows a wider class of failures, finish this test and this fix first. Then name the other cases as follow-ups. Add tests for them only when the task asks for them.

## Inside mreq-apply

- The document's tasks set which steps you do now. In an `issue` document, the task that reproduces the bug is steps 1 to 4, the fix task is steps 5 and 6, and the task that runs the related tests is step 7. Do not do the steps of a later task early.
- The schema rules of `mreq-apply` hold too: verify the root cause before step 5, and stop after two failed fixes.
- The failing test and its command are how you verified the reproduction: give them where `mreq-apply` records how a task was verified.
- A follow-up goes where `mreq-apply` puts follow-ups.

## Guardrails

These hold with or without `mreq-testguard`:
- Never change a test to match a wrong implementation.
- Never weaken an existing assertion. When the expected behavior changed, follow "When the test is wrong" of `mreq-testguard`; without it, ask the user.
- Keep the test on the bug: no fixture changes and no coverage that the bug does not need.
- Never run git commands that change the working tree, the index or history (stash, checkout, reset, restore, commit) to see the test fail. When the fix is already in the code, revert the fix by editing the file, run the test, then restore it.

## The report

- The test or check that failed before the fix, its command, and the failure it showed.
- The run that passed after the fix, and the related tests you ran.
- When you could not show a failure before the fix: why, and the check you used instead.
- What "The report" of `mreq-testguard` asks for.
