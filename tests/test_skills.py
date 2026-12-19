"""The SKILL.md files repeat some text on purpose, so each skill works alone. These tests keep the copies the same.

test_sync.py does the same for the files tools/sync.py copies from shared/.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
# The skills that run a script, and the script each one runs.
SCRIPTS = {
    "define": "mreq.py",
    "grill": "mreq.py",
    "apply": "mreq.py",
    "close": "mreq.py",
    "setting": "mreq.py",
    "how": "page.py",
    "graph": "page.py",
    "testguard": "testguard.py",
}
SHARED_SECTIONS = ("## Asking the user", "## When a tool call is denied")
# mreq-setting asks the user nothing, so it holds no "## Asking the user".
ASKS_NOTHING = ("setting",)
RUN_RULE = "Write every path with `/`, never with `\\`, on Windows too"
# The skills that start another mreq skill, and the section that says how in every agent.
HANDOFF_SKILLS = ("define", "grill", "apply", "close")
HANDOFF_SECTION = "## Running another mreq skill"
# Only the user starts these. Each agent marks that its own way.
USER_ONLY = ("define", "close", "how", "graph", "pro", "terms", "govern", "setting", "deepdefine", "tdd")
# The skills mreq-deepdefine runs in a row, in this order.
CHAIN = ("terms", "pro", "define")
# The briefs the two subagents of mreq-apply's orchestrate mode read.
BRIEFS = ("IMPLEMENTER.md", "VERIFIER.md")
# A subagent reads only its brief, so the implementer's brief repeats these rules of mreq-apply word for word.
IMPLEMENTER_RULES = (
    "Never delete, skip, or weaken a test to get to green. Fix the code.",
    "To prove a test catches the bug, revert the fix by editing the file, run the test, then restore it.",
    "Write scratch files for a check inside the project, never outside it (no `/tmp`, no `$TEMP`). When the document names a scratch file, use that name.",
    "Prove it works by running something: a test, the repro, or a command that would fail if you were wrong. Reading the code is not proof. When nothing you can run reaches the behavior, say so in the report.",
    "- **`feature`**: build only what `## Scope` puts in. Add no flexibility for later.",
    "Fix the cause, not the symptom; when a shared function causes it, fix that function and check its other callers.",
    "pin the behavior first (the `## Behavior Pin` test or command) and keep it green after every step. Change no behavior.",
    "- **`task`**: do the task as `## Goal` describes it.",
)

# mreq-close audits a whole document and the verifier one phase of it, under these same rules.
AUDIT_RULES = (
    "this is an audit, not a search.",
    "does the code do it? Answer done, partly done, done differently, or missing, with `path:line`.",
    "Behavior the code adds that the document did not mention (an input it accepts, an output, an error text), without contradicting it, goes",
    "How the code is built (a helper function, a name, one more test case) does not go there.",
    "add no `uv run`, and use no `python -c` in its place.",
    "keep it off the project's real data: point it at a new path the command accepts (for example a `--file` option)",
    "That new path is the only change you make to a command. Give a path inside the project, never outside it (no `/tmp`, no `$TEMP`). After the check, remove what it wrote there, with one command: the file was not there before, so this is no edit of the project.",
    "check that needs a state the project is not in now",
    "build no copy of that state",
    "the document's line, what the code does, and its `path:line` or the failing command",
)


def skill_text(name: str) -> str:
    return (SKILLS_DIR / f"mreq-{name}" / "SKILL.md").read_text(encoding="utf-8")


def brief_text(name: str) -> str:
    return (SKILLS_DIR / "mreq-apply" / name).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """The lines from a "## " or "### " heading up to the next heading of its level or above."""
    level = len(heading) - len(heading.lstrip("#"))
    for part in re.split(rf"(?m)^(?=#{{2,{level}}} )", text):
        if part.split("\n", 1)[0] == heading:
            return part.strip()
    return ""


def orchestrate_mode() -> str:
    return section(skill_text("apply"), "## Orchestrate mode")


def orchestrator_loop() -> str:
    return brief_text("ORCHESTRATOR.md")


class SkillTextTest(unittest.TestCase):
    def test_shared_sections_are_word_for_word_the_same(self):
        for heading in SHARED_SECTIONS:
            names = [name for name in SCRIPTS if not (heading == "## Asking the user" and name in ASKS_NOTHING)]
            copies = {name: section(skill_text(name), heading) for name in names}
            self.assertTrue(copies["define"], heading)
            for name, copy in copies.items():
                self.assertEqual(copy, copies["define"], f"{heading} in mreq-{name} differs from mreq-define")

    def test_each_skill_runs_its_script_by_the_quoted_skill_directory(self):
        for name, script in SCRIPTS.items():
            text = section(skill_text(name), "## The script")
            self.assertIn(f'uv run "${{CLAUDE_SKILL_DIR}}/scripts/{script}"', text, name)
            self.assertIn(RUN_RULE, text, name)
            self.assertTrue((SKILLS_DIR / f"mreq-{name}" / "scripts" / script).is_file(), name)

    def test_the_script_boilerplate_is_word_for_word_the_same(self):
        # Only the script's name and its commands differ from skill to skill.
        blocks = (
            r"`\$\{CLAUDE_SKILL_DIR\}` is the directory that holds this SKILL\.md\..*?run the same command again\.",
            r"When `uv` fails before the script starts.*?follow \"When a tool call is denied\"\.",
        )
        for pattern in blocks:
            copies = {name: re.search(pattern, section(skill_text(name), "## The script"), re.DOTALL).group(0) for name in SCRIPTS}
            for name, copy in copies.items():
                self.assertEqual(copy, copies["define"], f"mreq-{name}")

    def test_the_language_rule_is_word_for_word_the_same(self):
        # These three work on a document, so they also take the language from it.
        copies = {name: section(skill_text(name), "## Language") for name in ("apply", "grill", "close")}
        self.assertTrue(copies["apply"])
        for name, copy in copies.items():
            self.assertEqual(copy, copies["apply"], f"mreq-{name}")
        rule = "Write and reply in the language the agent instruction files (`AGENTS.md`, `CLAUDE.md`, ...) set. When they set none, use the language the user writes in."
        for name in ("apply", "grill", "close", "define", "how", "graph", "govern", "tdd", "testguard"):
            self.assertIn(rule, section(skill_text(name), "## Language"), name)

    def test_mreq_govern_keeps_the_shared_sections(self):
        # mreq-govern runs no script, so SCRIPTS leaves it out; it still asks and meets denied calls the same way.
        for heading in SHARED_SECTIONS:
            self.assertEqual(section(skill_text("govern"), heading), section(skill_text("define"), heading), heading)

    def test_the_goal_of_mreq_govern_matches_its_steps(self):
        # The user copies this command; each thing it checks must be something a step of the skill does.
        text = skill_text("govern")
        goal = re.search(r"(?m)^/goal (.+)$", section(text, "## Running under /goal")).group(1)
        record = section(text, "## The record")
        for name in re.findall(r"docs/architecture/([A-Z_]+\.md)", goal) + ["PROGRESS.md"]:
            self.assertIn(f"`{name}`", record, name)
        stop = section(text, "## Steps")
        self.assertIn("Move each task that is not `done` to `PENDING_DECISIONS.md`", stop)
        self.assertIn("the full test suite with the commands in `BASELINE.md`, after the last change. Show the output.", stop)
        # A baseline with a failing test, or a project with no lint, must not make the goal impossible.
        self.assertIn("shows no failure that BASELINE.md does not list", goal)
        self.assertIn("with no failure that `BASELINE.md` does not list", section(text, "## Hard constraints"))
        self.assertIn("write each failure in `BASELINE.md`", stop)

    def test_mreq_govern_works_where_step_1_put_it(self):
        text = skill_text("govern")
        # Step 1 offers a branch in this checkout, so the constraint must not forbid it.
        self.assertIn("in an isolated git worktree unless the user picked **This checkout** in step 1", section(text, "## Hard constraints"))
        steps = section(text, "## Steps")
        # EnterWorktree makes its own branch inside the repository; only its path parameter enters a worktree git made.
        self.assertIn("run `git worktree add <path> -b refactor/architecture-governance`", steps)
        self.assertIn("call `EnterWorktree` with that `path`, never with `name`", steps)
        # PROGRESS.md comes only after the first batch, so the branch says that a run resumes.
        self.assertIn("**The current branch is `refactor/architecture-governance`**: this run resumes earlier work.", steps)
        self.assertIn("Never create the branch again.", steps)

    def test_the_run_rule_is_stated_once_in_each_skill(self):
        # The section on denied calls holds it; a second copy in "The script" only drifts.
        for name in SCRIPTS:
            self.assertEqual(skill_text(name).count("command on its own: no `cd`"), 1, name)

    def test_no_skill_file_shows_a_windows_path(self):
        for path in SKILLS_DIR.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\b[A-Za-z]:\\|\\[\w.-]+\\", text), path.as_posix())

    def test_the_grill_method_is_written_once(self):
        # GRILL.md holds the four quadrants; the SKILL.md of each skill that grills points to it and repeats none of it.
        shared = (ROOT / "shared" / "GRILL.md").read_text(encoding="utf-8")
        self.assertIn("**Unknown unknowns**", shared)
        for name in ("grill", "define"):
            text = skill_text(name)
            self.assertIn("Read `${CLAUDE_SKILL_DIR}/GRILL.md` and follow it.", text, name)
            self.assertNotIn("**Unknown unknowns**", text, name)

    def test_the_handoff_section_is_word_for_word_the_same(self):
        copies = {name: section(skill_text(name), HANDOFF_SECTION) for name in HANDOFF_SKILLS}
        self.assertTrue(copies["define"])
        for name, copy in copies.items():
            self.assertEqual(copy, copies["define"], f"{HANDOFF_SECTION} in mreq-{name} differs from mreq-define")
            # Agents without a skill tool can only read the file; only a denied call forbids that.
            self.assertNotIn("Never read another skill's SKILL.md", skill_text(name), name)

    def test_the_path_of_another_skill_is_written_once(self):
        # The handoff section holds the one path rule; a step names the other skill and repeats no path.
        for name in HANDOFF_SKILLS:
            text = skill_text(name)
            rule = section(text, HANDOFF_SECTION)
            self.assertIn("that skill's file is `${CLAUDE_SKILL_DIR}/../<name>/SKILL.md`", rule, name)
            self.assertIn("the skill-directory variable means that skill's directory, not this one", rule, name)
            # Stopping is the default; a step that goes on instead says so itself.
            self.assertIn("and stop, unless the step gives another action for this case.", rule, name)
            self.assertNotIn("../", text.replace(rule, ""), name)

    def test_a_skill_directory_left_as_written_is_never_run(self):
        # Only Claude Code fills in ${CLAUDE_SKILL_DIR}; elsewhere the shell reads it as empty.
        for name in SCRIPTS:
            text = section(skill_text(name), "## The script")
            self.assertIn("Never run a command or read a path that still holds `${`", text, name)
            # The error names another path in each shell: PowerShell keeps `/scripts/` or adds the drive, Git Bash adds its install folder.
            self.assertIn("or in Git's install folder, such as `C:/Program Files/Git/scripts/`: Git Bash rewrites the path", text, name)
            # An empty variable makes uv fail too; switching to python would only repeat the bad path.
            self.assertIn("neither is a script path that does not exist", text, name)

    def test_reference_files_are_named_by_the_skill_directory(self):
        # A bare file name leaves the agent to guess the start; it often takes the project root.
        for path in SKILLS_DIR.rglob("*.md"):
            self.assertNotIn("from this skill's directory", path.read_text(encoding="utf-8"), path.as_posix())
        references = (("define", "GRILL.md"), ("grill", "GRILL.md"), ("how", "MERMAID.md"), ("graph", "MERMAID.md"), ("apply", "ORCHESTRATOR.md"), ("apply", "DESIGN.md"))
        for name, reference in references:
            self.assertIn(f"`${{CLAUDE_SKILL_DIR}}/{reference}`", skill_text(name), name)
            self.assertTrue((SKILLS_DIR / f"mreq-{name}" / reference).is_file(), name)

    def test_a_skill_uses_only_the_files_in_its_own_directory(self):
        # A path that leaves the skill directory makes the skill need another one.
        # Only a handoff may: it reads the SKILL.md of the skill it starts.
        for path in SKILLS_DIR.rglob("*.md"):
            for target in re.findall(r"\.\./([^\s`\"')]*)", path.read_text(encoding="utf-8")):
                self.assertRegex(target, r"^(mreq-[a-z]+|<name>)/SKILL\.md$", path.as_posix())
        self.assertFalse((SKILLS_DIR / "mreq-shared").exists())

    def test_the_user_only_guard_takes_every_agents_invocation(self):
        for name in ("define", "close", "how", "graph", "govern", "setting", "deepdefine", "tdd"):
            text = skill_text(name)
            self.assertIn(f"typed `/mreq-{name}` (any prefix counts), or asked for it by name", text, name)
            self.assertNotIn("Run only when the user typed", text, name)

    def test_codex_keeps_the_user_only_skills_from_the_model(self):
        # Codex ignores disable-model-invocation; agents/openai.yaml is its switch.
        for skill in sorted(SKILLS_DIR.iterdir()):
            front = (skill / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
            user_only = "disable-model-invocation: true" in front
            self.assertEqual(user_only, skill.name.removeprefix("mreq-") in USER_ONLY, skill.name)
            yaml = skill / "agents" / "openai.yaml"
            hidden = yaml.is_file() and "allow_implicit_invocation: false" in yaml.read_text(encoding="utf-8")
            self.assertEqual(hidden, user_only, skill.name)

    def test_a_prompt_handoff_is_written_at_both_ends(self):
        # The earlier skill names the command to type next; the later one says what it takes from that reply.
        for earlier, later in (("terms", "pro"), ("terms", "define"), ("pro", "define")):
            self.assertIn(f"`/mreq-{later}` with no", skill_text(earlier), earlier)
            self.assertIn(f"reply from mreq-{earlier}", skill_text(later), later)

    def test_mreq_deepdefine_runs_the_chain_from_the_files_of_its_skills(self):
        # The three skills are user-only, so no skill tool starts them: mreq-deepdefine can only read their files.
        text = skill_text("deepdefine")
        files = [f"`${{CLAUDE_SKILL_DIR}}/../mreq-{name}/SKILL.md`" for name in CHAIN]
        for name, file in zip(CHAIN, files):
            self.assertIn(file, text, name)
            self.assertTrue((SKILLS_DIR / f"mreq-{name}" / "SKILL.md").is_file(), name)
        self.assertEqual(sorted(files, key=text.index), files)
        stages = section(text, "## Stages")
        self.assertEqual(re.findall(r"Follow `mreq-([a-z]+)`", stages), list(CHAIN))
        self.assertIn("never start one of them with a skill tool", text)
        self.assertIn("Never read a path that still holds `${`", text)
        # Each stage takes the reply of the one before it, by the handoff the three skills already have.
        self.assertIn("Follow `mreq-pro` with no prompt", stages)
        self.assertIn("with no request", stages)
        # mreq-define takes only the latest reply; in one run it has both, and the terms reply must not be lost.
        self.assertIn('both lists of its section "A request from mreq-pro or mreq-terms" hold', stages)
        self.assertTrue(section(skill_text("define"), "## A request from mreq-pro or mreq-terms"))
        # mreq-define stops an agent that reads its file on its own, so it names the one skill that may send it there.
        self.assertIn("`mreq-deepdefine` may also send you here: the user invoked that skill.", skill_text("define"))
        self.assertIn("Never stop between two stages", section(text, "## Rules"))

    def test_the_orchestrator_loop_is_written_once(self):
        # A loop in SKILL.md costs its tokens in every run of the skill, also with the mode off.
        mode = orchestrate_mode()
        self.assertIn("read that file in full before you spawn the first subagent", mode)
        self.assertIn("read it again when you take a phase and the loop is no longer in your context", mode)
        self.assertNotIn("**Act on the verdict.**", skill_text("apply"))
        self.assertIn("**Act on the verdict.**", orchestrator_loop())

    def test_the_orchestrate_briefs_are_read_by_an_absolute_path(self):
        loop = orchestrator_loop()
        for brief in BRIEFS:
            self.assertIn(f"`{brief}` (next to this file), written as an absolute path", loop, brief)
        self.assertNotIn("${", loop)
        self.assertIn('argument-hint: "[<path>] [--orch|--no-orch]"', skill_text("apply"))

    def test_the_implementer_brief_keeps_the_rules_it_copies(self):
        implementer = brief_text("IMPLEMENTER.md")
        for rule in IMPLEMENTER_RULES:
            self.assertIn(rule, skill_text("apply"), rule)
            self.assertIn(rule, implementer, rule)

    def test_the_design_rules_of_mreq_apply_are_written_once(self):
        # DESIGN.md holds them. The orchestrator writes no code, so it never reads the file and never pays for it.
        design, apply, implementer = brief_text("DESIGN.md"), skill_text("apply"), brief_text("IMPLEMENTER.md")
        for rule in ("**Don't overdesign.**", "**Don't reinvent the wheel.**"):
            self.assertIn(rule, design, rule)
            self.assertNotIn(rule, apply, rule)
            self.assertNotIn(rule, implementer, rule)
        self.assertIn("Follow the design rules in `${CLAUDE_SKILL_DIR}/DESIGN.md` and the schema rules below.", section(apply, "## Steps"))
        # Nothing fills in ${CLAUDE_SKILL_DIR} in a brief, so the brief names the file by its own path.
        self.assertIn("Before the first task, read `DESIGN.md`. It is next to this brief", section(implementer, "## Steps"))
        self.assertNotIn("${", implementer)
        # The second rule sends a new dependency to this case, in whichever file sent the reader.
        self.assertIn("A task needs work outside the document's goal or scope", section(apply, "## When to stop and ask"))
        self.assertIn("A task needs work outside the document's goal or scope", section(implementer, "## When to stop"))

    def test_the_verifier_and_mreq_close_audit_by_the_same_rules(self):
        # A phase the verifier passed must not fail in mreq-close because one of the two got a newer rule.
        verifier = brief_text("VERIFIER.md")
        for rule in AUDIT_RULES:
            self.assertIn(rule, skill_text("close"), rule)
            self.assertIn(rule, verifier, rule)

    def test_mreq_close_reports_a_check_it_cannot_run(self):
        # A pin's first run or a reproduction before the fix cannot run after the work, and a denied command is another case.
        close = skill_text("close")
        self.assertIn("it goes to **Checks that cannot run now** in step 4", close)
        self.assertIn("**Checks that cannot run now** (step 3 left out a check that needs the code as it was before a change): this alone asks nothing.", close)
        self.assertIn("- Each check that cannot run now, and why.", close)
        self.assertIn("The removal of a file a check left is no check: when it is denied, only name the file in the report.", close)
        self.assertIn("Leave out an item that `## Open` already names", close)

    def test_only_the_orchestrator_writes_the_document(self):
        # Two writers of one document lose each other's edits: update rewrites the whole file.
        self.assertIn("only you write the document", orchestrate_mode())
        self.assertIn("Never edit the document", brief_text("IMPLEMENTER.md"))
        self.assertIn("not the source code, not the document", brief_text("VERIFIER.md"))

    def test_the_verifier_is_not_told_what_the_implementer_concluded(self):
        loop = orchestrator_loop()
        self.assertIn("Give it nothing else from the implementer's report", loop)
        # The file list is the one part of that report the verifier gets, so a line holds a path and the kind of change only.
        self.assertIn("(each path with `created`, `changed` or `deleted`, and no other word from a line)", loop)
        implementer = brief_text("IMPLEMENTER.md")
        self.assertIn("its path, then `created`, `changed` or `deleted`, and nothing else", implementer)
        self.assertIn("A file you changed for a check and then restored is not in this list", implementer)

    def test_orchestrate_mode_needs_a_request_not_only_the_word(self):
        # The mode costs more tokens, so a document about an orchestrator must not turn it on.
        mode = orchestrate_mode()
        self.assertIn("The mode is on when the input holds `--orch`, or when the user asks for this mode", mode)
        self.assertIn("The word alone does not turn it on", mode)
        self.assertIn("When you cannot tell, the user did not ask.", mode)
        self.assertIn("Without `--orch`, a request from the user, and that line, the mode is off.", mode)

    def test_the_orch_setting_is_read_from_the_progress_line(self):
        # The script prints the line and mreq-apply acts on it: the two must name the same words.
        line = "Orchestrate: on"
        self.assertIn(f'out.append("{line}")', (ROOT / "shared" / "scripts" / "mreq.py").read_text(encoding="utf-8"))
        apply, mode = skill_text("apply"), orchestrate_mode()
        self.assertIn(f"A line `{line}` after them", section(apply, "## The script"))
        self.assertIn(f"The mode is also on when `progress` prints the line `{line}`", mode)
        # A second read of the file costs a tool call, and an agent may read it another way than the script does.
        self.assertIn("never read the settings file yourself", mode)
        self.assertIn("`/mreq-setting orch --on`", mode)

    def test_one_run_can_leave_the_orch_setting_out(self):
        # With the setting on, a small document would otherwise need two more commands to work without subagents.
        mode = orchestrate_mode()
        self.assertIn("`--no-orch` in the input, or the user asking in this conversation to work without the mode, turns it off for this run", mode)
        self.assertIn("it wins over the setting and over `--orch`", mode)
        self.assertIn("when the line is there and the mode is off for this run, say that", mode)
        setting = skill_text("setting")
        self.assertIn("`--no-orch` in its input turns the mode off for one run", setting)
        self.assertIn('argument-hint: "orch [--on|--off]"', setting)

    def test_only_the_script_writes_the_settings(self):
        setting = skill_text("setting")
        self.assertIn("Never read or edit the settings file yourself: the script is its only writer.", setting)
        # The script writes the line, so the skill must not tell the user the file is committed.
        self.assertIn("the script keeps the file out of git with `.mreq/.gitignore`", setting)
        self.assertIn('IGNORE_FILE = ".gitignore"', (ROOT / "shared" / "scripts" / "mreq.py").read_text(encoding="utf-8"))
        for command in ("`setting orch`", "`setting orch --on`, `setting orch --off`"):
            self.assertIn(f"- {command}:", section(setting, "## The script"), command)

    def test_every_skill_that_writes_tasks_names_the_phase_heading(self):
        # mreq-define writes the headings; mreq-grill and mreq-apply must keep them when they add tasks.
        self.assertIn("`### <phase name>` heading in `## Tasks`", skill_text("define"))
        for name in ("grill", "apply"):
            self.assertIn("`### ` heading in `## Tasks`", skill_text(name), name)

    def test_tasks_proved_before_the_code_changes_are_a_phase_of_their_own(self):
        # A verifier comes after the whole phase: it can run a pin or a reproduction against the unchanged code only when no task that changes the code shares the phase.
        define, grill, phases = skill_text("define"), skill_text("grill"), section(orchestrator_loop(), "## Phases")
        self.assertIn("Under the first one go only the tasks that are proved against the code before it changes", define)
        self.assertIn("the first phase holds only the tasks proved against the code before it changes", grill)
        self.assertIn("Some tasks prove a fact about the code as it is before the work changes it", phases)
        self.assertIn("split that phase in two", phases)
        for schema, first, text in (("refactor", ["1"], "the pin task"), ("issue", ["1", "2"], "the tasks that reproduce the bug and confirm its root cause")):
            for copy in (define, grill, phases):
                self.assertIn(text, copy, schema)
            template = (SKILLS_DIR / "mreq-define" / "templates" / f"{schema}.md").read_text(encoding="utf-8")
            template_phases = re.split(r"(?m)^### .*\n", section(template, "## Tasks"))[1:]
            self.assertEqual(len(template_phases), 2, schema)
            self.assertEqual(re.findall(r"(?m)^- \[ \] (\d+)\.", template_phases[0]), first, schema)

    def test_the_verifier_can_read_the_root_cause_it_checks(self):
        # Only the orchestrator writes the document. A cause written after the verdict leaves the verifier with "Not verified yet".
        loop = section(orchestrator_loop(), "## The loop")
        self.assertIn("write the implementer's **Root cause** into `## Root Cause` when the section does not hold that cause yet", loop)
        self.assertLess(loop.index("**Root cause** into `## Root Cause`"), loop.index("3. **Verify.**"))
        verifier = brief_text("VERIFIER.md")
        self.assertIn("A `## Root Cause` that still says `Not verified yet` is a finding.", verifier)
        self.assertIn("In a phase that comes before the fix, it must show the Actual behavior", verifier)
        # A phase of mreq-close findings comes after the fix phase and holds no fix itself.
        self.assertIn("In the phase that holds the fix, and in every phase after it, the Repro must show the Expected behavior.", verifier)
        self.assertIn("(a Repro before the fix must show the bug)", section(verifier, "### Verdict"))
        self.assertIn("when `## Root Cause` already holds a verified cause, start from it", brief_text("IMPLEMENTER.md"))

    def test_a_check_that_did_not_run_names_its_reason(self):
        # Only a denied command is solved by an allow rule. A check the verifier's rules keep it from needs the user's choice.
        verifier = brief_text("VERIFIER.md")
        report = section(verifier, "### Not run")
        loop = orchestrator_loop()
        for reason in ("denied", "cannot reproduce", "no safe path"):
            self.assertIn(f"under **Not run** as `{reason}`", verifier, reason)
            self.assertIn(f"`{reason}` (", report, reason)
        self.assertIn("Any item is `denied`: it is the denied-command case of \"When to stop and ask\"", loop)
        self.assertIn("Otherwise (`cannot reproduce`, `no safe path`)", loop)
        self.assertIn("add nothing to a verifier's prompt", loop)
        self.assertIn('**Work it here** (see "Work it here"), **Accept by reading**', loop)

    def test_what_the_verifier_found_unasked_reaches_the_document(self):
        # Only the orchestrator reads the verifier's report: what it does not write down, the user never learns.
        loop = orchestrator_loop()
        self.assertIn("Write each item under the verifier's **Not asked for** into `## Open` as `- Follow-up: <what>`, and say in it that the document did not ask for it", loop)
        self.assertIn("Write no item that `## Open` already holds.", loop)
        # Each item costs the user a decision, so how the code is built stays out.
        verifier = brief_text("VERIFIER.md")
        self.assertIn("Behavior the code adds that the document did not mention", verifier)
        self.assertIn("How the code is built (a helper function, a name, one more test case) does not go there.", verifier)
        self.assertIn("Each behavior the code adds that the document never asked for", section(verifier, "### Not asked for"))

    def test_the_briefs_say_where_commands_start(self):
        # A subagent that is not sure of its directory puts a path in front of its first command, and no allow rule matches that.
        run_rule = "- Run every command on its own: no `cd`, `&&`, `||`, `;`, `|` or `$()`."
        self.assertIn(run_rule.removeprefix("- "), section(skill_text("apply"), "## When a tool call is denied"))
        rules = [next(line for line in brief_text(brief).splitlines() if line.startswith(run_rule)) for brief in BRIEFS]
        self.assertEqual(*rules)
        self.assertIn("Your commands already start in the project root, the directory that holds `.mreq/`", rules[0])
        self.assertIn("put nothing between `git` and its subcommand (no `-C <path>`, no `-c <setting>`)", rules[0])
        self.assertIn("The user allows a command by its first words", rules[0])
        for brief in BRIEFS:
            self.assertIn("no `-C`, no `-c`, no `cd` in front", brief_text(brief), brief)

    def test_a_file_a_check_left_does_not_fail_the_phase(self):
        # A removal proves nothing about the work: when it is denied, every check may still have passed.
        verifier = brief_text("VERIFIER.md")
        self.assertIn("After the check, remove what it wrote there, with one command", verifier)
        self.assertIn("Give a path inside the project, never outside it", verifier)
        self.assertIn("the removal of a file a check left goes under **Left behind**", verifier)
        self.assertIn("**Left behind** does not change the verdict", verifier)
        self.assertIn("### Left behind\n", verifier)
        implementer = brief_text("IMPLEMENTER.md")
        self.assertIn("The removal of a scratch file is the one exception", implementer)
        self.assertIn("name the file under **Left behind** and go on", implementer)
        self.assertIn("A command or an edit is denied, except the removal of a scratch file", implementer)
        loop = orchestrator_loop()
        self.assertIn("each file under **Left behind**, in either report, as `- Follow-up: remove <path>`", loop)
        self.assertIn("A file left behind is no finding and no reason to stop.", loop)

    def test_what_a_report_found_is_written_before_the_orchestrator_acts(self):
        # A new implementer gets only the findings, and a stop ends the run: what is not in the document by then is lost.
        leaves = section(orchestrator_loop(), "## What a report leaves in the document")
        self.assertIn("As soon as you read a report, and before you act on it", leaves)
        self.assertIn("each of the implementer's **Follow-ups**, as `- Follow-up: <what>`", leaves)
        loop = section(orchestrator_loop(), "## The loop")
        for step in ("2. **Act on its report.**", "4. **Act on the verdict.**"):
            self.assertIn(f'{step} First do as "What a report leaves in the document" gives.', loop, step)

    def test_working_a_phase_here_lifts_the_rule_against_editing(self):
        # The loop offers the answer, so the rule that forbids its work must name it.
        self.assertIn("The one exception is a phase the user tells you to work yourself (**Work it here** in that file).", orchestrate_mode())
        here = section(orchestrator_loop(), "## Work it here")
        self.assertIn("For this phase the rule against reading and editing source code does not apply.", here)
        self.assertIn("Do what step 2 left out", here)
        self.assertIn("A task the implementer reported done is not proved.", here)

    def test_done_needs_a_test_run_after_the_last_change(self):
        # A verifier's run proves the code it saw. A phase worked or accepted later is not in that proof.
        finish = section(orchestrator_loop(), "## Step 5 in this mode")
        self.assertIn("counts when it passed and no code changed after it", finish)
        self.assertIn("You worked a phase yourself after that run: run the related tests as step 5 gives.", finish)
        self.assertIn("the check that did not run is the test command: the tests have not passed. Do not set `done`.", finish)
        self.assertIn("does not keep the document from `done`", finish)

    def test_a_project_with_no_test_command_can_reach_done(self):
        # A document for docs or settings often has no test: "tests that did not run have not passed" must not hold it open.
        finish = "each task's own check is the proof"
        self.assertIn(f"When none of them gives a test command, {finish}: set `done`", section(skill_text("apply"), "## Steps"))
        self.assertIn("No verifier found a test command", section(orchestrator_loop(), "## Step 5 in this mode"))
        self.assertIn("When none of them gives one, say so under **Commands**", brief_text("IMPLEMENTER.md"))
        self.assertIn("When none of them gives one, say so under **Commands**", brief_text("VERIFIER.md"))
        self.assertIn("**No test command found**", skill_text("close"))

    def test_changes_made_before_the_work_are_not_the_work(self):
        # The user's own uncommitted changes must not read as a session that stopped mid-task, or cost every verifier a full read.
        apply = skill_text("apply")
        self.assertIn("write them into `## Handoff` as one line: `Baseline: <path>, ...`", section(apply, "## Steps"))
        self.assertIn("for the `Baseline:` line", orchestrate_mode())
        for text in (apply, brief_text("IMPLEMENTER.md")):
            self.assertIn("in a file no `Baseline:` line names, means", text)
        self.assertIn("A file that only a `Baseline:` line of `## Handoff` names was changed before this work started", brief_text("VERIFIER.md"))

    def test_the_page_skills_may_read_the_history(self):
        # An explorer reports what is historically motivated: it needs git log, and the skill that sends it must allow the same.
        rule = "Read-only git commands (`log`, `blame`, `show`) are fine."
        for name in ("how", "define"):
            self.assertIn(rule, (SKILLS_DIR / f"mreq-{name}" / "EXPLORER.md").read_text(encoding="utf-8"), name)
        for name in ("how", "graph"):
            self.assertIn("Run no command that writes a file or executes the project's code, other than `page.py`", skill_text(name), name)
            self.assertIn("read-only git commands (`log`, `blame`, `show`) are fine", skill_text(name), name)

    def test_a_bug_fix_loads_mreq_tdd_and_mreq_tdd_loads_the_test_rules(self):
        # mreq-apply reads mreq-tdd for a bug fix; mreq-tdd brings mreq-testguard, so mreq-apply names only the first.
        steps = section(skill_text("apply"), "## Steps")
        self.assertIn('Before the first such task, read the file of `mreq-tdd` in full ("Running another mreq skill" gives its path)', steps)
        # Without mreq-tdd the work goes on, and the user hears of it: a silent skip reads as rules that were followed.
        self.assertIn("When `mreq-tdd` is not installed, do not stop: tell the user once, and go on", steps)
        self.assertIn("Every task of an `issue` document fixes a bug", steps)
        implementer = brief_text("IMPLEMENTER.md")
        self.assertIn("putting `mreq-tdd/SKILL.md` in place of `mreq-apply/IMPLEMENTER.md` (with no `..` segment in the path)", implementer)
        self.assertIn("Where either file says to ask the user, stop and report under **Blocked**.", implementer)
        self.assertIn("`mreq-tdd` is not installed: say so under **Commands**, and go on under the rules above.", implementer)
        for text in (skill_text("apply"), implementer):
            self.assertNotIn("mreq-testguard/SKILL.md", text)
        # mreq-tdd is user-only, so mreq-apply reads its file; it names the senders its guard lets in.
        self.assertIn("only the user can start `mreq-tdd` with a skill tool", steps)
        tdd = skill_text("tdd")
        self.assertIn("`mreq-apply` and its implementer may also send you here", tdd)
        # mreq-testguard is not user-only: a skill tool loads it and fills in its script path; agents without one read the file.
        rules = section(tdd, "## The test rules")
        self.assertIn("`mreq:mreq-testguard` when mreq is installed as the Claude Code plugin", rules)
        self.assertIn("read `${CLAUDE_SKILL_DIR}/../mreq-testguard/SKILL.md` in full", rules)
        self.assertIn("Never read a path that still holds `${`", rules)
        self.assertNotIn("disable-model-invocation", skill_text("testguard").split("---")[1])
        # mreq-tdd names these sections of mreq-testguard: renaming one there breaks the reference.
        for heading in ("## Before you say done", "## The report", "## Failures that were there before", "## When the test is wrong"):
            self.assertIn(f'"{heading.removeprefix("## ")}"', tdd, heading)
            self.assertTrue(section(skill_text("testguard"), heading), heading)

    def test_mreq_testguard_checks_by_hand_when_the_script_cannot_run(self):
        # A check that cannot run must not stop the work it guards; the shared denied-call section still ends in "Then stop".
        text = skill_text("testguard")
        hand = section(text, "## Without the script")
        self.assertIn("this is the one exception to its \"Then stop\"", hand)
        self.assertIn("When a command of the check by hand is denied too, follow \"When a tool call is denied\", and stop.", hand)
        self.assertIn("say that the script did not run, why, and that you checked by hand", hand)
        for heading in ("## The script", "## Before you say done"):
            self.assertIn('check by hand as "Without the script" gives', section(text, heading), heading)

    def test_a_verifier_does_not_audit_an_earlier_phase_again(self):
        # No phase is committed, so every verifier sees the changes of all the phases before it.
        loop = section(orchestrator_loop(), "## The loop")
        self.assertIn("`Verified: <phase>: <path> <created|changed|deleted>, ...`", loop)
        verifier = brief_text("VERIFIER.md")
        self.assertIn("in neither the prompt's list nor a `Verified:` line of `## Handoff` is part of the audit", verifier)
        self.assertIn("read it only when a task of this phase cites it", verifier)

    def test_every_handoff_rewrite_keeps_the_lines_a_later_reader_needs(self):
        # A pass is not the only rewrite: a stop, a phase worked here and step 5 rewrite the Handoff too.
        keeps = section(orchestrator_loop(), "## What a Handoff rewrite keeps")
        self.assertIn("keeps each line that starts with `Verified:`, `Not run:` or `Baseline:`", keeps)
        self.assertIn('after a `pass`, in "Work it here", at a stop, and in step 5', keeps)
        loop = section(orchestrator_loop(), "## The loop")
        self.assertIn('Keep the lines of the earlier phases as "What a Handoff rewrite keeps" gives.', loop)
        # mreq-close skips the task checks of a done document, so only the Handoff can say a check never ran.
        self.assertIn("`Not run: <phase>: <check>: <reason>`", loop)
        # mreq-close hands findings back to mreq-apply without --orch, so normal mode must keep Not run: lines too.
        self.assertIn("Keep any `Not run:` or `Baseline:` line already in `## Handoff` word for word, in step 4, step 5 and **Stopping**", skill_text("apply"))
        close = skill_text("close")
        self.assertIn("any follow-up, `Open:`, `Unconfirmed:` or `Not run:` line still in `## Handoff`", close)
        self.assertIn("- Each check a `Not run:` line of `## Handoff` names, with its reason", close)
        # A Verified: line says a verifier audited the files. No verifier checks a phase worked here.
        here = section(orchestrator_loop(), "## Work it here")
        self.assertIn("Add no `Verified:` line for this phase", here)
        # A kept line would hide a file this phase changed after its audit: the next verifier skips a file such a line names.
        self.assertIn("When you change a file that an earlier `Verified:` line names, take that file out of the line", here)
        self.assertIn("a file you change there comes out of its `Verified:` line", keeps)

    def test_a_denied_implementer_call_asks_nothing(self):
        # A denied command or edit has no answer to send back: only an allow rule solves it.
        loop = section(orchestrator_loop(), "## The loop")
        self.assertIn("**Blocked** holds a denied command or edit: ask nothing, and spawn no other implementer.", loop)
        self.assertIn("When the user picks **Stop**, stop. Otherwise send the answer to the same implementer", loop)

    def test_without_subagents_the_mode_is_off(self):
        # Step 4 alone would keep the mode's step 2: no code read and no git command before the work.
        self.assertIn("The mode is then off: follow every step as written, step 2 too.", orchestrate_mode())

    def test_the_second_failed_verification_is_counted_in_one_run(self):
        # The document holds no counter, so a count across sessions would rest on how an agent reads the Handoff.
        loop = orchestrator_loop()
        self.assertIn("the second verification of the same phase that fails with findings", loop)
        self.assertIn("Count only this run of the skill, and only a `fail` with findings.", loop)

    def test_the_design_rules_of_mreq_define_reach_every_place_that_designs(self):
        # mreq-apply reads only the document, so a rule counts only where a step picks an answer or writes a task.
        text = skill_text("define")
        rules = section(text, "## Design rules")
        for rule in ("**Don't overdesign.**", "**Don't reinvent the wheel.**"):
            self.assertIn(rule, rules, rule)
            self.assertEqual(text.count(rule), 1, rule)
        steps = section(text, "## Steps")
        for pointer in (
            'look for what the work can build on (see "Design rules")',
            'Pick your suggested answer by "Design rules"',
            'Follow "Design rules" in `## Tasks`',
        ):
            self.assertIn(pointer, steps, pointer)
        self.assertIn('follow "Design rules" and the schema rules below', section(text, "## Without a document"))
        # An explorer reads only its brief, so the brief itself asks for what the second rule needs.
        explorer = (SKILLS_DIR / "mreq-define" / "EXPLORER.md").read_text(encoding="utf-8")
        self.assertIn("### Reuse\n", explorer)

    def test_an_unquoted_front_matter_value_is_plain_yaml(self):
        # A YAML parser reads ": " in an unquoted value as a nested mapping and " #" as a comment: the skills CLI then skips the skill.
        for skill in sorted(SKILLS_DIR.iterdir()):
            front = (skill / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
            for line in front.strip().splitlines():
                key, _, value = line.partition(": ")
                self.assertTrue(value, f"{skill.name}: {key}")
                if value[0] not in "\"'":
                    self.assertNotIn(": ", value, f"{skill.name}: {key}")
                    self.assertNotIn(" #", value, f"{skill.name}: {key}")
                    # These characters start another kind of YAML value.
                    self.assertNotIn(value[0], "[{>|*&!%@`", f"{skill.name}: {key}")

    def test_skill_files_end_lines_with_lf(self):
        for path in SKILLS_DIR.rglob("*"):
            if path.suffix in (".md", ".yaml"):
                self.assertNotIn(b"\r", path.read_bytes(), path.as_posix())

    def test_the_page_skills_name_their_own_kind(self):
        for name in ("how", "graph"):
            text = skill_text(name)
            self.assertIn(f"`page.py {name} new <topic-slug>`", text)
            self.assertIn(f"`page.py {name} build <content file>`", text)


if __name__ == "__main__":
    unittest.main()
