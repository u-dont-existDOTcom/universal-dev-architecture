import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


CORE = Path(__file__).resolve().parents[1] / "templates" / "owner-inbox"

# Draws a built page in Node: a small stand-in for the browser document and for the artifact database, filled from
# the store given as JSON. Prints what the page shows (pills, the "Copy my answers" line) before and after pressing a
# "Choose" button.
PAGE_JS = r"""
const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync(process.argv[1], 'utf8');
const setup = JSON.parse(process.argv[2]);
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
if (scripts.length !== 1) throw new Error('expected one script, found ' + scripts.length);

class Element {
  constructor(tag) {
    this.tagName = tag; this.nodeType = 1; this.childNodes = []; this.attrs = {}; this.listeners = {};
    this.style = {}; this.className = ''; this.hidden = false; this.text = '';
  }
  get classList() { const self = this; return { add(c) { self.className = (self.className ? self.className + ' ' : '') + c; } }; }
  get textContent() { return this.text + this.childNodes.map(c => c.textContent).join(''); }
  set textContent(v) { this.text = String(v); this.childNodes = []; }
  appendChild(c) { this.childNodes.push(c); return c; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }
  contains(n) { return n === this || this.childNodes.some(c => c.nodeType === 1 && c.contains(n)); }
  focus() {}
  all() { return [this].concat(...this.childNodes.filter(c => c.nodeType === 1).map(c => c.all())); }
}
const byId = {};
globalThis.document = {
  activeElement: null,
  createElement: tag => new Element(tag.toUpperCase()),
  createTextNode: t => ({ nodeType: 3, textContent: String(t) }),
  getElementById: id => byId[id] || (byId[id] = new Element('DIV')),
};
const store = setup.store, subs = {};
function snap(name) {
  const c = store[name] || {};
  return { docs: Object.keys(c).map(id => ({ id, exists: true, data: () => JSON.parse(JSON.stringify(c[id])) })),
           metadata: { fromCache: false } };
}
const db = {
  collection: name => ({ onSnapshot(ok) { (subs[name] = subs[name] || []).push(ok); setTimeout(() => ok(snap(name)), 0); } }),
  doc: path => {
    const [col, id] = path.split('/');
    return { set: async data => {
      (store[col] = store[col] || {})[id] = JSON.parse(JSON.stringify(data));
      (subs[col] || []).forEach(ok => ok(snap(col)));
    } };
  },
};
globalThis.window = { claude: { use: async what => (what === 'db' ? db : null) }, addEventListener() {} };
globalThis.location = { hash: setup.hash };
vm.runInThisContext(scripts[0]);

const settle = () => new Promise(r => setTimeout(r, 30));
function seen() {
  return {
    pills: byId.list.all().filter(n => /(^| )pill( |$)/.test(n.className)).map(n => n.textContent),
    copy: byId['copy-line'].textContent,
    copyShown: !byId.copybar.hidden,
  };
}
(async () => {
  await settle();
  const out = { before: seen() };
  if (setup.choose) {
    const button = byId.list.all().find(n => n.tagName === 'BUTTON' && n.textContent === 'Choose ' + setup.choose);
    if (!button) throw new Error('no button: Choose ' + setup.choose);
    button.listeners.click.forEach(f => f());
    await settle();
    out.after = seen();
  }
  console.log(JSON.stringify(out));
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
"""


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class InboxFixture(unittest.TestCase):
    """A committed copy of the core in a temporary UDA checkout, and a lane folder to build into."""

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


class OwnerInboxBuildTests(InboxFixture):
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
        self.assertIn(f'<meta name="owner-inbox-core" content="1.1.0+{self.source}">', text)
        self.assertIn(f"Inbox core 1.1.0+{self.source}</footer>", text)
        self.assertIn("<title>Demo &amp; Test Inbox</title>", text)
        self.assertIn(f"var DRAFTS_KEY = {json.dumps(self.config['drafts_key'])};", text)
        self.assertNotIn("@@INBOX:", text)

    def test_publishable_whole_document(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.lane / "index.html").read_text(encoding="utf-8")
        lines = page.split("\n")
        self.assertEqual(lines[:5], ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">',
                                     "<title>Demo &amp; Test Inbox</title>"])
        search = re.fullmatch(r'<meta name="claude:search" content="([^"<>&]+)">', lines[5])
        self.assertIsNotNone(search, lines[5])
        self.assertLess(len(search[1]), 600)
        self.assertIn(len(re.findall(r"[.!?](?:\s|$)", search[1])), range(2, 5))
        self.assertNotIn("Demo", search[1])
        self.assertTrue(lines[6].startswith('<meta name="viewport" content="width=device-width'), lines[6])
        self.assertTrue(lines[7].startswith("<style>:root{color-scheme:light;"), lines[7])
        self.assertEqual(page.count("<head>"), 1)
        self.assertEqual(page.count("<body>\n"), 1)
        self.assertLess(page.index("</head>\n<body>\n"), page.index('<div class="wrap">'))
        self.assertTrue(page.endswith("</script>\n</body>\n</html>\n"))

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


class OwnerInboxPageTests(InboxFixture):
    """What the built page shows, drawn in Node with a stand-in for the artifact database."""

    def draw(self, store, hash="#questions", choose=None):
        if not shutil.which("node"):
            self.skipTest("Node unavailable; the page's behavior tests need it")
        built = self.build()
        self.assertEqual(built.returncode, 0, built.stderr)
        setup = json.dumps({"store": store, "hash": hash, "choose": choose})
        proc = subprocess.run(["node", "-e", PAGE_JS, str(self.lane / "index.html"), setup],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    @staticmethod
    def question(num, status="open"):
        item = {"kind": "question", "status": status, "title": "Invented question", "askedAt": "2026-01-01T00:00:00Z",
                "options": [{"key": "a", "text": "First", "recommended": True}, {"key": "b", "text": "Second"}]}
        if num is not None:
            item["num"] = num
        return {"items": {"q-invented": item}}

    def test_number_saved_as_number_or_text(self):
        for num in (480, "480"):
            with self.subTest(num=num):
                seen = self.draw(self.question(num), choose="a")
                self.assertEqual(seen["before"], {"pills": ["Question 480"], "copy": "", "copyShown": False})
                self.assertEqual(seen["after"], {"pills": ["Question 480 · you chose a"], "copy": "480a",
                                                 "copyShown": True})

    def test_question_without_a_number(self):
        for num in (None, True, ""):
            with self.subTest(num=num):
                seen = self.draw(self.question(num), choose="a")
                self.assertEqual(seen["after"], {"pills": ["Question · you chose a"], "copy": "", "copyShown": False})

    def test_decided_question_shows_its_number(self):
        for num in (474, "474"):
            with self.subTest(num=num):
                seen = self.draw(self.question(num, status="decided"), hash="#archive")
                self.assertEqual(seen["before"]["pills"], ["Decided · question 474"])
        seen = self.draw(self.question(None, status="decided"), hash="#archive")
        self.assertEqual(seen["before"]["pills"], ["Decided"])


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
