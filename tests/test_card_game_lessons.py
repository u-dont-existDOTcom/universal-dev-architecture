"""Card-game lessons (owner, 2026-11-27): approval batches read for him first within delegated authority; judged items
shown whole; interactive files tested in the chat's sandboxed frame and on the route he completes them; a correction
reaches every copy the agent may change, other projects' copies through their lanes. Text and routing only."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = "docs/requirements/2026-11-27-card-game-lessons.owner-requirement.json"


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def index_entry(relative):
    lines = [line for line in read("LESSON-INDEX.md").splitlines() if f"`{relative}` —" in line]
    assert len(lines) == 1, (relative, len(lines))
    return lines[0]


class CardGameLessonTests(unittest.TestCase):
    def test_approval_batches_stay_within_delegated_authority(self):
        page = read("patterns/owner-questions-page.md")
        for phrase in ("**A batch that waits for his approval is read for him first.**",
                       "build in what matches within the authority he has already delegated",
                       "Items that a gate still reserves for him stay pending, and go to him together in one request.",
                       "**What he is asked to judge goes to him whole, in the reply too.**"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, page)
        self.assertIn("items a gate still reserves for him stay pending and go to him together",
                      index_entry("patterns/owner-questions-page.md"))

    def test_interactive_files_are_tested_on_the_route_the_owner_uses(self):
        text = read("patterns/human-readable-operational-references.md")
        for phrase in ("### Interactive files and pages the owner opens from a chat",
                       "a browser opens the file inside a frame sandboxed with `allow-scripts` and nothing else",
                       "any step the owner must complete that such a frame blocks, such as downloading or exporting his answers, is tested on the route he will use",
                       "he gets a verified way to open the file outside the chat"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertIn("test an interactive file or page the owner will open from a chat inside the sandboxed frame",
                      index_entry("patterns/human-readable-operational-references.md"))

    def test_corrections_reach_copies_within_authority(self):
        text = read("patterns/durable-chat-learning.md")
        self.assertIn("### 6B. A correction reaches every copy of the fault, the same turn", text)
        self.assertIn("fix each copy the agent has authority to change in the same turn, send a copy in another project to "
                      "that project's lane (`patterns/suggested-fix-queue.md`)", text)
        self.assertIn("(copies in another project go to that project's lane)", index_entry("patterns/durable-chat-learning.md"))

    def test_record_and_route(self):
        record = json.loads(read(RECORD))
        self.assertEqual("yes add that uda rule and any other lessons for uda", record["owner_statement"])
        self.assertEqual("OWNER_REQUIRED", record["origin"]["classification"])
        self.assertIn("`requirements/2026-11-27-card-game-lessons.owner-requirement.json`", read("docs/INDEX.md"))


if __name__ == "__main__":
    unittest.main()
