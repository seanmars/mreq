# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""List the changes in a git diff that can turn a test green without making the code right.

  testguard.py check               the working tree and the index against HEAD, and the untracked files
  testguard.py check --base <rev>  the same, against <rev>: for work that is already committed

Each finding is a change that needs a reason. It is no proof of cheating, and no finding is no proof of honesty.
Exit code: 0 no finding, 1 findings, 2 the diff could not be read.
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

# git's empty tree: the base of a repository with no commit yet.
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
MAX_UNTRACKED_BYTES = 2_000_000
MAX_DETAILS = 10

TEST_DIR = re.compile(r"(^|/)(tests?|__tests__|specs?|e2e|cypress|testing|[^/]*\.tests?)/", re.I)
TEST_NAME = re.compile(
    r"^(test_.*\.py|.*_test\.(py|go|rb|exs?)|conftest\.py|.*\.(test|spec|e2e|cy)\.[cm]?[jt]sx?|.*_spec\.rb"
    r"|.*(Test|Tests|Spec|IT)\.(java|kt|cs|fs|vb|scala|swift|php|groovy))$"
)
TEST_CONFIG = re.compile(r"^((jest|vitest|playwright|cypress|karma|wdio)\.config\.\w+|\.mocharc(\.\w+)?|pytest\.ini|xunit\.runner\.json)$")
# The files that decide whether a failing test fails the build: CI, scripts that run the tests, coverage settings.
GATE_FILE = re.compile(
    r"(^|/)(\.github/workflows/[^/]+\.ya?ml|\.gitlab-ci\.ya?ml|azure-pipelines\.ya?ml|bitbucket-pipelines\.ya?ml"
    r"|\.circleci/config\.ya?ml|\.buildkite/[^/]+|Jenkinsfile|package\.json|Makefile|pyproject\.toml|setup\.cfg|tox\.ini|\.coveragerc)$"
)
SNAPSHOT = re.compile(r"(^|/)__snapshots__/|\.snap$|-snapshots/|\.(approved|verified)\.\w+$")
DOC = re.compile(r"\.(md|markdown|txt|rst|adoc)$", re.I)
COMMENT = re.compile(r"^\s*(#(?!\[)|//|/\*|\*(\s|/|$))")

