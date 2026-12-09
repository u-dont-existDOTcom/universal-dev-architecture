# Owner Inbox core

`core.html` is the common Claude Artifact page, and `sync.py` reconciles an artifact with the lane's shared record. A lane keeps its settings, account table, artifact links, record and sync state in its own private repository. See [the owner Inbox pattern](../../patterns/owner-inbox-core.md) for how lanes adopt core refinements.

## Build a page

In a Git checkout of UDA and a separate checkout of the lane's repository, create `inbox.json` in the lane's Inbox folder. A minimal file is:

```json
{
  "title": "Project Inbox",
  "drafts_key": "project-inbox-drafts-v1"
}
```

Use the existing drafts key when migrating a page so that saved browser drafts remain available. Build with:

```sh
python3 templates/owner-inbox/build.py --core templates/owner-inbox --lane /path/to/lane/inbox
```

The default destination is the lane's `index.html`. Use `--out` to choose another path. Relative output paths are relative to the lane folder. The meta tag and footer show the core's semantic version and the full UDA commit that last changed `templates/owner-inbox/`. Build from the committed core so the version identifies the source used to build the page.

The built page is a whole HTML document, ready to publish as it is: `<!DOCTYPE html>`, the character set, the title, a `claude:search` line describing the page (it names no person and nothing from the record), the viewport line and a base style. Publish the built file itself; don't wrap it. Before core 1.1.0 the build was a fragment that began at `<title>`, and a lane that wrapped it in its own document must drop that step.

A question's `num` may be saved as text (`"474"`) or as a number (`474`). Write it as text. Either form shows on the card, open (`Question 474`) or decided (`Decided · question 474`), and reaches the "Copy my answers" line.

### Lane extensions

The optional `extensions` object has `inline` and `files` entries. The former maps slot names to short literal fragments. The latter lists files relative to the Inbox folder. For example:

```json
{
  "title": "Project Inbox",
  "drafts_key": "project-inbox-drafts-v1",
  "extensions": {
    "inline": {"layout_tab_count": "five"},
    "files": ["extensions/cards.css"]
  }
}
```

Start each file and each subsequent fragment with a line such as `/* inbox: css_cards */`. Everything after that line up to the next marker or end of file is inserted verbatim into that slot. Preserve newlines and indentation around the insertion. A slot may be supplied only once across the settings and files. The builder refuses unknown slots and missing files.

| Slot | Insertion point |
| --- | --- |
| `tab_links` | Navigation links before Archive |
| `css_root`, `css_system_dark`, `css_manual_dark`, `css_cards` | Light variables, each dark mode, and card styles |
| `view_names`, `view_state`, `view_code`, `render_view` | View names before Archive, local state, functions before the render function, and view dispatch |
| `counts`, `summary`, `tools`, `watches` | Tab count code, summary expression, tool text branch, and database subscriptions |
| `sync_status` | Status text assignment when a sync timestamp is available |
| `layout_tab_count`, `priority_notes`, `sync_notes`, `draft_notes`, `question_notes`, `reply_notes`, `answer_copy_notes` | Lane-specific comments, if needed to preserve a migrated page's source |
| `question_example` | Example question and choice shown in the Questions tab's tool text |

Extensions are trusted lane code and can see everything the artifact page can see. Keep them inside the lane repository. Change shared code only through a UDA pull request. Bump the semantic version in `build.py` when the core's behavior or extensions contract changes. Put lane-only features in the lane's extensions and rebuild `index.html` from source.

## Record model

The lane's `db/<collection>/<doc>.json` mirrors the artifact database, one JSON object per document.

- **Claude writes `items/*` and `priorities/*`.** Write each new or changed document to the record first with `updatedAt`, then sync. `items/*` holds questions, to-dos, answers and comment drafts. The sync imports a document found only in the artifact. If both copies changed since the last sync, the later `updatedAt` wins.
- **The owner writes `state`, `choices`, `todo`, `comments`, `replies` and `order`.** The page stamps each with `at`. The later `at` wins.
- **`meta/*` is per artifact.** It is excluded from the shared record. The sync updates `meta/sync` on the current artifact with the timestamp and optional label.
- **`sync-state/<account>.json`** records the documents last held by the named Inbox, so the next sync can tell which side changed.

