#!/usr/bin/env python3
"""Build an owner Inbox page from a UDA template and a lane's settings."""

import argparse
import html
import json
from pathlib import Path
import re
import subprocess


CORE_VERSION = "1.1.0"
TOKEN = re.compile(r"@@INBOX:([^@\r\n]+)@@")
SECTION = re.compile(r"^/\* inbox: ([^\r\n]+) \*/\n", re.MULTILINE)
DEFAULT_SLOTS = {
    "layout_tab_count": "five",
    "css_root": "",
    "css_system_dark": "",
    "css_manual_dark": "",
    "css_cards": "",
    "tab_links": "",
    "priority_notes": "",
    "sync_notes": "",
    "draft_notes": "",
    "view_names": "",
    "view_state": "",
    "question_notes": "",
    "reply_notes": "",
    "answer_copy_notes": '  // Copy my answers formats the open choices for pasting into chat.\n',
    "question_example": "12a",
    "view_code": "",
    "counts": "",
    "sync_status": '      syncedEl.textContent = "Last synced " + when(sync.at) + ".";\n',
    "summary": "",
    "tools": "",
    "render_view": "",
    "watches": "",
}


def read_text(path):
    return path.read_bytes().decode("utf-8")


def core_version(core):
    source = subprocess.run(
        ["git", "-C", str(core), "log", "-1", "--format=%H", "--", "."],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", source):
        raise ValueError("the core needs a committed source in a UDA checkout")
    return f"{CORE_VERSION}+{source}"


def read_extension(lane, name):
    path = (lane / name).resolve()
    if Path(name).is_absolute() or not path.is_relative_to(lane):
        raise ValueError(f"extension path must be inside the lane folder: {name}")
    source = read_text(path)
    sections = list(SECTION.finditer(source))
    if not sections or sections[0].start() != 0:
        raise ValueError(f"extension must start with a slot marker: {name}")
    ends = [section.start() for section in sections[1:]] + [len(source)]
    return [(section[1], source[section.end():end]) for section, end in zip(sections, ends)]


def build(core, lane):
    config = json.loads(read_text(lane / "inbox.json"))
    if not isinstance(config, dict) or config.keys() - {"title", "drafts_key", "extensions"}:
        raise ValueError("inbox.json accepts title, drafts_key and extensions")
    for key in ("title", "drafts_key"):
        if not isinstance(config.get(key), str) or not config[key].strip():
            raise ValueError(f"inbox.json requires a nonempty {key}")

    extensions = config.get("extensions", {})
    if not isinstance(extensions, dict) or extensions.keys() - {"inline", "files"}:
        raise ValueError("extensions accepts inline and files")
    inline = extensions.get("inline", {})
    files = extensions.get("files", [])
    if not isinstance(inline, dict) or not isinstance(files, list):
        raise ValueError("extensions.inline must be an object and extensions.files a list")

    fragments = list(inline.items())
    for name in files:
        if not isinstance(name, str) or not name:
            raise ValueError("each extensions.files entry must name a file")
        fragments.extend(read_extension(lane, name))

    template = read_text(core / "core.html")
    template_slots = set(TOKEN.findall(template))
    slots = {
        **DEFAULT_SLOTS,
        "title": html.escape(config["title"]),
        "drafts_key": json.dumps(config["drafts_key"]).replace("<", r"\u003c"),
        "version": core_version(core),
    }
    provided = set()
    for name, value in fragments:
        if name not in DEFAULT_SLOTS or name not in template_slots:
            raise ValueError(f"unknown extension slot: {name}")
        if name in provided:
            raise ValueError(f"extension supplies the same slot twice: {name}")
        if not isinstance(value, str):
            raise ValueError(f"extension slot must be text: {name}")
        slots[name] = value
        provided.add(name)

    unknown = template_slots - slots.keys()
    if unknown:
        raise ValueError(f"unknown core slot: {', '.join(sorted(unknown))}")
    return TOKEN.sub(lambda match: slots[match[1]], template).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--lane", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("index.html"),
                        help="destination, relative to the lane folder unless absolute")
    args = parser.parse_args()
    lane = args.lane.resolve()
    try:
        page = build(args.core.resolve(), lane)
        (lane / args.out).write_bytes(page)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"refused: {error}\n")


if __name__ == "__main__":
    main()