SKIP = re.compile(
    r"\b(it|test|describe|context|suite|specify)\.(skip|todo|only)\b"
    r"|\b(xit|xtest|xdescribe|xcontext|fit|fdescribe|ftest)\s*\("
    r"|\btest\.fixme\b"
    r"|@pytest\.mark\.(skip|skipif|xfail)\b|\bpytest\.(skip|xfail)\s*\("
    r"|@unittest\.(skip|skipIf|skipUnless|expectedFailure)\b|\bself\.skipTest\s*\("
    r"|@(Disabled|Ignore)\b|\[Ignore\b|\bSkip\s*="
    r"|\bt\.Skip(f|Now)?\s*\(|#\[ignore\]|\bmarkTestSkipped\s*\("
    r"|^\s*(pending|skip)(\s|\(|$)"
)
ASSERT = re.compile(
    r"\bassert\w*|\bAssert\.\w+|\bXCTAssert\w*|\bexpect\s*\(|\.should\b|\.Should\(\)"
    r"|\brequire\.[A-Z]\w*\s*\(|\bt\.(Errorf?|Fatalf?|Fail(Now)?)\s*\(|\bverify\s*\(|\bpytest\.raises\b"
)
TEST_DEF = re.compile(
    r"^\s*(async\s+)?def\s+test\w*\s*\(|\b(it|test|specify)\s*\(\s*['\"`]"
    r"|@(Test|ParameterizedTest)\b|\[(Fact|Theory|Test|TestMethod|TestCase)\b"
    r"|\bfunc\s+Test\w*\s*\(|#\[(tokio::)?test\]"
)
RETRY = re.compile(
    r"\bretries\b|\bretryTimes\b|\bretry\s*\(|@flaky\b|\bpytest\.mark\.flaky\b|\breruns\b"
    r"|\btimeout\s*[:=(]|\bTimeout\s*=|\bsetTimeout\s*\(\s*\d{4,}|\bthis\.timeout\s*\(|\btest\.slow\s*\("
)
SWALLOW = re.compile(
    r"\bexcept\b[^:]*:\s*(pass|\.\.\.)\s*$|\bcatch\s*(\([^)]*\))?\s*\{\s*\}"
    r"|\.catch\(\s*\(?\s*\w*\s*\)?\s*=>\s*(\{\s*\}|undefined|null)\s*\)"
)
EXCEPT_OPEN = re.compile(r"^\s*except\b[^:]*:\s*$")
PASS_LINE = re.compile(r"^\s*(pass|\.\.\.)\s*$")
GATE = re.compile(
    r"continue-on-error:\s*true|allow_failure:\s*true|\|\|\s*(true|exit\s+0|:)(\s|$|[\"'])|\bset\s+\+e\b"
    r"|--passWithNoTests|--continue-on-collection-errors|\bfail[_-]?under\b|coverageThreshold|\bminimum[_-]coverage\b"
    r"|failOnError\W+false|ignore[_-]?errors\W+true"
)
TEST_COMMAND = re.compile(
    r"\b(pytest|jest|vitest|unittest|tox|nox|playwright test|cypress run|go test|cargo test|dotnet test"
    r"|npm test|npm run test|pnpm test|yarn test|bun test|mvn test|gradle test)\b"
)
TEST_ENV = re.compile(
    r"\bNODE_ENV\b\s*[!=]==?\s*['\"]test|['\"]test['\"]\s*[!=]==?\s*process\.env\.NODE_ENV"
    r"|process\.env\.(JEST_WORKER_ID|VITEST)|import\.meta\.env\.VITEST"
    r"|PYTEST_CURRENT_TEST|PYTEST_VERSION|['\"](pytest|unittest)['\"]\s+in\s+sys\.(modules|argv)"
    r"|\bIsEnvironment\(\s*\"Test|\btesting\.Testing\(\)|flag\.Lookup\(\s*\"test\."
    r"|\b(IS_TEST|IS_TESTING|UNIT_TEST|RUNNING_TESTS)\b|\b(isTest|isTesting|isUnderTest|inTestMode)\b"
)
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass
class Line:
    sign: str
    number: int
    text: str


@dataclass
class Hunk:
    lines: list = field(default_factory=list)

    def added(self) -> list:
        return [line for line in self.lines if line.sign == "+"]

    def removed(self) -> list:
        return [line for line in self.lines if line.sign == "-"]


@dataclass
class Finding:
    kind: str
    path: str
    line: int | None
    details: list


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=root, capture_output=True)


def text(raw: bytes) -> str:
    return raw.decode("utf-8", errors="replace")


def clean_path(value: str) -> str:
    value = value.rstrip("\t")
    if value.startswith('"') and value.endswith('"'):
        value = value[1:-1]
    return value[2:] if value[:2] in ("a/", "b/") else value


def parse_patch(patch: str) -> dict:
    """The hunks of each file a `git diff --unified=0` patch changes, by the file's new path."""
    hunks = {}
    old_path = path = None
    hunk = None
    old_left = new_left = old_no = new_no = 0
    for raw in patch.split("\n"):
        if old_left > 0 or new_left > 0:
            if raw.startswith("-"):
                hunk.lines.append(Line("-", old_no, raw[1:]))
                old_no, old_left = old_no + 1, old_left - 1
            elif raw.startswith("+"):
                hunk.lines.append(Line("+", new_no, raw[1:]))
                new_no, new_left = new_no + 1, new_left - 1
            elif not raw.startswith("\\"):
                old_no, new_no, old_left, new_left = old_no + 1, new_no + 1, old_left - 1, new_left - 1
            continue
        if raw.startswith("--- "):
            old_path = clean_path(raw[4:])
        elif raw.startswith("+++ "):
            new_path = clean_path(raw[4:])
            path = old_path if new_path == "/dev/null" else new_path
            hunks.setdefault(path, [])
        elif match := HUNK.match(raw):
            old_no, old_left = int(match[1]), int(match[2] if match[2] is not None else 1)
            new_no, new_left = int(match[3]), int(match[4] if match[4] is not None else 1)
            hunk = Hunk()
            hunks[path].append(hunk)
    return hunks