A multipart question lists every option of every part in `options`, keyed `1a`, `1b`, `2a` and so on. Put `partTitle` on each part's first option and `recommended: true` on the recommended option. The page presents each part's options and can choose all recommended options. An answer in `choices/<id>` has the shape `{choice: "1a 2b 3a", parts: {"1": "a", ...}}`. Single-part questions can use `a`, `b`, `c`. Replies arrive as `replies/<id>--<ms>` with `item`, `text`, and `part` when the reply targets a part. Read `part` before acting on a reply.

### Priorities

`priorities/<id>` has `title`, `why`, `facts`, `suggestedRank`, `suggestion`, `status` (`open` or `done`), `links`, `updatedAt`, and optional `group` and `needs`. Keep it current each turn. Add new work, mark finished work done, and explain suggested moves or grouping in `suggestion`. Use `needs` for the IDs of prerequisites and explain dependencies in `facts`. Refer to work by name in owner-facing text.

The page writes `order/priorities` with `ids`, `locked`, `removed` and `at`, all three lists on every write. A document saved before core 1.2.0 has no `removed` and reads as none removed. Work from the top of the owner's order and use `suggestion` to propose changes. A group lock keeps its cards together and inserts new group members with the rest of the group. Priority replies use `replies/<priorityId>--<ms>`.

The owner moves a card with its buttons (`⤒ Top`, `↑`, `↓`, `⤓ Bottom`), by typing a new number in its number box, or by dragging its grip. Each move is one save, and a locked group moves whole. `Remove`, after an inline confirmation, adds the card's ID to `removed`: the card leaves the list and its count, and the page never deletes a priority document. Under the list, "N removed · Show" lists the removed cards that are still open, each with `Put back`, which takes the ID out of `removed` and places the card at the bottom (at the end of its group when the group is locked).

Each turn, read `order/priorities.removed`. Close each listed card that is still open: set its `status` to `done` and, if the owner gave a reason (a reply on the card or in chat), put it in the card's `facts`. Never re-open a removed card without the owner's word. Re-opening one does not bring it back while its ID stays in `removed`; the owner's `Put back` does.

## Sync an artifact

1. Fast-forward the private record checkout. At the Inbox step, compare the published page's core version with UDA's. If older, rebuild the lane page, publish from the built file to the account's active Inbox, and record the update. Use the lane's account or sharing instructions to identify the active Inbox.
2. Use ArtifactData `list` with `query: {"limit": 1000}` and the same new, empty `out_dir` for the eight shared collections and `meta`. Leave extension-specific collections to the lane's own procedure.
3. Update the shared record for this turn, including items and priorities the lane wrote or changed.
4. Run the plan using the lane's Inbox folder and current sync key:

   ```sh
   python3 -I "$UDA_CORE/sync.py" --lane "$LANE_INBOX" plan --account "$ACCOUNT" \
     --export "$EXPORT" --transcript "$TRANSCRIPT" --label "$LABEL"
   ```

   `UDA_CORE` points to UDA's `templates/owner-inbox`. If the transcript is unavailable, supply `--versions` with a JSON object mapping `collection/doc_id` to the version returned by the export. Act on the owner actions the plan reports.
5. Put a copy of `db/` where ArtifactData can read it. Apply the batches in `$EXPORT/plan.json`, pointing each `file_path` at that copy.
6. After all writes succeed, record the result:

   ```sh
   python3 -I "$UDA_CORE/sync.py" --lane "$LANE_INBOX" done --account "$ACCOUNT" \
     --plan "$EXPORT/plan.json"
   ```

7. Commit and push the changed record and sync state to the private repository. If the lane uses separate artifacts, an action reaches another Inbox when a session imports it into the record and a session using the other Inbox applies it there.
