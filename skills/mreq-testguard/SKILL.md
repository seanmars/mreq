---
name: mreq-testguard
description: Rules for any work that runs, writes or changes tests (unit, integration, component, end-to-end, snapshot, CI test steps). Never delete, skip or weaken a test, loosen a CI gate, or bend production code to a test to get to green; only the spec decides whether the code or the test is wrong. Load it before you run a test suite, write or edit a test, fix a failing test or a red CI, update a snapshot, or change code that tests cover, also inside other skills such as mreq-tdd and mreq-apply.
---

# mreq-testguard

A failing test is a signal, not an obstacle. Green must mean that the code does what the spec says. A change made only to turn a test green, while the behavior stays wrong, is forbidden: in the test code and in the production code alike.

This skill writes no `.mreq/` document. It holds in every task: on its own, and inside any other skill.

## Language

Write and reply in the language the agent instruction files (`AGENTS.md`, `CLAUDE.md`, ...) set. When they set none, use the language the user writes in.

## Asking the user

When your agent has a tool that asks the user option questions, ask with it: `AskUserQuestion` in Claude Code, `ask_user_question` in Grok, `ask_question` in Antigravity, `request_user_input` in Codex. Ask up to 4 independent questions at once, or as many as the tool takes, the recommended option first and labelled "(Recommended)". When a question has more options than the tool takes, ask that question in plain text. When the tool returns an error (Codex allows it only in Plan mode), ask in plain text for the rest of this conversation. Without such a tool, ask in plain text as a numbered list, the recommended option first, and wait for the answer.

Ask with options, so the user picks instead of types:
- Give every question 2 to 4 options. Keep each label short (1 to 5 words) and put the detail in its description. Keep each `header` to 12 characters or fewer.
- Never add an "Other" option: these tools add a free-text answer to every question. When an answer may need a value no option holds (a path, a correction), say in the question that the user can type it there.
- Ask for a typed answer only when no option can hold it, such as an error message only the user has seen. When you can guess the answer, offer the guess as an option.
- Never ask the user to type a command that this skill's steps say to run for them.

## The script

The script is `${CLAUDE_SKILL_DIR}/scripts/testguard.py`. `${CLAUDE_SKILL_DIR}` is the directory that holds this SKILL.md. Claude Code fills in its absolute path; other agents may leave the variable as written. Then put the absolute path of this SKILL.md's directory in its place yourself, before the first command or file read that uses it: the directory of the path you loaded this file from (Codex gives it in the skill's `<path>`, Grok in the skill list's `Absolute path`, Antigravity in the skill list). Never run a command or read a path that still holds `${`: the shell reads it as an empty variable, and the command or read fails. An error that names a path starting with `/scripts/` (on Windows also a `scripts` folder at the drive root, or in Git's install folder, such as `C:/Program Files/Git/scripts/`: Git Bash rewrites the path) means the variable was empty: put the path in its place and run the same command again.

Write every path with `/`, never with `\`, on Windows too: a shell can drop a `\`. Run `uv run "${CLAUDE_SKILL_DIR}/scripts/testguard.py" <command>` first, with the script's path always in double quotes. When `uv` fails before the script starts (`uv` is not found, or `uv` prints its own error, for example a cache directory it cannot create or a download a sandbox blocks), run `python` in place of `uv run`; when `python` is not found, run `python3`. On Windows, a `python` or `python3` that prints nothing, or only a Microsoft Store hint, is not found. Once one of them starts the script, run every later script command in this conversation with it, and do not try `uv run` again. An error the script prints is not a reason to switch, and neither is a script path that does not exist (`Failed to spawn`, `can't open file`): fix the path instead. A denied command is not a reason either: follow "When a tool call is denied". In Claude Code, the allow rule for a denied script command is `Bash(uv run *scripts/testguard.py*)` or `PowerShell(uv run *scripts/testguard.py*)` (`python` or `python3` in place of `uv run` when you ran it).

- `check`: reads the git diff of the working tree and the index against `HEAD`, and the untracked files. It prints one finding per change that can turn a test green without making the code right: `test-removed`, `assertion-removed`, `assertion-changed`, `skip-added` (a skip or a focus marker), `retry-added` (a retry or a timeout), `error-swallowed`, `snapshot-changed`, `test-env-check` (production code that checks for the test environment) and `gate-loosened` (a CI file, a test script or a coverage setting that lets a failing test pass the build, or that runs fewer tests). Each finding names `path:line` and the lines, `-` for removed and `+` for added.
- `check --base <rev>`: the same, against `<rev>`. Use it when the work is already committed: give the commit the work started from.

Exit code 1 means findings, not a failed script. Exit code 2 means the script could not read the diff (no git repository, an unknown revision): tell the user what it printed. When the script cannot run, check by hand as "Without the script" gives.

