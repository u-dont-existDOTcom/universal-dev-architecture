"""Owner rule, 2026-12-14: a Claude session's GPT execution goes to ChatGPT Work, and to Codex
only when Work can't do it. Text and routing only (WORKFLOW_ONLY)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DELEGATE = "patterns/delegate-easy-work-to-cheaper-models.md"
RECORD = "docs/requirements/2026-12-14-work-mode-over-codex.owner-requirement.json"
STATEMENT = ("i don't want codex doing anything that GPT work mode can do because work mode is 8x faster "
             "and it's also better")


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def rule4() -> str:
    return read(DELEGATE).split("4. **Pick the cheapest sufficient delegate.**", 1)[1].split("\n5. ", 1)[0]


class WorkModeOverCodexTests(unittest.TestCase):
    def test_owner_words_and_record(self) -> None:
        self.assertIn(f'"{STATEMENT}"', read(DELEGATE))
        record = json.loads(read(RECORD))
        self.assertEqual(record["owner_statement"], STATEMENT)
        self.assertEqual(record["origin"]["classification"], "OWNER_REQUIRED")
        self.assertEqual(record["refines"]["requirement_id"], "2026-12-09-gpt-reasoning-in-chat")
        earlier = json.loads(read("docs/requirements/2026-12-09-gpt-reasoning-in-chat.owner-requirement.json"))
        self.assertEqual(earlier["refined_by"]["requirement_id"], "2026-12-14-work-mode-over-codex")

    def test_work_first_codex_only_when_work_cannot(self) -> None:
        text = rule4()
        self.assertIn("**GPT's execution goes to ChatGPT Work, and to Codex only when Work can't do it (owner, 2026-12-14).**", text)
        self.assertIn("Codex gets a piece only when Work can't do it", text)
        self.assertIn("write the reason Work couldn't do it in the task record", text)
        self.assertIn("check that the message shows as sent before waiting on a reply", text)
        self.assertIn("Codex takes a repository piece only when Work can't do it.", text)
        self.assertNotIn("Codex first", text)
        self.assertNotIn("| Easy, bounded execution | Codex |", text)
        self.assertIn("| Execution Work can't do, such as a piece that needs a machine, local files or tools Work can't reach | Codex, with the reason in the task record |", text)
        # Reasoning still goes to ChatGPT Chat, and Claude subagents are still not the default.
        self.assertIn("GPT's reasoning comes from ChatGPT Chat, never Codex or Work", text)
        self.assertIn("neither is the default for easy work", text)

    def test_rule2_and_cli_preference_agree(self) -> None:
        rule2 = read(DELEGATE).split("2. **Delegate a piece when it pays.**", 1)[1].split("\n3. ", 1)[0]
        self.assertIn("That GPT execution goes to ChatGPT Work, and to Codex only when Work can't do it (rule 4).", rule2)
        self.assertNotIn("easy work that Codex can do goes to Codex", rule2)
        routing = read("patterns/chat-work-execution-routing-threshold.md")
        self.assertIn("The Codex CLI stays for execution that ChatGPT Work can't do and for questions about Codex itself", routing)

    def test_routing(self) -> None:
        entry = next(line for line in read("LESSON-INDEX.md").splitlines() if f"`{DELEGATE}` —" in line)
        self.assertIn("that GPT execution goes to ChatGPT Work, with Codex only for what Work can't do (owner, 2026-12-14)", entry)
        self.assertNotIn("goes to Codex first", entry)
        self.assertIn("requirements/2026-12-14-work-mode-over-codex.owner-requirement.json", read("docs/INDEX.md"))
        coverage = json.loads(read("rules/rule-graph/enforcement-coverage.v1.json"))
        node = next(e for e in coverage["entries"] if e["id"] == DELEGATE)
        self.assertIn({"path": "tests/test_work_mode_over_codex.py", "class": "TEXT_PRESENCE"}, node["evidence"])


if __name__ == "__main__":
    unittest.main()
