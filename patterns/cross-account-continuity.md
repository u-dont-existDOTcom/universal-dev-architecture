# Cross-account continuity

## Status

Current universal pattern. Origin: **OWNER**, 2026-10-10. A Claude session working in one of the owner's accounts could not open a workstream's owner questions page, a Claude artifact published from his other account, and found no copy of it in Git. The owner asked that anything that should continue between accounts be stored clearly in GitHub, and that the continuation handoff always be kept in his local handoff folder. Owner requirement: `docs/requirements/2026-10-10-cross-account-continuity.owner-requirement.json`. This pattern extends **Usage limits and account switches** in `patterns/context-compaction-resilience.md`, which already requires that a fresh session in any account can resume from durable state.

Updated by the **OWNER**, 2026-12-07: the handoff notes move from the folder on his laptop to a folder in GitHub. A web chat had worked in a copy of a repository on his laptop, left its files uncommitted there, and restarted its task on GitHub without them after he told it to stop using the laptop. Asked whether to keep the notes in GitHub as well, he answered "handoff notes on gh also sure why not idk is there a reason they have to be on my laptop?". There was none that GitHub doesn't cover: the laptop folder was reachable only by sessions with access to his computer, while a private repository is reachable from every account and device. Owner requirement: `docs/requirements/2026-12-07-handoff-notes-in-github.owner-requirement.json`.

## Problem

Some surfaces keep state for one account only. A Claude artifact can be read and republished only from the account that published it; chats, project memory, scheduled tasks and scratch folders also stay with their account. When the owner continues in another account, a session there cannot see what lives only on those surfaces. On 2026-10-10 a workstream's owner questions page existed only as an artifact in the other account. The new session could not read the owner's earlier answers or put its next question on the page, so it asked in chat.

The same holds for one computer. A file that exists only on the owner's laptop, whether a handoff note or work left uncommitted in a local copy of a repository, is invisible to every session that cannot reach the laptop, and is lost if the laptop copy is cleaned up.

## Rule

1. **Git holds everything a successor needs.** Anything a session in another account needs to continue the work is stored in GitHub, at a path the project's bootstrap or checkpoint names. That includes the current-state checkpoint, open obligations, the owner's decisions in his own words, and the owner questions page (`OWNER-QUESTIONS.md`, `patterns/owner-questions-page.md`). An artifact, chat, memory, scheduled task or scratch file can show this state or speed work up, but it is never the only copy. Update the Git copy first, then the view.
2. **Private state goes in a private repository.** A file in a public repository is public. When the state holds the owner's private details, such as paths to his key files, account or server details, or his own research goals, store it in a private repository of his, and record where it is in the handoff note and the private checkpoint. Never record the value of a secret anywhere; record only where the secret is kept.
3. **One handoff note per line of work, in the owner's handoff folder in GitHub.** The folder is in a private repository of his, not on his computer (owner, 2026-12-07). Each session doing ongoing work keeps one note there, named after the work, not the session. The note says:
   - what is running and what is waiting;
   - where the durable files are: repositories, paths and branches;
   - what comes next, and any open owner question;
   - which account and session wrote it;
   - a one-line resume instruction that works from any account.

   The note points to the checkpoint and the rest of the Git state; it does not replace them. A session that starts a new line of work adds its note to the folder's index. A session whose line still has its note only in the old folder on the owner's computer copies it into the GitHub folder on its next turn and works from the GitHub copy; it deletes nothing on the computer.
4. **Before the turn ends,** the Git copy and the handoff note are both current. Work in a local working copy, on the owner's computer or anywhere else, counts as saved only once it is committed and pushed: an uncommitted file or an unpushed commit is the only copy, and no other session can see it. A session that cannot reach a view owned by another account says so, updates the Git copy, and gives the owner the Git link. The next session in the account that owns the view republishes it from the Git copy.
5. **One `GH handoff:` line ends every reply (owner rule).** The owner's standing preference asks for the one-line handoff for his other account at the end of each turn. On 2026-11-08 he reported that new chats still left it out ("new chats are still not giving me the account handoff line at the end for some reason"). On 2026-11-27 he reported the opposite problem ("why am i getting two github handoff lines with every turn?"): a lane whose handoff lives in GitHub ended with a resume line and a `GH handoff:` line that linked the same file. Since 2026-12-07 every handoff note is a GitHub file (rule 3), so the resume line always links GitHub and is always the `GH handoff:` line itself. So in his project work every final answer, a new chat's first turn included, ends with one line:
   - **Open work:** `GH handoff: Continue my <work name> work: read <link to the handoff note or checkpoint> — Next: <one specific safe action>`. Completed work uses that pattern's `Closed:` form (its rule 3). Its `Next` reflects the current verified state, not only the linked file's, and a failed save is named in the same line. Any step the next session takes first goes in its `Next`, and anything it needs for that step is reachable from the linked file.
   - **Nothing verifiable:** when neither the note nor a checkpoint can be saved or verified this turn, the line is that pattern's link-free line, which names what failed.
   - **Never a second line.** No separate resume line comes before it, and never two lines that link the same file.

   What the `GH handoff:` line links, and what it says when nothing can be verified, follow that pattern's rules 2 to 5. A self-contained answer, such as a translation or a quick fact, needs no line.

## Bounds

- This adds no gate and grants no authority. It sets where state lives.
- A Git copy or handoff note records state; it does not make a decision or an approval valid. Approvals still come from the owner, in the session that acts on them.
- Rule 4 does not forbid working in a local copy; it says when that work counts as saved.
- No repository rule reaches a session that never loaded UDA.

## Reference implementation (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)

From 2026-12-07 the owner's handoff folder is `handoffs/` in his private `owner-pages` repository, which `patterns/worker-directive-delivery-and-chat-output-budget.md` already names for handoff files he opens. Its `README.md` holds the index table (work, note, writer). A session in either of his accounts reaches it through GitHub, without his laptop. Until 2026-12-07 the folder was `~/claude-acceptance-transfer/handoffs/` on his laptop; notes still there are copied over by their lines' sessions under rule 3. Each reply in open work ends with the one line: "GH handoff: Continue my <work name> work: read <link to the note in owner-pages> — Next: <the next action as of now>".