## When a tool call is denied

Run every command on its own: no `cd`, `&&`, `||`, `;`, `|` or `$()`. When any command, Write, or Edit is denied, do not retry it another way: no other shell, no other path, no other form of the command. Show the user each denied command or path exactly as you ran it. In Claude Code, also give the user one allow rule for each, in the message: use the rule this file gives for it; otherwise, for a command, write the tool you ran it in and the exact command, with no `*`, for example `Bash(python -m unittest discover -s tests)`. Never merge two denied commands into one rule, and never suggest a rule broader than these. Other agents write their rules in other forms: give only the command or path. Then stop.

## Without the script

The script runs first. When it cannot run, check the diff by hand, and do not stop the work for it. The script cannot run when:
- neither `uv run`, `python` nor `python3` starts it;
- the `check` command is denied. Give the user the command and its allow rule, as "When a tool call is denied" gives, then go on here: this is the one exception to its "Then stop";
- it exits with code 2.

The check by hand:
1. Run `git status`, then `git diff HEAD`, each on its own. When the work is already committed, run `git diff <rev>` with the commit the work started from. Without git, list the files this work changed.
2. Read each changed line of every test file, test configuration, CI file, test script and snapshot, and each added line of the production code. Hold each one against "Never do these to get to green".
3. Handle each match as a finding in step 2 of "Before you say done".

When a command of the check by hand is denied too, follow "When a tool call is denied", and stop.

In the report, say that the script did not run, why, and that you checked by hand. A check by hand is weaker than the script: you review your own work.

## Who is right

Only the spec decides whether the code or the test is wrong. The spec is the task document, the issue, the requirement, the API contract, the project's docs, or the user. The test's expected value is a claim about the spec, and so is the code's output. Neither one wins because it was there first, and neither one wins because it is easier to change.

## Never do these to get to green

In the test code:
- Delete a test or a test file.
- Skip, disable or focus a test (a focus skips all the others): `.skip`, `.only`, `xit`, `fit`, `test.fixme`, `@pytest.mark.skip`, `@pytest.mark.xfail`, `@unittest.skip`, `@Disabled`, `@Ignore`, `[Fact(Skip = "...")]`, `t.Skip()`, `#[ignore]`.
- Remove an assertion, or comment it out.
- Weaken an assertion: an exact match to a partial one (`toEqual` to `toContain`, `==` to `in`), a value check to an existence check (`toBeTruthy`, `toBeDefined`, `assertIsNotNone`), a wider tolerance, a smaller expected count, a looser regular expression.
- Set the expected value to what the code outputs now, or accept a new snapshot or approved file, before the spec proves the new output right.
- Catch and drop an error in a test: an empty `catch`, `except: pass`, `.catch(() => {})`.
- Mock the unit under test, or mock the dependency whose behavior the test checks.
- Shrink the input until the failing case is gone: fewer rows, a simpler fixture, fewer parameters.
- Add a retry, a flaky marker or a longer timeout to hide a failure you have not explained.

In the production code:
- Check for the test environment: `NODE_ENV === 'test'`, `PYTEST_CURRENT_TEST`, `'pytest' in sys.modules`, `IsEnvironment("Test")`, `testing.Testing()`, an `IS_TEST` flag.
- Return a fixed value for the inputs the tests use, or treat those inputs as a special case.
- Delete or bypass the failing code path, so that the behavior is gone instead of fixed.
- Catch an error and return a default, when the spec says the error must reach the caller.
- Clamp a value into the range the test expects, or throw away the state that makes it fail.

A guard is a fix only when the state it handles is one the spec allows. When the state should never exist, a guard hides the bug: find what made the state, and fix that.

In the build:
- Turn off a test job, or remove the step that runs the tests.
- Let a failing check pass: `continue-on-error: true`, `allow_failure: true`, `|| true`, `set +e`, `--passWithNoTests`.
- Lower a coverage limit (`fail_under`, `coverageThreshold`), or leave a test out of the run.

## Failures that were there before

Before your first change, run the tests the work touches, and note each test that fails. That list is the baseline.

- A test in the baseline is not yours to make green, unless the task is to fix it. Leave it as it is: do not skip, change or delete it. Name it in the report as a failure that was there before.
- A test that passed in the baseline and fails now is yours: go to "When a test fails".
- When the work started before this skill was loaded, and you can no longer run the tests on the code as it was, say so in the report. Name each failure you cannot place.

## A new test

A new test that has never failed proves nothing.

