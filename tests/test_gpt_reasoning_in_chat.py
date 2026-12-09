"""Owner rule of 2026-12-09: a Claude session gets GPT's reasoning from ChatGPT Chat in the app's built-in browser,
never from Codex or Work mode, which only execute. Text and routing only (WORKFLOW_ONLY)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DELEGATE = "patterns/delegate-easy-work-to-cheaper-models.md"
CROSS = "patterns/cross-family-reasoning-check.md"
CONSULT = "patterns/agent-to-agent-consultation.md"
RECORD = "docs/requirements/2026-12-09-gpt-reasoning-in-chat.owner-requirement.json"
STATEMENT = ("make sure that claude doesn't use codex or work mode for reasoning if it wants GPT to do the work, use chatgpt in "
             "your app's browser here, because intelligence is worst in codex, a little btter in work, and way better in chat. "
             "we use work mod ein general for long range repo execution after chat figures out what needs doing (and claude "
             "reviews when it's hard/important)")


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def index_entry(relative):
    lines = [line for line in read("LESSON-INDEX.md").splitlines() if f"`{relative}` —" in line]
    assert len(lines) == 1, (relative, len(lines))
    return lines[0]


def coverage(relative):
    data = json.loads(read("rules/rule-graph/enforcement-coverage.v1.json"))
    return next(e for e in data["entries"] if e["id"] == relative)


class GptReasoningInChatTests(unittest.TestCase):
    def test_delegation_rule(self):
        text = read(DELEGATE)
        rule4 = text.split("4. **Pick the cheapest sufficient delegate.**", 1)[1].split("\n5. ", 1)[0]
        for phrase in (
            "**GPT's reasoning comes from ChatGPT Chat, never Codex or Work (owner, 2026-12-09).**",
            "it asks ChatGPT Chat in the app's built-in browser.",
            "Codex and Work only carry out work whose thinking is done:",
            "Work the long repository runs after Chat has worked out what needs doing.",
            "Claude reviews the result itself when the work is hard or important.",
            "Claude does the reasoning itself and says so; it doesn't hand the reasoning to Codex or Work instead.",
        ):
            with self.subTest(phrase=phrase[:60]):
                self.assertIn(phrase, rule4)
        # The binding comes first in rule 4, before the easy-work-to-Codex binding of 2026-12-02, which stays.
        self.assertLess(rule4.index("GPT's reasoning comes from ChatGPT Chat"), rule4.index("Inside a Claude session: Codex first"))
        self.assertIn(f'"{STATEMENT}"', text)

    def test_cross_family_and_consultation_routes(self):
        cross = read(CROSS)
        self.assertIn("asked in ChatGPT Chat (from a Claude session, in the app's built-in browser), never in Codex or Work mode |", cross)
        self.assertIn("the owner's ChatGPT Chat for Sol. For this owner, a Claude session never sends the check to Codex or Work mode", cross)
        self.assertNotIn("the owner's ChatGPT/Codex route for Sol", cross)
        consult = read(CONSULT)
        route = consult.split("## Route\n", 1)[1]
        self.assertTrue(route.lstrip().startswith(
            "This route asks an agent about itself or its own runtime. When a Claude session wants GPT's reasoning on a question, "
            "it asks ChatGPT Chat in the app's built-in browser instead, never Codex"))

    def test_routing(self):
        self.assertIn("GPT reasoning a Claude session wants comes from ChatGPT Chat in the app's built-in browser, never Codex or Work, "
                      "which only execute (owner, 2026-12-09).", index_entry(DELEGATE))
        self.assertIn("GPT-6.1 Sol XHigh in ChatGPT Chat, never Codex or Work, for Claude reasoning", index_entry(CROSS))
        for path in (DELEGATE, CROSS):
            with self.subTest(path=path):
                entry = index_entry(path).split(" — ", 1)[1]
                self.assertTrue(entry.startswith(coverage(path)["activation_route"]["detail"]))
                self.assertIn({"path": "tests/test_gpt_reasoning_in_chat.py", "class": "TEXT_PRESENCE"}, coverage(path)["evidence"])
        docs = read("docs/INDEX.md")
        self.assertIn("When a Claude session wants GPT's reasoning, it asks ChatGPT Chat in the app's built-in browser, never Codex or Work mode", docs)
        self.assertIn("`requirements/2026-12-09-gpt-reasoning-in-chat.owner-requirement.json`", docs)

    def test_record(self):
        data = json.loads(read(RECORD))
        self.assertEqual(data["requirement_id"], "2026-12-09-gpt-reasoning-in-chat")
        self.assertEqual(data["owner_statement"], STATEMENT)
        self.assertEqual(data["origin"]["classification"], "OWNER_REQUIRED")
        for surface in data["execution_surfaces"]:
            if surface["disposition"] == "QUEUED":
                self.assertTrue(surface.get("reason"))
        self.assertNotIn("LIVE_VERIFIED", data["learning_state_at_merge"])
        self.assertTrue(data["nonclaims"])
        text = read(RECORD)
        self.assertNotRegex(text, r"(?i)claude\.ai/(?:chat|code)|chatgpt\.com|github\.com/")
        self.assertNotRegex(text, r"(?:^|[\s`(\"])(?:~?/home/|~/|[A-Za-z]:\\)")


if __name__ == "__main__":
    unittest.main()
