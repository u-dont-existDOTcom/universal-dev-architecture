#!/usr/bin/env python3
"""Plan synchronization between an owner Inbox artifact and its lane's shared record.

Run with python3 -I sync.py --lane INBOX_FOLDER. The shared record is
INBOX_FOLDER/db/<collection>/<doc>.json. A lane may use a shared artifact or
keep a separate artifact for each account.

  plan --account <first|second> --export DIR [--transcript FILE]
      DIR contains the ArtifactData export at DIR/<collection>/<doc>.json.
      Import changes into the shared record and write DIR/plan.json with the
      writes for this artifact. Updating an existing document requires its
      version, from the current transcript or a --versions JSON file.
  done --account <first|second> --plan DIR/plan.json
      After all writes succeed, record what this Inbox now holds.

The lane writes items and priorities to the record first. A Claude-owned
document found only in the artifact is imported. If both copies changed, the
later updatedAt wins. The owner controls state, choices, todo, comments,
replies and order; the later at wins. Metadata is per artifact.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

CLAUDE = ("items", "priorities")
OWNER = ("state", "choices", "todo", "comments", "replies", "order")
COLLECTIONS = CLAUDE + OWNER
DOC_ID = re.compile(r"^[A-Za-z0-9_\-.~:@+]{1,200}$")
BATCH = 50


def sha(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def read_tree(root):
    """{path: data} for root/<collection>/<doc>.json, the collections above only."""
    docs = {}
    for col in COLLECTIONS:
        d = os.path.join(root, col)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if not name.endswith(".json"):
                continue
            doc = name[:-5]
            if not DOC_ID.match(doc):
                sys.exit(f"refused: {col}/{name} is not a document id")
            with open(os.path.join(d, name), encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                sys.exit(f"refused: {col}/{name} is not a JSON object")
            docs[f"{col}/{doc}"] = data
    return docs


def write_doc(path, data):
    col, doc = path.split("/", 1)
    os.makedirs(os.path.join(DB, col), exist_ok=True)
    with open(os.path.join(DB, col, doc + ".json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def versions_from(transcript, export):
    """Each exported file's version, from the ArtifactData list results this session's transcript holds."""
    found = {}
    if not transcript:
        return found
    export = os.path.abspath(export)
    pat = re.compile(r'version (\d+)\s+"(' + re.escape(export) + r'/[^"]+\.json)"')
    # A long listing names its first documents with their paths, then the rest as "id" version pairs.
    head = re.compile(r'saved as JSON files under "' + re.escape(export) + r'/([^"]+)"')
    rest = re.compile(r'more saved documents, at <that directory>/<doc_id>\.json each \(id, version\): (.*?)\]', re.S)
    pair = re.compile(r'"([A-Za-z0-9_\-.~:@+]{1,200})" (\d+)')
    with open(transcript, encoding="utf-8") as f:
        for line in f:
            if export not in line:
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            content = (o.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for c in content:
                if not isinstance(c, dict) or c.get("type") != "tool_result":
                    continue
                body = c.get("content")
                text = body if isinstance(body, str) else "".join(
                    x.get("text", "") for x in body if isinstance(x, dict)) if isinstance(body, list) else ""
                for m in pat.finditer(text):
                    rel = os.path.relpath(m.group(2), export)[:-5]
                    found[rel.replace(os.sep, "/")] = int(m.group(1))
                h, r = head.search(text), rest.search(text)
                if h and r:
                    for doc, version in pair.findall(r.group(1)):
                        found[f"{h.group(1)}/{doc}"] = int(version)
    return found


def load_state(account):
    p = os.path.join(STATE_DIR, account + ".json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_state(account, state):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, account + ".json"), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, sort_keys=True)
        f.write("\n")


def stamp(data, key):
    v = data.get(key)
    return v if isinstance(v, str) else ""


def plan(args):
    mirror = read_tree(DB)
    inbox = read_tree(args.export)
    last = load_state(args.account)
    versions = versions_from(args.transcript, args.export)
    if args.versions:
        with open(args.versions, encoding="utf-8") as f:
            versions.update(json.load(f))
    writes, copied, owner_news = [], [], []
    for path in sorted(set(mirror) | set(inbox)):
        col = path.split("/", 1)[0]
        m, e = mirror.get(path), inbox.get(path)
        if e is not None and m == e:
            continue
        if m is None:
            write_doc(path, e)
            copied.append(path)
            mirror[path] = e
            if col in OWNER:
                owner_news.append(path)
            continue
        if e is not None:
            if col in CLAUDE:
                inbox_changed = sha(e) != last.get(path)
                mirror_changed = sha(m) != last.get(path)
                take_inbox = inbox_changed and (not mirror_changed or stamp(e, "updatedAt") > stamp(m, "updatedAt"))
            else:
                take_inbox = stamp(e, "at") > stamp(m, "at")
            if take_inbox:
                write_doc(path, e)
                copied.append(path)
                mirror[path] = e
                if col in OWNER:
                    owner_news.append(path)
                continue
        entry = {"op": "set", "collection": col, "doc_id": path.split("/", 1)[1],
                 "file_path": os.path.join(DB, col, path.split("/", 1)[1] + ".json")}
        if e is not None:
            if path not in versions:
                sys.exit(f"refused: {path} exists in this Inbox but its version isn't in the transcript; "
                         "list the collection with out_dir again in this session")
            entry["if_version"] = versions[path]
        writes.append(entry)
    for path, data in inbox.items():
        if mirror.get(path) == data:
            last[path] = sha(data)
    save_state(args.account, last)
    now = args.now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta = {"op": "set", "collection": "meta", "doc_id": "sync",
            "data": {"at": now, "label": args.label or ""}}
    if "meta/sync" in versions:
        meta["if_version"] = versions["meta/sync"]
    batches = [writes[i:i + BATCH] for i in range(0, len(writes), BATCH)]
    if batches and len(batches[-1]) < BATCH:
        batches[-1].append(meta)
    else:
        batches.append([meta])
    out = {"account": args.account, "batches": batches, "copied_into_record": copied,
           "owner_actions_new_here": owner_news,
           "written": [f'{w["collection"]}/{w["doc_id"]}' for b in batches for w in b if w["collection"] != "meta"]}
    with open(os.path.join(args.export, "plan.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(f"copied into the record: {len(copied)}; writes for this Inbox: {len(writes)} in {len(batches)} batch(es)")
    for p in owner_news:
        print("owner action seen here:", p, json.dumps(mirror[p], ensure_ascii=False)[:300])
    print("plan:", os.path.join(args.export, "plan.json"))


def done(args):
    with open(args.plan, encoding="utf-8") as f:
        p = json.load(f)
    if p.get("account") != args.account:
        sys.exit("refused: this plan is for the other account")
    mirror = read_tree(DB)
    last = load_state(args.account)
    for path in p.get("written", []):
        if path in mirror:
            last[path] = sha(mirror[path])
    save_state(args.account, last)
    print(f"recorded {len(p.get('written', []))} document(s) as now in the {args.account} Inbox")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lane", required=True, help="lane Inbox folder containing db/ and sync-state/")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("plan")
    a.add_argument("--account", required=True, choices=("first", "second"))
    a.add_argument("--export", required=True)
    a.add_argument("--transcript")
    a.add_argument("--versions", help='a JSON file {"<collection>/<doc>": version}, as a list result gave them')
    a.add_argument("--label", help="what the Inbox's header calls this account, such as 'second Claude account'")
    a.add_argument("--now")
    b = sub.add_parser("done")
    b.add_argument("--account", required=True, choices=("first", "second"))
    b.add_argument("--plan", required=True)
    args = ap.parse_args()
    global DB, STATE_DIR
    DB = os.path.join(os.path.abspath(args.lane), "db")
    STATE_DIR = os.path.join(os.path.abspath(args.lane), "sync-state")
    {"plan": plan, "done": done}[args.cmd](args)


if __name__ == "__main__":
    main()
