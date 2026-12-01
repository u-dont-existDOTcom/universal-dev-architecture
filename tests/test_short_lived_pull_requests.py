"""Short-lived pull requests: merge when the gates pass, fix conflicts yourself, close leftovers; a model review with no
major issues passes (owner rule, 2026-12-01); routed and recorded."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "patterns/short-lived-pull-requests.md"
REQUIREMENT = "docs/requirements/2026-11-06-short-lived-pull-requests.owner-requirement.json"
NO_MAJOR_RECORD = "docs/requirements/2026-12-01-no-major-issues-merges.owner-requirement.json"
NO_MAJOR_STATEMENT = ("14a and fix the rule, you should not have to ask me if codex comes back with nothing major, right? or "
                      "brainstorm how you'd word the fix")
LANES = ("AskRigor", "innerSignalGraph", "pangram-humanization-lab", "joel-articles", "humandesign")
OWNER_STATEMENT = ("the gut article humanization pr chat just told me that my prs keep conflicting everywhere because i don't have "
                   "a github robot to merge stuff automatically, i can't believe all this time i've never been able to get this "
                   "answer from your or gpt, can we then add that UDA or what")

RULE_PHRASES = (
    "1. **Merge when the gates pass.**",
    "A lane merges its own pull request in the turn its gates pass, under the authority it has for that repository",
    "the lane turns on auto-merge (`gh pr merge <number> --auto`, with the repository's merge method, such as `--squash`)",
    "Where the repository also requires branches to be up to date, a merge that lands first stalls it until the branch is updated: the lane's next mailbox check does that (step 2), and until then its handoff lists the pull request as waiting for auto-merge.",
    "Auto-merge needs the repository to allow it, and its rules must enforce the gates",
    "When the gate is the owner's yes, the pull request is made ready first, up to date and free of conflicts, and auto-merge goes on right after his yes.",
    "2. **Conflicts are the lane's job.**",
    "the lane updates the branch from the branch it targets and resolves the conflicts itself.",
    "both changes where they fit together, and where they contradict, the one current authority supports, with the other side's useful work kept and its source noted.",
    "Then it runs its checks again.",
    "A conflict goes to the owner only when it is a real decision that current authority can't settle, as one question with a recommendation",
    "A branch that is only behind is updated (`gh pr update-branch <number>`) and its checks run again.",
    "3. **No pull request sits.**",
    "At each turn's mailbox check (`patterns/suggested-fix-queue.md`), the lane lists its own open pull requests with their state (ready, behind, conflicting or draft) and their age",
    "gives each one an outcome: merge it, fix it or close it.",
    "A pull request it has handed over, such as one labeled for this repository's maintainer lane (`patterns/suggested-fix-queue.md`, rule 9), is the holder's to decide: the lane records who holds it and the next step, and changes it only if the holder asks.",
    "A draft it won't finish, or one that another change replaced, is closed with one line saying why and what replaced it.",
    "A pull request open for more than a week has its reason and next step in the lane's handoff.",
    "4. **Keep off shared lines.**",
    "Prefer collision-free names, such as a date and a slug, to the next number in a sequence.",
    "Prefer counts computed by a script to counts kept by hand.",
    "When a repository's own rules make every change edit the same lines, the fix is to change the repository.",
    "5. **Start from the current target branch.**",
    "A new pull request branches from the branch it will merge into, as that branch is now.",
    "That is the repository's default branch (main in most repositories), unless the pull request targets another branch on purpose, such as a release branch.",
    "It doesn't branch from another open pull request's branch unless it is deliberately stacked on it and says so.",
    "A stacked pull request is updated from the branch it is stacked on.",
    "6. **Codex finding nothing major passes the review (owner rule).**",
    "This rule covers this repository's owner's pull requests reviewed by Codex: GitHub's Codex review, or Codex run locally on the exact head when the hosted reviewer is out of quota, never the author's own model session.",
    "A Codex review of the exact latest head that finds no major issues (no P0 or P1 finding) passes the review once every major finding of earlier rounds is fixed on that head, unless he or the project declared a stricter gate for that repository, such as zero findings or the hosted review itself.",
    "With the required checks green, the lane merges that exact head in that turn (for example `gh pr merge --match-head-commit <sha>`) under the authority it has, and doesn't ask him; auto-merge is used only where the repository's rules enforce this review on every new head (rule 1).",
    "Smaller findings (P2 and below) don't block the merge and are not a question for him:",
    "the lane fixes a small finding only when it is a real defect (it would make an agent or a program do the wrong thing) and quick to fix.",
    "A fix changes the head, so it gets one more review, and small findings from that review go to the follow-up, not into another round.",
    "Every other small finding is written down once, in the task record or the handoff, with its outcome: deferred to a named follow-up pull request (marked fixed once that merges), or declined with a reason.",
    "A small finding recorded with its outcome counts as answered, not open.",
    "A follow-up is reviewed and merged by this same rule.",
    "A major finding (P0 or P1) still blocks until it is fixed, and the fixed head is reviewed again; a failing check blocks too.",
    "He is asked only about a real tradeoff, a merge the agent can't make (such as a safety-layer refusal, `patterns/agent-completable-merge-gates.md`), or his explicit hold.",
    "Where this rule's threshold is the gate and every other merge gate passes, a reviewer that keeps finding new small notes is none of these: the lane merges and takes the notes forward.",
    "Such a round has passed its gate, so it is not a stall under `patterns/convergent-review-acceptance-gates.md`, rule 5: the lane still records each round's findings, as that rule asks, and asks him no question (that rule's compiled record, `uda.review.cycle-escalation`, carries the same exception).",
)


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def section(text, heading):
    return text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def missing_rule_phrases(rule):
    return [phrase for phrase in RULE_PHRASES if phrase not in rule]


def index_line():
    return re.search(r"^90\. `patterns/short-lived-pull-requests\.md` — (.*)$", read("LESSON-INDEX.md"), re.M)


class ShortLivedPullRequestTests(unittest.TestCase):
    def setUp(self):
        self.pattern = read(RELATIVE)

    def test_the_six_steps(self):
        self.assertEqual([], missing_rule_phrases(section(self.pattern, "Rule")))

    def test_deleting_any_required_step_text_is_caught(self):
        rule = section(self.pattern, "Rule")
        for phrase in RULE_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertEqual([phrase], missing_rule_phrases(rule.replace(phrase, "")))

    def test_automation_is_not_sold_as_the_whole_fix(self):
        problem = section(self.pattern, "Problem")
        self.assertIn("There are three causes, and automation fixes one of them:", problem)
        for cause in ("1. **Waiting.**", "2. **Leftovers.**", "3. **Shared lines.**"):
            self.assertIn(cause, problem)
        github = section(self.pattern, "What GitHub offers")
        for phrase in ("available in public repositories on GitHub Free, and in private repositories on paid plans",
                       "GitHub offers it only in repositories owned by an organization",
                       "not in a personal account's repositories",
                       "It removes a pull request that has conflicts and does not resolve them.",
                       "Neither tool resolves a conflict."):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, github)

    def test_owner_survey_stays_in_the_labeled_example(self):
        self.assertNotIn("130 open pull requests", section(self.pattern, "Problem"))
        self.assertIn("130 open pull requests", section(self.pattern, "Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)"))

    def test_it_relies_on_existing_rules(self):
        for relative, phrase in (
            ("patterns/codex-github-operating-system.md", "Auto-merge is acceptable only after required checks and required review conditions are enforced."),
            ("patterns/agent-completable-merge-gates.md", "Hand the owner one pull request to merge, not several"),
            ("patterns/parallel-chat-write-isolation.md", "never let them share a mutable branch"),
        ):
            with self.subTest(relative=relative):
                self.assertIn(relative, self.pattern)
                self.assertIn(phrase, read(relative))

    def test_routes(self):
        line = index_line()
        self.assertIsNotNone(line)
        for phrase in ("When opening, finishing or handing off a pull request",
                       "at each turn's mailbox check of the lane's own open pull requests",
                       "auto-merge when a required check is still running",
                       "give every open pull request an outcome (merge, fix or close)"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, line[1])
        docs = read("docs/INDEX.md")
        self.assertIn("load `../patterns/short-lived-pull-requests.md`", docs)
        self.assertIn("`requirements/2026-11-06-short-lived-pull-requests.owner-requirement.json`", docs)
        row = next(r for r in read("patterns/logic-failure-map.md").splitlines() if r.startswith("| LF-10.9 |"))
        self.assertIn("`patterns/short-lived-pull-requests.md`", row)

    def test_coverage_entry(self):
        entries = json.loads(read("rules/rule-graph/enforcement-coverage.v1.json"))["entries"]
        entry = next(e for e in entries if e["id"] == RELATIVE)
        self.assertEqual("WORKFLOW_ONLY", entry["disposition"])
        self.assertTrue(index_line()[1].startswith(entry["activation_route"]["detail"]))
        self.assertIn({"path": "tests/test_short_lived_pull_requests.py", "class": "TEXT_PRESENCE"}, entry["evidence"])
        self.assertIn(REQUIREMENT, entry["review_notes"])

    def test_requirement_record(self):
        record = json.loads(read(REQUIREMENT))
        self.assertEqual(OWNER_STATEMENT, record["owner_statement"])
        self.assertTrue(record["claim_checked"]["verdict"].startswith("Partly right."))
        self.assertIn("neither auto-merge nor a merge queue resolves a conflict", record["claim_checked"]["verdict"])
        self.assertIn("waits for the owner's own word", record["origin"]["notes"])
        settings = next(s for s in record["execution_surfaces"] if s["surface"] == "The repositories' auto-merge setting")
        self.assertEqual("QUEUED", settings["disposition"])

    def test_no_major_issues_rule_is_routed_and_recorded(self):
        line = index_line()[1]
        for phrase in ("or when a Codex review of one comes back:",
                       "owner rule: for his pull requests reviewed by Codex (hosted, or run locally on the exact head when the hosted one is out of quota), unless he or the project declared a stricter gate, a Codex review of the exact latest head with no major issues (no P0 or P1) passes",
                       "with green checks the lane merges without asking him",
                       "fixes before merging only small findings that are real defects and quick to fix (one more review, and no further rounds for small findings; a fix of a major finding is reviewed again)",
                       "records the other small notes once with an outcome or a follow-up"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, line)
        docs = read("docs/INDEX.md")
        for phrase in ("or when a Codex review of one comes back, load `../patterns/short-lived-pull-requests.md`",
                       "for the owner's Codex-reviewed pull requests, a Codex review with no major issues passes unless a stricter gate was declared, and rule 6 says which reviews count",
                       "a small finding is fixed first only when it is a real defect and quick, and every other one is recorded with its outcome (deferred to a named follow-up, or declined with a reason), never sent to the owner"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, docs)
        self.assertIn("`requirements/2026-12-01-no-major-issues-merges.owner-requirement.json`", docs)
        self.assertIn(NO_MAJOR_RECORD, self.pattern)
        self.assertIn('"you should not have to ask me if codex comes back with nothing major, right?"', section(self.pattern, "Status"))
        self.assertIn("Rule 6 says when a Codex review passes, not who may merge.", section(self.pattern, "Limits"))
        entries = json.loads(read("rules/rule-graph/enforcement-coverage.v1.json"))["entries"]
        self.assertIn(NO_MAJOR_RECORD, next(e for e in entries if e["id"] == RELATIVE)["review_notes"])
        record = json.loads(read(NO_MAJOR_RECORD))
        self.assertEqual(NO_MAJOR_STATEMENT, record["owner_statement"])
        self.assertEqual("OWNER_REQUIRED", record["origin"]["classification"])
        self.assertIn("once Codex finds no major issues", record["earlier_owner_statement"]["statement"])
        behavior = " ".join(record["required_behavior"])
        for phrase in ("For this repository's owner's pull requests reviewed by Codex", "never the author's own model session",
                       "a Codex review of the exact latest head that finds no major issues (no P0 or P1 finding) passes the review",
                       "unless he or the project declared a stricter gate for that repository", "does not ask the owner",
                       "when the hosted reviewer is out of quota", "with its outcome: deferred to a named follow-up pull request (marked fixed once that merges), or declined with a reason",
                       "only when it is a real defect and quick to fix", "not into another round",
                       "still blocks the merge", "is not a reason to ask him",
                       "the lane still records each round's findings, as that rule asks, and asks him no question"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, behavior)
        self.assertIn("This rule grants no merge authority", " ".join(record["nonclaims"]))
        self.assertIn("a stricter declared gate stays as declared", " ".join(record["nonclaims"]))
        self.assertNotIn("server", record["earlier_owner_statement"]["statement"])

    def test_the_compiled_escalation_record_carries_the_exception(self):
        records = json.loads(read("rules/rule-graph/task-time-metadata.v1.json"))["records"]
        record = next(r for r in records if r["rule_id"] == "uda.review.cycle-escalation")
        evidence = record["obligations"][0]["acceptance_evidence"]
        self.assertIn("Owner rule (patterns/short-lived-pull-requests.md, rule 6)", evidence)
        self.assertIn("the counts and IDs are still recorded, no owner question is put, and the pull request merges once the other merge gates pass; for small findings the only further round is rule 6's one review of a quick fix, while a fix of a major finding is reviewed again as usual.", evidence)
        self.assertIn("Every completed cycle records counts and item IDs.", evidence)

    def test_the_convergence_rule_and_its_compiled_contract_carry_the_exception(self):
        clause = ("Exception (owner rule): for the owner's pull requests whose gate is a Codex review with no major issues "
                  "(`patterns/short-lived-pull-requests.md`, rule 6), a round whose review passes that gate is not a stall: "
                  "record its counts and item IDs, ask the owner no question, and merge once the other merge gates pass.")
        self.assertEqual(1, read("patterns/convergent-review-acceptance-gates.md").count(clause))
        task = ROOT / "tests/fixtures/review-merge-slice/uda.review.cycle-escalation/task.json"
        result = subprocess.run([sys.executable, "scripts/uda_rule_graph.py", "compile", "--task", str(task), "--mode", "graph"],
                                cwd=ROOT, capture_output=True, text=True)
        # Exit 3 marks the synthetic task's contract as not usable; the contract is printed either way.
        self.assertIn(result.returncode, (0, 3), result.stderr)
        contract = json.loads(result.stdout)
        rendered = json.dumps(contract)
        self.assertIn("record its counts and item IDs, ask the owner no question, and merge once the other merge gates pass.", rendered)
        self.assertIn("a round whose review passes it is recorded, asks the owner no question, and merges once the other merge gates pass", rendered)
        self.assertIn("Persist findings and IDs after every cycle", rendered)

    def test_the_reviewed_example_is_labeled(self):
        example = section(self.pattern, "Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)")
        self.assertIn("16 local Codex reviews", example)
        self.assertNotIn("16 local Codex reviews", section(self.pattern, "Rule"))

    def test_each_lane_is_told(self):
        for lane in LANES:
            item = read(f"suggested-fixes/{lane}/2026-11-06-open-pull-request-outcomes.md")
            with self.subTest(lane=lane):
                # The item format requires this line (tests/test_suggested_fix_queue.py): the target's public GitHub path.
                self.assertIn(f"- For: `u-dont-existDOTcom/{lane}`\n", item)
                self.assertIn("- Owner request: yes, 2026-11-06", item)
                self.assertIn("`patterns/short-lived-pull-requests.md`", item)
                self.assertIn("at every turn's mailbox check (step 3)", item)
                self.assertIn("Closing is not deleting", item)

    def test_public_files_carry_no_private_locators(self):
        # Generic patterns only: naming a private repository here would publish it. This file holds the patterns, so it
        # is not scanned itself; the task record is.
        private = re.compile(r"claude\.ai/|chatgpt\.com/|/home/", re.I)
        record = next(p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "state" / "tasks").glob("task-*.md"))
                      if "Branch: `claude/short-lived-pull-requests-20261106`" in p.read_text(encoding="utf-8"))
        no_major_record = next(p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "state" / "tasks").glob("task-*.md"))
                               if "Branch: `claude/no-major-issues-merges-20261201`" in p.read_text(encoding="utf-8"))
        for relative in (RELATIVE, REQUIREMENT, NO_MAJOR_RECORD, record, no_major_record) + tuple(f"suggested-fixes/{l}/2026-11-06-open-pull-request-outcomes.md" for l in LANES):
            with self.subTest(relative=relative):
                self.assertIsNone(private.search(read(relative)))


if __name__ == "__main__":
    unittest.main()
