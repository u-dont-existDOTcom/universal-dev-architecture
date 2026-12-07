"""Lane objective anchoring (owner report, 2026-12-07): sessions drifted into a neighbouring lane's context.
Text and routing only (WORKFLOW_ONLY)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "patterns/lane-objective-anchoring.md"
REQUIREMENT = "docs/requirements/2026-12-07-lane-objective-anchoring.owner-requirement.json"
STATEMENT = ("there's also another prob with UDA (or idk if UDA can fix it) but esp with GPT it is often drifting into the "
             "wrong context, i think i saw that sometimes also with claude. like it starts thinking it's working on what "
             "another lane isworking on")


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class LaneObjectiveAnchoringTests(unittest.TestCase):
    def setUp(self):
        self.pattern = read(RELATIVE)

    def test_rules(self):
        for phrase in (
            f"\"{STATEMENT}\"",
            "1. **Each lane states its objective where every session reads it.**",
            "its objective in the owner's own words",
            "the neighbouring lanes it is not",
            "2. **Re-anchor at each turn start, after compaction or a resume, and before writing to the lane's files.**",
            "ask which lane he means rather than switching",
            "3. **Material from another lane is a labeled reference, never the frame.**",
            "Overlap in topic is not membership.",
            "4. **Check writes against the card.**",
            "Write only to this lane's branches and paths.",
            "5. **When the owner corrects a drift,**",
            "A completion claim made under the wrong frame is withdrawn",
            "It adds no gate.",
        ):
            with self.subTest(phrase=phrase[:60]):
                self.assertIn(phrase, self.pattern)

    def test_owner_example_is_labeled(self):
        section = "## Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)"
        self.assertIn(section, self.pattern)
        universal, example = self.pattern.split(section, 1)
        self.assertNotIn("KCOR", universal)
        self.assertIn("KCOR", example)

    def test_routes_and_record(self):
        entries = [line for line in read("LESSON-INDEX.md").splitlines() if f"`{RELATIVE}` —" in line]
        self.assertEqual(len(entries), 1)
        trigger = entries[0].split(" — ", 1)[1]
        coverage = json.loads(read("rules/rule-graph/enforcement-coverage.v1.json"))
        item = next(e for e in coverage["entries"] if e["id"] == RELATIVE)
        self.assertEqual("INDEX_TRIGGER", item["activation_route"]["kind"])
        self.assertTrue(trigger.startswith(item["activation_route"]["detail"]))
        self.assertEqual("WORKFLOW_ONLY", item["disposition"])
        self.assertIn("`../patterns/lane-objective-anchoring.md`", read("docs/INDEX.md"))
        data = json.loads(read(REQUIREMENT))
        self.assertEqual(data["owner_statement"], STATEMENT)
        self.assertEqual(data["origin"]["classification"], "OWNER_REQUIRED")
        self.assertNotIn("LIVE_VERIFIED", data["learning_state_at_merge"])
        for surface in data["execution_surfaces"]:
            if surface["disposition"] == "QUEUED":
                self.assertTrue(surface.get("reason", "").strip())

    def test_no_private_chat_locators(self):
        for relative in (RELATIVE, REQUIREMENT):
            text = read(relative)
            for locator in ("claude.ai/chat", "claude.ai/artifact", "chatgpt.com/c/"):
                self.assertNotIn(locator, text)


if __name__ == "__main__":
    unittest.main()