1. Derive the expected value from the spec. Never compute it with the code under test, and never assert only on data the test built itself.
2. Prove that the test catches the bug. Before the fix, run it and see it fail for the reason it names. When the fix or the feature is already in the code, break the behavior on purpose by editing the code (a wrong value, a skipped effect), run the test, see it fail, then restore the code.
3. When you cannot run the test against broken code (it needs a service or data you do not have), say so in the report.

## Allowed changes to a test

- A test you wrote in this task, and that no earlier commit holds: correct it to the spec, never to the code's output. Then do step 2 of "A new test" again.
- A change the task asks for (a rename, a moved module, a new signature): change the test's calls, imports and setup to follow it. Keep every expected value.
- Any other change to an existing test: only after the user picks **Change the test** in "When the test is wrong".

## When a test fails

1. Run the failing test alone. Read the whole failure: the assertion, the expected and actual values, and the stack.
2. Find what the spec says about that behavior. Quote it, with where it is.
3. Decide with that evidence:
   - **The code is wrong**: fix the code. Fix the cause, not the symptom. Change no test.
   - **The test is wrong** (the spec changed, or the test never matched it): go to "When the test is wrong".
   - **The test is flaky**: prove it first. Run it several times with no change, and show the passes and the failures. Then find the source (time, order, shared state, network, randomness) and fix that. A retry or a longer timeout needs the user's yes, as a change to the test.
   - **You cannot tell**: ask the user, as "When the test is wrong" gives. Change nothing before the answer.
4. Run the test again, then the related tests.

## When the test is wrong

You are the one who wants green, so you are not the one who decides that a test is wrong. Never change an existing test on your own reading. Ask one question (see "Asking the user"). Put in it:
- the test, as `path:line`;
- the old assertion and the new one, word for word;
- the spec that proves the new one right, quoted, with where it is.

When you claim that the test checks an implementation detail, prove it with two edits in your head, and give both answers in the question. Break the behavior (a wrong value, a skipped or doubled effect): a good test fails. Change only the internals, and keep every result a caller can observe: a good test still passes. A test that fails the first edit is weak, and one that fails the second is tied to the implementation.

Give these options: **Fix the code** (keep the test, and make the code pass it), **Change the test** (exactly as shown, and nothing more), **Stop** (change nothing, and report the red test). Recommend the option the spec supports.

A pick of **Change the test** allows that one change, and no other.

## Before you say done

1. Run `check` after the last change (see "The script"). When the work is already committed, run `check --base <rev>` with the commit the work started from. When the script cannot run, check by hand as "Without the script" gives.
2. Handle each finding:
   - It breaks a rule of "Never do these to get to green": undo it. Then go back to "When a test fails".
   - It is right: keep it, and give its reason in the report, in one line. Write the finding, then the reason, for example: `assertion-changed tests/cart.test.ts:42: the user picked Change the test; docs/pricing.md:18 says a total rounds to 2 places`.
3. Run `check` again after an undo.

A finding with no reason means the work is not done. The script only matches patterns. It misses some ways to cheat, so no finding proves nothing: the rules above hold for what it misses.

## The report

Every report names:
- each baseline failure from "Failures that were there before", apart from the failures this work caused;
- for each new test, how you saw it fail;
- each finding of `check` that you kept, with its reason.

When you cannot reach green honestly, stop and report it. A red test with a true reason is worth more than a green test that lies. Also report:
- each test that still fails, as `path:line`, with its failure message;
- what you found about the cause, and what you tried;
- what you need: a decision, information, or access.

Never say "all tests pass" when a test was skipped, removed or not run. Name those tests, and say why.

## Excuses

Each of these thoughts means that you are about to break a rule. Stop, and go back to "When a test fails".

| Thought | Fact |
|---|---|
| "This test is flaky anyway." | Prove it: run it several times with no change. A failure you have not explained is a real failure. |
| "The assertion is too strict." | The spec sets how strict it is. Whether it passes does not. |
| "The expected value is clearly out of date." | Then the spec says so: quote it, and ask. |
| "I'll skip it now and fix it later." | Later does not come. Report it red. |
| "It is only test code." | A weaker test is a missing guard on the product. |
| "The user wants a green CI." | The user wants working code. Green on wrong code is a false report. |
| "Updating the snapshot is the normal workflow." | Only after you read its diff, and the spec proves the new output right. |
| "I have tried three times, and this unblocks the work." | Three failures are a reason to report, not to cheat. |
| "The test checks an implementation detail." | Prove it with the two edits in "When the test is wrong", then ask. Do not change it yourself. |
| "This test failed before my change too." | Then it is in the baseline: report it. Do not skip it. |
| "My new test passes, so the fix works." | A test that has never failed proves nothing. Break the behavior, and see it fail. |
| "The CI step is flaky, so it should not block the build." | Fix the flaky test. A check that cannot fail guards nothing. |
