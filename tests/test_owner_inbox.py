import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


CORE = Path(__file__).resolve().parents[1] / "templates" / "owner-inbox"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class OwnerInboxBuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.core = self.root / "uda" / "templates" / "owner-inbox"
        shutil.copytree(CORE, self.core)
        self.git("init", "-q")
        self.git("add", "templates")
        self.git("commit", "-qm", "Inbox core fixture")
        self.source = self.git("rev-parse", "HEAD").strip()
        self.lane = self.root / "lane"
        self.config = {"title": "Demo & Test Inbox", "drafts_key": 'demo-"drafts"'}
        self.save_config()

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.core.parents[1]), "-c", "user.name=Test",
             "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args],
            capture_output=True, text=True, check=True,
        ).stdout

    def save_config(self):
        write_json(self.lane / "inbox.json", self.config)

    def build(self, *args):
        return subprocess.run(
            [sys.executable, str(self.core / "build.py"), "--core", str(self.core),
             "--lane", str(self.lane), *args], capture_output=True, text=True,
        )

    def assert_refused(self, message):
        destination = self.lane / "index.html"
        destination.write_bytes(b"keep the existing page")
        result = self.build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        self.assertEqual(destination.read_bytes(), b"keep the existing page")

    def test_deterministic_and_versioned(self):
        first = self.build()
        self.assertEqual(first.returncode, 0, first.stderr)
        page = (self.lane / "index.html").read_bytes()
        self.git("commit", "--allow-empty", "-qm", "Unrelated UDA change")
        second = self.build("--out", "again.html")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(page, (self.lane / "again.html").read_bytes())
        text = page.decode("utf-8")
        self.assertIn(f'<meta name="owner-inbox-core" content="1.0.0+{self.source}">', text)
        self.assertIn(f"Inbox core 1.0.0+{self.source}</footer>", text)
        self.assertIn("<title>Demo &amp; Test Inbox</title>", text)
        self.assertIn(f"var DRAFTS_KEY = {json.dumps(self.config['drafts_key'])};", text)
        self.assertNotIn("@@INBOX:", text)

    def test_extensions_in_multiple_positions(self):
        self.config["extensions"] = {
            "inline": {"tab_links": "    <a href=\"#sample\">Sample</a>\n"},
            "files": ["views.js"],
        }
        self.save_config()
        (self.lane / "views.js").write_text(
            '/* inbox: view_state */\n  var sample = [];\n'
            '/* inbox: watches */\n    watch("sample", function (docs) { sample = docs; });\n',
            encoding="utf-8",
        )
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.lane / "index.html").read_text(encoding="utf-8")
        self.assertIn('<a href="#sample">Sample</a>\n    <a href="#archive"', page)
        self.assertIn("  var sample = [];\n", page)
        self.assertIn('    watch("sample", function (docs) { sample = docs; });\n', page)

    def test_unknown_inline_slot_is_refused(self):
        self.config["extensions"] = {"inline": {"spelling_error": "unused"}}
        self.save_config()
        self.assert_refused("unknown extension slot: spelling_error")

    def test_unknown_file_slot_is_refused(self):
        self.config["extensions"] = {"files": ["sample.css"]}
        self.save_config()
        (self.lane / "sample.css").write_text("/* inbox: spelling_error */\n", encoding="utf-8")
        self.assert_refused("unknown extension slot: spelling_error")

    def test_unknown_core_slot_is_refused(self):
        with (self.core / "core.html").open("a", encoding="utf-8") as template:
            template.write("@@INBOX:unknown@@")
        self.assert_refused("unknown core slot: unknown")

    def test_missing_extension_is_refused(self):
        self.config["extensions"] = {"files": ["missing.css"]}
        self.save_config()
        self.assert_refused("missing.css")

    def test_escape_from_lane_is_refused(self):
        self.config["extensions"] = {"files": ["../outside.css"]}
        self.save_config()
        self.assert_refused("extension path must be inside the lane folder")


class OwnerInboxSyncTests(unittest.TestCase):
    def test_plan_matches_legacy_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            lane, export = root / "lane", root / "export"
            write_json(lane / "db/items/q.json", {"updatedAt": "2026-01-03", "title": "Question"})
            write_json(lane / "db/priorities/p.json", {"updatedAt": "2026-01-04", "title": "Next"})
            write_json(lane / "db/choices/q.json", {"at": "2026-01-02", "choice": "a"})
            write_json(lane / "db/order/priorities.json", {"at": "2026-01-03", "ids": ["p"]})
            write_json(export / "items/q.json", {"updatedAt": "2026-01-01", "title": "Older"})
            write_json(export / "choices/q.json", {"at": "2026-01-04", "choice": "b"})
            write_json(export / "state/a.json", {"at": "2026-01-03", "read": True})
            write_json(export / "order/priorities.json", {"at": "2026-01-01", "ids": []})
            write_json(export / "meta/sync.json", {"at": "2026-01-01"})
            versions = root / "versions.json"
            write_json(versions, {"items/q": 2, "order/priorities": 7, "meta/sync": 9})

            sync = [sys.executable, "-I", str(CORE / "sync.py"), "--lane", str(lane)]
            result = subprocess.run(
                [*sync, "plan", "--account", "first", "--export", str(export), "--versions", str(versions),
                 "--now", "2026-01-05T00:00:00Z", "--label", "demo"], capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            plan = export / "plan.json"
            payload = json.loads(plan.read_text(encoding="utf-8"))
            self.assertEqual(payload, {
                "account": "first",
                "batches": [[
                    {"op": "set", "collection": "items", "doc_id": "q", "if_version": 2,
                     "file_path": str(lane / "db/items/q.json")},
                    {"op": "set", "collection": "order", "doc_id": "priorities", "if_version": 7,
                     "file_path": str(lane / "db/order/priorities.json")},
                    {"op": "set", "collection": "priorities", "doc_id": "p",
                     "file_path": str(lane / "db/priorities/p.json")},
                    {"op": "set", "collection": "meta", "doc_id": "sync", "if_version": 9,
                     "data": {"at": "2026-01-05T00:00:00Z", "label": "demo"}},
                ]],
                "copied_into_record": ["choices/q", "state/a"],
                "owner_actions_new_here": ["choices/q", "state/a"],
                "written": ["items/q", "order/priorities", "priorities/p"],
            })
            self.assertEqual(json.loads((lane / "db/choices/q.json").read_text()), {"at": "2026-01-04", "choice": "b"})
            self.assertFalse((lane / "db/meta").exists())
            done = subprocess.run([*sync, "done", "--account", "first", "--plan", str(plan)],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            saved = json.loads((lane / "sync-state/first.json").read_text())
            self.assertEqual(set(saved), {"choices/q", "state/a", "items/q", "order/priorities", "priorities/p"})