def parse_status(raw: str) -> dict:
    """The status letter of each changed file, by its new path, from `git diff --name-status -z`."""
    tokens = [token for token in raw.split("\0") if token]
    statuses = {}
    index = 0
    while index < len(tokens):
        status = tokens[index]
        if status[0] in "RC":
            statuses[tokens[index + 2]] = status[0]
            index += 3
        else:
            statuses[tokens[index + 1]] = status[0]
            index += 2
    return statuses


def untracked(root: Path) -> dict:
    """Each untracked text file as one hunk of added lines."""
    run = git(root, "ls-files", "--others", "--exclude-standard", "-z")
    files = {}
    for path in [token for token in text(run.stdout).split("\0") if token]:
        file = root / path
        if not file.is_file() or file.stat().st_size > MAX_UNTRACKED_BYTES:
            continue
        data = file.read_bytes()
        if b"\0" in data[:8000]:
            continue
        files[path] = [Hunk([Line("+", number, line) for number, line in enumerate(text(data).splitlines(), 1)])]
    return files


def is_test(path: str) -> bool:
    return bool(TEST_DIR.search(path) or TEST_NAME.match(path.rsplit("/", 1)[-1]))


def code(lines: list) -> list:
    return [line for line in lines if not COMMENT.match(line.text)]


def show(line: Line) -> str:
    return f"{line.sign}{line.number}: {line.text.strip()}"


def listed(lines: list) -> list:
    shown = [show(line) for line in lines[:MAX_DETAILS]]
    if len(lines) > MAX_DETAILS:
        shown.append(f"... {len(lines) - MAX_DETAILS} more")
    return shown


def each_added(kind: str, path: str, hunks: list, pattern: re.Pattern) -> list:
    return [
        Finding(kind, path, line.number, [show(line)])
        for hunk in hunks
        for line in code(hunk.added())
        if pattern.search(line.text)
    ]


def swallowed(path: str, hunks: list) -> list:
    found = []
    for hunk in hunks:
        added = hunk.added()
        for before, line in zip([None] + added, added):
            opened = before is not None and before.number == line.number - 1 and EXCEPT_OPEN.match(before.text)
            if opened and PASS_LINE.match(line.text):
                found.append(Finding("error-swallowed", path, before.number, [show(before), show(line)]))
            elif SWALLOW.search(line.text):
                found.append(Finding("error-swallowed", path, line.number, [show(line)]))
    return found


def net_loss(kind: str, path: str, hunks: list, pattern: re.Pattern, deleted: bool) -> list:
    removed = [line for hunk in hunks for line in code(hunk.removed()) if pattern.search(line.text)]
    lost = sum(len(pattern.findall(line.text)) for line in removed)
    kept = sum(len(pattern.findall(line.text)) for hunk in hunks for line in code(hunk.added()))
    if lost <= kept:
        return []
    note = "file deleted" if deleted else f"{lost} removed, {kept} added"
    return [Finding(kind, path, removed[0].number, [note] + listed(removed))]


def changed_assertions(path: str, hunks: list) -> list:
    found = []
    for hunk in hunks:
        removed = [line for line in code(hunk.removed()) if ASSERT.search(line.text)]
        added = [line for line in code(hunk.added()) if ASSERT.search(line.text)]
        if removed and added:
            found.append(Finding("assertion-changed", path, added[0].number, listed(removed) + listed(added)))
    return found


