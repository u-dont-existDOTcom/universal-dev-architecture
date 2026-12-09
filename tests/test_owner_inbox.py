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
# "Choose" button. With "steps" it prints the Priorities view before and after each step: pressing a button, typing a
# number into a card's box (then Enter, or leaving the box), or dragging one card by its grip onto half of another.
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
  appendChild(c) { c.parentNode = this; this.childNodes.push(c); return c; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }
  contains(n) { return n === this || this.childNodes.some(c => c.nodeType === 1 && c.contains(n)); }
  focus() {}
  blur() {}
  getBoundingClientRect() { return { top: 0, height: 100 }; }
  all() { return [this].concat(...this.childNodes.filter(c => c.nodeType === 1).map(c => c.all())); }
}
// An event that bubbles from the node to the top, as the browser's do.
function fire(node, type, props) {
  const e = Object.assign({ type, target: node, defaultPrevented: false, preventDefault() { e.defaultPrevented = true; } }, props);
  for (let n = node; n; n = n.parentNode) ((n.listeners || {})[type] || []).forEach(f => f(e));
  return e;
}
const byId = {};
globalThis.document = {
  activeElement: null,
  createElement: tag => new Element(tag.toUpperCase()),
  createTextNode: t => ({ nodeType: 3, textContent: String(t) }),
  getElementById: id => byId[id] || (byId[id] = new Element('DIV')),
};
const store = setup.store, subs = {};
let writes = 0;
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
      writes++;
      if (setup.failWrites) throw new Error('offline');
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
const text = (node, tag) => (node.all().find(n => n.tagName === tag) || { textContent: '' }).textContent;
const rows = () => {
  const ol = byId.list.all().find(n => n.tagName === 'OL');
  return ol ? ol.childNodes.filter(n => n.tagName === 'LI') : [];
};
const card = title => {
  const li = rows().find(n => text(n, 'H2') === title);
  if (!li) throw new Error('no card: ' + title);
  return li;
};
function prio() {
  const removed = byId.list.all().find(n => /(^| )removed( |$)/.test(n.className));
  const note = byId.list.all().find(n => n.attrs.role === 'status');
  const order = store.order && store.order.priorities;
  return {
    cards: rows().map(li => li.all().find(n => n.tagName === 'INPUT').value + ' ' + text(li, 'H2')),
    count: byId['count-priorities'].textContent,
    next: byId.next.hidden ? '' : byId.next.textContent,
    removed: removed ? removed.all().filter(n => n.tagName === 'SPAN' || n.tagName === 'P' || n.tagName === 'BUTTON')
      .map(n => n.tagName === 'P' ? n.text : n.textContent).join('|') : '',
    asking: rows().filter(li => li.all().some(n => n.className === 'ask')).map(li => text(li, 'H2')),
    note: note ? note.textContent : '',
    saved: order ? { ids: order.ids, locked: order.locked, removed: order.removed } : null,
    writes,
  };
}
async function step(s) {
  if (s.press) {
    const b = byId.list.all().find(n => n.tagName === 'BUTTON' && (n.attrs['aria-label'] === s.press || n.textContent === s.press));
    if (!b) throw new Error('no button: ' + s.press);
    if (b.disabled) throw new Error('disabled: ' + s.press);
    fire(b, 'click');
  } else if (s.type) {
    const box = card(s.type[0]).all().find(n => n.tagName === 'INPUT');
    box.value = s.type[1];
    if (s.leave) fire(box, 'change'); else fire(box, 'keydown', { key: 'Enter' });
  } else if (s.drag) {
    const [from, onto, half] = s.drag;
    const dataTransfer = { data: {}, setData(k, v) { this.data[k] = v; }, setDragImage() {} };
    const grip = card(from).all().find(n => n.draggable === true);
    if (!grip) throw new Error('no grip: ' + from);
    fire(grip, 'dragstart', { dataTransfer });
    const target = card(onto), clientY = half === 'top' ? 10 : 90;
    fire(target, 'dragover', { dataTransfer, clientY });
    const marked = rows().filter(li => li.attrs['data-drop']).map(li => li.attrs['data-drop'] + ' ' + text(li, 'H2'));
    fire(target, 'drop', { dataTransfer, clientY });
    fire(grip, 'dragend', { dataTransfer });
    await settle();
    return Object.assign(prio(), { marker: marked });
  }
  await settle();
  return prio();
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
  if (setup.steps) {
    out.prio = [prio()];
    out.buttons = rows().length ? rows()[0].all().filter(n => n.tagName === 'BUTTON').map(n => [n.textContent, n.className, !!n.disabled]) : [];
    out.grips = rows().map(li => li.all().filter(n => n.draggable === true).map(n => n.tagName).join(''));
    for (const s of setup.steps) out.prio.push(await step(s));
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

    def draw(self, store, hash="#questions", choose=None, steps=None, fail=False):
        """What the built page shows, drawn in Node with a stand-in for the artifact database."""
        if not shutil.which("node"):
            self.skipTest("Node unavailable; the page's behavior tests need it")
        built = self.build()
        self.assertEqual(built.returncode, 0, built.stderr)
        setup = json.dumps({"store": store, "hash": hash, "choose": choose, "steps": steps, "failWrites": fail})
        proc = subprocess.run(["node", "-e", PAGE_JS, str(self.lane / "index.html"), setup],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])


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
        self.assertIn(f'<meta name="owner-inbox-core" content="1.2.0+{self.source}">', text)
        self.assertIn(f"Inbox core 1.2.0+{self.source}</footer>", text)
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


class OwnerInboxPriorityTests(InboxFixture):
    """The Priorities view: typed numbers, dragging, the Top and Bottom buttons, removing and putting back."""

    TITLES = ("Alpha", "Bravo", "Charlie", "Delta", "Echo")

    def store(self, ids=None, locked=(), removed=(), groups=None, done=(), legacy=False):
        priorities = {}
        for rank, title in enumerate(self.TITLES, 1):
            doc = {"title": title, "status": "done" if title in done else "open", "suggestedRank": rank}
            if groups and title in groups:
                doc["group"] = groups[title]
            priorities[title.lower()] = doc
        store = {"priorities": priorities}
        if ids is not None:
            order = {"ids": list(ids), "locked": list(locked), "at": "2026-01-01T00:00:00Z"}
            if not legacy:
                order["removed"] = list(removed)
            store["order"] = {"priorities": order}
        return store

    def own(self, **kwargs):
        return self.store(ids=[t.lower() for t in self.TITLES], **kwargs)

    def run_steps(self, store, *steps, fail=False):
        return self.draw(store, hash="#priorities", steps=list(steps), fail=fail)

    @staticmethod
    def numbered(*titles):
        return [f"{n} {title}" for n, title in enumerate(titles, 1)]

    @staticmethod
    def ids(*titles):
        return [title.lower() for title in titles]

    def test_typed_position(self):
        cases = [
            ("middle, Enter", {"type": ["Charlie", "2"]}, ("Alpha", "Charlie", "Bravo", "Delta", "Echo")),
            ("middle, leaving the box", {"type": ["Charlie", "4"], "leave": True},
             ("Alpha", "Bravo", "Delta", "Charlie", "Echo")),
            ("clamped high", {"type": ["Bravo", "99"]}, ("Alpha", "Charlie", "Delta", "Echo", "Bravo")),
            ("clamped low", {"type": ["Delta", "0"]}, ("Delta", "Alpha", "Bravo", "Charlie", "Echo")),
            ("clamped low, negative", {"type": ["Delta", " -3 "]}, ("Delta", "Alpha", "Bravo", "Charlie", "Echo")),
        ]
        for name, typed, order in cases:
            with self.subTest(name):
                seen = self.run_steps(self.own(), typed)["prio"]
                self.assertEqual(seen[0]["cards"], self.numbered(*self.TITLES))
                self.assertEqual(seen[1]["cards"], self.numbered(*order))
                self.assertEqual(seen[1]["saved"], {"ids": self.ids(*order), "locked": [], "removed": []})
                self.assertEqual(seen[1]["writes"], 1)
        # Not a number, or the card's own number (Charlie is 3, Echo is 5).
        for typed in ("abc", "", "  ", "2.5", "two", ["3", "5"], ["+03", "5 "]):
            with self.subTest(typed=typed):
                charlie, echo = typed if isinstance(typed, list) else (typed, typed)
                seen = self.run_steps(self.own(), {"type": ["Charlie", charlie]},
                                      {"type": ["Echo", echo], "leave": True})["prio"]
                # The box shows its old number again ("3 Charlie") and nothing is saved.
                for after in seen[1:]:
                    self.assertEqual(after["cards"], self.numbered(*self.TITLES))
                    self.assertEqual(after["writes"], 0)
                    self.assertEqual(after["saved"], seen[0]["saved"])

    def test_drag(self):
        seen = self.draw(self.own(), hash="#priorities", steps=[])
        self.assertEqual(seen["grips"], ["SPAN"] * 5)
        cases = [
            (["Alpha", "Delta", "bottom"], ["after Delta"], ("Bravo", "Charlie", "Delta", "Alpha", "Echo")),
            (["Echo", "Bravo", "top"], ["after Alpha"], ("Alpha", "Echo", "Bravo", "Charlie", "Delta")),
            (["Echo", "Alpha", "top"], ["before Alpha"], ("Echo", "Alpha", "Bravo", "Charlie", "Delta")),
        ]
        for drag, marker, order in cases:
            with self.subTest(drag=drag):
                after = self.run_steps(self.own(removed=["zulu"]), {"drag": drag})["prio"][1]
                self.assertEqual(after["marker"], marker)
                self.assertEqual(after["cards"], self.numbered(*order))
                self.assertEqual(after["saved"], {"ids": self.ids(*order), "locked": [], "removed": ["zulu"]})
                self.assertEqual(after["writes"], 1)
        for drag in (["Charlie", "Charlie", "top"], ["Charlie", "Bravo", "bottom"], ["Charlie", "Delta", "top"]):
            with self.subTest(drag=drag):
                after = self.run_steps(self.own(), {"drag": drag})["prio"][1]
                self.assertEqual(after["marker"], [])
                self.assertEqual(after["cards"], self.numbered(*self.TITLES))
                self.assertEqual(after["writes"], 0)

    def test_locked_group_moved_by_position(self):
        groups = {"Bravo": "Launch", "Charlie": "Launch"}
        cases = [
            ({"type": ["Charlie", "5"]}, ("Alpha", "Delta", "Echo", "Bravo", "Charlie")),
            ({"type": ["Bravo", "1"]}, ("Bravo", "Charlie", "Alpha", "Delta", "Echo")),
            ({"type": ["Echo", "2"]}, ("Alpha", "Echo", "Bravo", "Charlie", "Delta")),
            # Number 2 is inside the locked group: Alpha goes past it, as its ↓ button does.
            ({"type": ["Alpha", "2"]}, ("Bravo", "Charlie", "Alpha", "Delta", "Echo")),
            # Dropped on the group's second card: it lands at the group's nearer edge, never inside.
            ({"drag": ["Echo", "Charlie", "top"]}, ("Alpha", "Echo", "Bravo", "Charlie", "Delta")),
        ]
        for step, order in cases:
            with self.subTest(step=step):
                after = self.run_steps(self.own(locked=["Launch"], groups=groups), step)["prio"][1]
                self.assertEqual(after["cards"], self.numbered(*order))
                self.assertEqual(after["saved"], {"ids": self.ids(*order), "locked": ["Launch"], "removed": []})

    def test_remove_then_move_keeps_removed(self):
        seen = self.run_steps(
            self.own(),
            {"press": "Remove from your list: Charlie"},
            {"press": "Remove Charlie from your list"},
            {"type": ["Echo", "1"]},
            {"press": "Move to the bottom: Echo"},
        )["prio"]
        self.assertEqual(seen[1]["asking"], ["Charlie"])
        self.assertEqual((seen[1]["cards"], seen[1]["writes"]), (self.numbered(*self.TITLES), 0))
        self.assertEqual(seen[2]["asking"], [])
        self.assertEqual(seen[2]["cards"], self.numbered("Alpha", "Bravo", "Delta", "Echo"))
        self.assertEqual(seen[2]["count"], "4")
        self.assertEqual(seen[2]["removed"], "1 removed · |Show")
        self.assertEqual(seen[2]["saved"], {"ids": self.ids("Alpha", "Bravo", "Delta", "Echo"), "locked": [],
                                            "removed": ["charlie"]})
        self.assertEqual(seen[3]["saved"], {"ids": self.ids("Echo", "Alpha", "Bravo", "Delta"), "locked": [],
                                            "removed": ["charlie"]})
        self.assertEqual(seen[4]["saved"], {"ids": self.ids("Alpha", "Bravo", "Delta", "Echo"), "locked": [],
                                            "removed": ["charlie"]})
        self.assertEqual(seen[4]["writes"], 3)

    def test_keep_saves_nothing(self):
        seen = self.run_steps(self.own(), {"press": "Remove from your list: Charlie"}, {"press": "Keep Charlie"})["prio"]
        self.assertEqual(seen[2]["asking"], [])
        self.assertEqual(seen[2]["cards"], self.numbered(*self.TITLES))
        self.assertEqual(seen[2]["writes"], 0)

    def test_remove_one_card_of_a_locked_group(self):
        groups = {"Bravo": "Launch", "Charlie": "Launch"}
        after = self.run_steps(self.own(locked=["Launch"], groups=groups),
                               {"press": "Remove from your list: Bravo"}, {"press": "Remove Bravo from your list"})["prio"][2]
        self.assertEqual(after["cards"], self.numbered("Alpha", "Charlie", "Delta", "Echo"))
        self.assertEqual(after["saved"], {"ids": self.ids("Alpha", "Charlie", "Delta", "Echo"), "locked": ["Launch"],
                                          "removed": ["bravo"]})

    def test_remove_is_not_ordering(self):
        # With no order of the owner's own, removing a card leaves the order unset; new cards stay unplaced.
        after = self.run_steps(self.store(), {"press": "Remove from your list: Charlie"},
                               {"press": "Remove Charlie from your list"})["prio"][2]
        self.assertEqual(after["saved"], {"ids": [], "locked": [], "removed": ["charlie"]})
        self.assertEqual(after["cards"], self.numbered("Alpha", "Bravo", "Delta", "Echo"))

    def test_put_back(self):
        seen = self.run_steps(
            self.own(removed=["bravo"]),
            {"press": "Show the 1 removed card"},
            {"press": "Put back at the bottom: Bravo"},
        )["prio"]
        self.assertEqual(seen[0]["cards"], self.numbered("Alpha", "Charlie", "Delta", "Echo"))
        self.assertEqual(seen[0]["removed"], "1 removed · |Show")
        self.assertEqual(seen[1]["removed"], "1 removed · |Hide|Bravo|Put back")
        self.assertEqual(seen[2]["cards"], self.numbered("Alpha", "Charlie", "Delta", "Echo", "Bravo"))
        self.assertEqual(seen[2]["removed"], "")
        self.assertEqual(seen[2]["count"], "5")
        self.assertEqual(seen[2]["saved"], {"ids": self.ids("Alpha", "Charlie", "Delta", "Echo", "Bravo"),
                                            "locked": [], "removed": []})

    def test_removed_card_marked_done_leaves_the_removed_list(self):
        seen = self.run_steps(self.own(removed=["bravo", "delta"], done=["Delta"]))["prio"][0]
        self.assertEqual(seen["cards"], self.numbered("Alpha", "Charlie", "Echo"))
        self.assertEqual(seen["removed"], "1 removed · |Show")

    def test_order_document_without_removed(self):
        seen = self.run_steps(self.own(legacy=True), {"press": "Move down one: Alpha"})["prio"]
        self.assertEqual(seen[0]["cards"], self.numbered(*self.TITLES))
        self.assertEqual((seen[0]["count"], seen[0]["removed"]), ("5", ""))
        self.assertEqual(seen[1]["saved"], {"ids": self.ids("Bravo", "Alpha", "Charlie", "Delta", "Echo"),
                                            "locked": [], "removed": []})
        for removed in ("charlie", {"charlie": True}, [3, None, "", "charlie"]):
            with self.subTest(removed=removed):
                store = self.own()
                store["order"]["priorities"]["removed"] = removed
                seen = self.run_steps(store)["prio"][0]
                expected = ("Alpha", "Bravo", "Delta", "Echo") if isinstance(removed, list) else self.TITLES
                self.assertEqual(seen["cards"], self.numbered(*expected))

    def test_tab_count_leaves_removed_out(self):
        seen = self.run_steps(
            self.store(ids=self.ids("Echo", "Delta", "Charlie", "Bravo", "Alpha"), removed=["alpha", "bravo"]),
            {"press": "Use my suggested order"},
        )["prio"]
        self.assertEqual(seen[0]["cards"], self.numbered("Echo", "Delta", "Charlie"))
        self.assertEqual(seen[0]["count"], "3")
        self.assertIn("Next up: 1. Echo  ·  2. Delta  ·  3. Charlie  ", seen[0]["next"])
        self.assertEqual(seen[1]["cards"], self.numbered("Charlie", "Delta", "Echo"))
        self.assertEqual(seen[1]["saved"], {"ids": self.ids("Charlie", "Delta", "Echo"), "locked": [],
                                            "removed": ["alpha", "bravo"]})

    def test_top_and_bottom_are_buttons(self):
        seen = self.draw(self.own(), hash="#priorities", steps=[])
        self.assertEqual(seen["buttons"][:5], [["⤒ Top", "", True], ["↑", "", True], ["↓", "", False],
                                               ["⤓ Bottom", "", False], ["Remove", "remove", False]])

    def test_failed_save_leaves_the_list(self):
        seen = self.run_steps(
            self.own(),
            {"drag": ["Alpha", "Delta", "bottom"]},
            {"type": ["Charlie", "1"]},
            {"press": "Remove from your list: Charlie"},
            {"press": "Remove Charlie from your list"},
            fail=True,
        )["prio"]
        for after in seen[1:]:
            self.assertEqual(after["cards"], self.numbered(*self.TITLES))
            self.assertEqual(after["saved"], seen[0]["saved"])
        self.assertEqual(seen[1]["note"], "Couldn't save that move. Try again.")
        self.assertEqual(seen[4]["asking"], ["Charlie"])
        self.assertEqual(seen[4]["writes"], 3)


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
