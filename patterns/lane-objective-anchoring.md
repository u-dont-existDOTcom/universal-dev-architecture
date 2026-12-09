# Lane objective anchoring

## Status

Current universal pattern. Origin: **OWNER** report, 2026-12-07: "there's also another prob with UDA (or idk if UDA can fix it) but esp with GPT it is often drifting into the wrong context, i think i saw that sometimes also with claude. like it starts thinking it's working on what another lane isworking on". He pasted a GPT reply that, by its own account, had made a separate project the organizing example of a general methodology lane because both used the same statistical method, had written that framing into the lane's memo, plan and pull request description, and had declared the work complete. The mechanism and the rule below are the assistant's design for his report. Owner requirement: `docs/requirements/2026-12-07-lane-objective-anchoring.owner-requirement.json`.

## Problem

An owner runs several lanes at once, often in the same repositories, the same chat project and the same memory. A session sees material from neighbouring lanes: memory entries, other chats a chat product surfaces, other branches, other lanes' checkpoints and handoff notes. When that material is close in topic (the same method, repository or vocabulary), a session can let it define the work: it takes over the other lane's objective, organizing example or next step, and writes that framing into this lane's files.

Causal mechanism:

- **No anchor is re-read.** The lane's objective sits in early chat turns, which long contexts and compaction weaken, while retrieved neighbouring material is recent and specific.
- **Similarity is read as membership.** A shared method or term makes material useful as a reference; it does not make it part of this lane.
- **Shared surfaces carry no lane label.** Memory and cross-chat reference do not say which lane a fact came from.
- **Writes make the drift durable.** Once the drift is in the lane's files, the next session reads it back as this lane's state.

## Rule

1. **Each lane states its objective where every session reads it.** The lane's checkpoint or handoff note opens with a lane card: the lane's name; its objective in the owner's own words; what it covers; and the neighbouring lanes it is not, each with one line on how it differs. A lane without a card writes one on its next turn from the owner's words, and asks him only when his words don't settle the objective.
2. **Re-anchor at each turn start, after compaction or a resume, and before writing to the lane's files.** Read the card and check that the request, the plan and the next step serve its objective. When the owner's message seems to belong to another lane, ask which lane he means rather than switching.
3. **Material from another lane is a labeled reference, never the frame.** Name the lane that memory, another chat, another branch or another lane's files came from. That material can inform the work as an example or a method source. It becomes this lane's objective, organizing example, scope, acceptance criterion or next step only when the owner says so. Overlap in topic is not membership.
4. **Check writes against the card.** Before writing a checkpoint, memo, plan, pull request description or other lane file, check that it serves the card's objective and presents no other lane's material as this lane's. Write only to this lane's branches and paths.
5. **When the owner corrects a drift,** fix what the drift wrote, add the other lane to the card's list of lanes this one is not, with his words, and tell him which files were written under the wrong frame. A completion claim made under the wrong frame is withdrawn until the work is checked against the card.

## Bounds

- Cross-lane learning stays welcome when it is labeled; this rule does not forbid reading other lanes.
- It adds no gate. It adds an owner question only when the lane is genuinely unclear.
- It reaches only sessions that load UDA. Chat products' memory and cross-chat reference sit outside the repository; keeping lanes in separate chat projects, where a product allows it, reduces what leaks in, and is the owner's setting.
- A static test proves the text and routing, not that sessions stop drifting (WORKFLOW_ONLY).

## Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)

The lane was the owner's general AskRigor research-methodology work: how AskRigor should expose the many defensible ways to analyse a study, show how those choices change conclusions, and avoid treating preregistration as proof of objectivity. A GPT chat in that lane made his separate KCOR validation project its organizing example, because both use multiverse analysis. By its own account it then removed the KCOR references from the memo, corrected the plan and the pull request description, and withdrew its claim that the synthesis was complete. Under this rule the lane card would have named the KCOR validation as a lane this one is not, and the write check would have caught the framing before it reached the memo.