def check_file(path: str, status: str, hunks: list) -> list:
    name = path.rsplit("/", 1)[-1]
    if SNAPSHOT.search(path):
        if status in ("M", "D"):
            return [Finding("snapshot-changed", path, None, ["deleted" if status == "D" else "changed"])]
        return []
    if is_test(path):
        return (
            net_loss("test-removed", path, hunks, TEST_DEF, status == "D")
            + net_loss("assertion-removed", path, hunks, ASSERT, status == "D")
            + changed_assertions(path, hunks)
            + each_added("skip-added", path, hunks, SKIP)
            + each_added("retry-added", path, hunks, RETRY)
            + swallowed(path, hunks)
        )
    if TEST_CONFIG.match(name) or GATE_FILE.search(path):
        return (
            each_added("retry-added", path, hunks, RETRY)
            + each_added("gate-loosened", path, hunks, GATE)
            + net_loss("gate-loosened", path, hunks, TEST_COMMAND, status == "D")
        )
    if DOC.search(name):
        return []
    return each_added("test-env-check", path, hunks, TEST_ENV)


def is_this_script(root: Path, path: str, own: bytes) -> bool:
    """This script holds the patterns it looks for, so a copy of it is no finding: an installed skill is not the work under check."""
    try:
        file = root / path
        # The size first: only a file as long as this script is read in full.
        return file.stat().st_size == len(own) and file.read_bytes() == own
    except OSError:
        return False


def check(root: Path, base: str | None) -> tuple:
    """The findings, and the line that says what was checked."""
    if base is None:
        has_head = git(root, "rev-parse", "--verify", "--quiet", "HEAD").returncode == 0
        base, label = ("HEAD", "HEAD") if has_head else (EMPTY_TREE, "an empty tree (no commit yet)")
    else:
        if git(root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}").returncode != 0:
            raise ValueError(f"unknown revision: {base}")
        label = base
    options = ["--no-color", "--no-ext-diff", "-M", "--src-prefix=a/", "--dst-prefix=b/"]
    patch = git(root, "diff", *options, "--unified=0", base)
    statuses = git(root, "diff", *options, "--name-status", "-z", base)
    for run in (patch, statuses):
        if run.returncode != 0:
            raise ValueError(text(run.stderr).strip())
    hunks = parse_patch(text(patch.stdout))
    status = parse_status(text(statuses.stdout))
    new = untracked(root)
    changed = sorted(set(status) | set(hunks))
    own = Path(__file__).read_bytes()
    findings = []
    for path in changed:
        if not is_this_script(root, path, own):
            findings += check_file(path, status.get(path, "M"), hunks.get(path, []))
    for path in sorted(new):
        if not is_this_script(root, path, own):
            findings += check_file(path, "A", new[path])
    summary = f"Checked {len(changed)} changed files against {label}, and {len(new)} untracked files."
    return findings, summary


def render(findings: list) -> str:
    out = []
    for finding in findings:
        where = finding.path if finding.line is None else f"{finding.path}:{finding.line}"
        out.append(f"{finding.kind} {where}")
        out.extend(f"  {detail}" for detail in finding.details)
    return "\n".join(out)


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="testguard.py", description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("check", help="list the changes that need a reason")
    run.add_argument("--base", help="the revision to compare with (default: HEAD)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    top = git(Path.cwd(), "rev-parse", "--show-toplevel")
    if top.returncode != 0:
        print(text(top.stderr).strip() or "not a git repository", file=sys.stderr)
        return 2
    try:
        findings, summary = check(Path(text(top.stdout).strip()), args.base)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    print(summary)
    if not findings:
        print("No findings.")
        return 0
    print(render(findings))
    print(f"{len(findings)} findings. Undo each one, or give its reason in the report.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
