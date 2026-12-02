# Worker Directive Delivery and Chat Output Budget

**Status:** REQUIRED OWNER CORRECTION  
**Date:** 2026-09-10  
**Scope:** Universal across repositories and development workflows unless a current project-specific requirement explicitly overrides it.

## Scope correction (owner, 2026-09-24)

The owner reported that this rule was being ignored. Two takeover handoffs from Mission Control chats (about 17,000 and 12,000 characters) were pasted inline, so the owner had to copy them by hand. Both were already over this pattern's own fallback threshold. The rule did not fail on its threshold; it failed to activate:

- root `AGENTS.md` routed it only from the Chat/Work routing section as "Worker handoffs follow ...";
- the rule graph trigger was "Worker execution is selected";
- a chat-to-chat takeover or continuation packet, a handoff to Claude, or a long status report did not look like a "worker handoff", so the rule never fired.

The output-budget part of this pattern therefore applies to **every reusable long output, on every turn, on every surface, for every recipient**: Codex/Work directives, handoffs or takeover/continuation packets for another Chat, Claude, Codex or any other agent, plans, diagnoses and reports meant to be reread. Root `AGENTS.md` now states it in the per-turn invariants, next to the timestamp rule, so it does not depend on task triage to activate.

Before sending a turn, check its length. If reusable content is over the threshold below, move it into a file and send only the short orientation described under "Owner-facing response shape". If the surface genuinely cannot create a file, try the available file or artifact tool first. Only then fall back to inline text, and say which tool failed.

## Problem

A reasoning chat can correctly decide that Codex/Work should perform the next execution step yet still stop after explaining what the worker ought to do. That leaves the owner to ask a second time for the actual worker instructions.

A separate failure mode is to paste a very large implementation brief, migration plan, review packet, or worker directive directly into chat. That bloats scrollback, slows owner review, obscures decisions, and makes later conversation recovery harder.

A third failure mode is to package a correct directive inside a ZIP, folder, or multi-file bundle but deliver only the artifact itself. The worker can see files but is not told which file is authoritative, what to execute, or when to stop, so it has to ask the owner what to do with the packet.

All three are completion failures. The first omits the executable next artifact; the second delivers it through the wrong owner-facing surface; the third delivers the payload without its invocation contract.

## Controlling rule

**When the next concrete action belongs to Codex/Work, the reasoning chat must deliver the runnable execution directive in the same turn. Do not stop at meta-commentary about what the worker should do.**

If direct handoff is available and appropriate under the current Chat/Work routing policy, perform the handoff with the complete bounded directive. If direct handoff is unavailable, declined, or the owner intends to paste the directive into an existing worker, deliver a complete ready-to-run instruction artifact.

When the directive is packaged inside an archive, folder, or multi-file artifact, artifact delivery alone does not satisfy this rule. The same handoff must also include a concise launch instruction naming the authoritative entrypoint and the action the worker should perform with it.

The owner must not have to send a follow-up such as:

```text
give instructions for codex
what should I tell the worker?
put that into a prompt
what do you want it to do with that packet?
```

after the reasoning chat has already selected worker execution as the next step.

This rule does not transfer reasoning authority to Codex. Chat still owns methodology, architecture, strategy, substantive judgment, and directive composition under the existing Chat-led reasoning / Codex-execution rules.

### Detail of GPT work handoffs (owner, 2026-12-01 and 2026-12-02)

Owner, 2026-12-01: "make sure if there's substantial work to be done you always give me work handoffs for GPT to do it (but you do the more complex reasoning and review)". Owner, 2026-12-02, on instructions one lane wrote and another lane's brief ones: "i liked how detailed your instructions were". For this owner, substantial execution (builds, fix rounds, deploys, multi-file mechanical changes) goes to GPT as a work handoff file the lane gives him; the lane keeps the design, the review, the owner's questions and the merges.

A handoff that names a task and a link is too thin: GPT starts without the lane's context and guesses. Each handoff is a file the owner can open (for example in the private owner-pages repository), and it carries:

1. **Who and where:** the executor (Work mode, or Codex on the owner's machine when it needs his files, his server or a private repository) and why; the repository, branch and checkout; the exact starting state (head commit, what moved on the base since).
2. **The goal and its authority:** one paragraph, with the owner's decision it carries (question number, date, his words).
3. **Each change as its own item:** the problem, with file and line pointers and the reviewer's finding where there is one; the fix; and the tests that must fail without it.
4. **Do not:** the scope limit, the live systems not to touch, how secrets are handled (never printed or committed), no merge, and no model calls unless the job is one.
5. **Phases and stops:** before any irreversible or outward step (a deploy, a server change, a merge, a publication), a stop with a report for the lane's review, and the exact words the owner gives GPT to continue.
6. **Verification:** the commands exactly as to run them, with known flaky or environment-bound tests named.
7. **The report:** where to write it, and what it lists: head commit, for each item what changed and which tests pin it, test counts, each check by name, and what could not be done.

Length follows the job: a one-line fix stays short. But no part is dropped for a consequential change, and the lane reviews GPT's report against these parts before anything merges or goes live.

## Same-turn worker-handoff closure

Before ending a turn in which Codex/Work execution is the selected next action, verify one of these terminal conditions:

1. **DIRECT_HANDOFF_COMPLETE** — the exact bounded directive was actually sent through the supported handoff surface; or
2. **OWNER_RUNNABLE_DIRECTIVE_DELIVERED** — the complete directive was delivered to the owner in a directly usable form, including any required packet launch instruction and, for ChatGPT-to-Work handoffs, the exact originating Chat title/URL plus receipt-backlink requirement; or
3. **HANDOFF_BLOCKED** — a real capability, permission, safety, authority, or owner-decision boundary prevents delivery, and the blocker is stated explicitly.

The following are nonterminal:

- describing what Codex should do;
- listing proposed worker requirements without packaging them for execution;
- saying a worker prompt can be provided later;
- offering to create instructions instead of creating them;
- giving only a repository path to instructions the owner must reconstruct;
- delivering a partial prompt whose missing details remain in surrounding chat prose;
- launching a ChatGPT Work handoff without the resolvable originating Chat URL when that source URL is available;
- attaching or linking a ZIP, folder, or multi-file packet without saying which file is the controlling entrypoint and what the worker should do with it.

If the reasoning chat already has enough information to compose the directive, asking the owner whether they want the directive is unnecessary friction.

## Packaged directive launchability

A ZIP, folder, multi-file packet, or attached bundle is not runnable merely because it contains a correct directive somewhere inside it.

When delivering such a package to Codex, Work, or another execution worker, the same owner-facing handoff must state, as applicable:

- what the package is for;
- which file is the authoritative execution entrypoint;
- whether an orientation/README file should be read first;
- the exact action to take with the entrypoint, for example `execute WORK-TASK.md as the controlling task directive`;
- which companion files are inputs, reference-only, or intentionally handled by another worker and therefore must not be executed by this worker;
- the expected terminal receipt or stop condition.

The launch instruction may be short and remain outside the artifact. It must not require the worker to infer intent from filenames, inspect the package open-endedly to guess the task, or ask the owner what to do with the attachment.

A package plus a download/attachment link without this invocation instruction is **not** `OWNER_RUNNABLE_DIRECTIVE_DELIVERED`.

## Directive completeness

A ready-to-run directive must contain enough context for the worker to execute without reconstructing requirements from prior conversation.

For nontrivial work, include as applicable:

- originating Chat title and exact source conversation URL, plus an explicit instruction that every final Work receipt echo them as an owner-clickable backlink;
- target repository/project and canonical source of truth;
- exact objective and intended outcome;
- current/frozen state or baseline that must be preserved;
- allowed scope;
- forbidden changes/actions;
- required implementation behavior;
- required validation/tests;
- required artifacts/evidence;
- stop/review/invalidation conditions;
- completion deliverables;
- for repository output that another worker/coordinator must integrate: the publication contract from `patterns/worker-github-publication-and-recovery.md` (remote branch/destination, owned paths, publication authority, fallback transport, verification, and integrator);
- any explicit nonclaims or interpretation limits.

Use existing canonical directive templates where the workflow requires them. This pattern governs owner-facing delivery, not a competing machine schema.

## Chat output budget

**Large reusable operational payloads belong in artifacts, not in chat scrollback.**

This applies especially to:

- Codex/Work worker prompts;
- implementation briefs;
- migration plans;
- large review instructions;
- execution specifications;
- evaluation protocols;
- long handoff packets;
- multi-page checklists intended for reuse or pasting elsewhere.
- handoffs, takeover or continuation packets for any agent (another Chat, Claude, Codex, Work);
- long diagnoses, status reports and plans the owner or another agent will reread.

Use this default delivery threshold:

- If the complete operational payload is roughly **a couple of rendered pages or less**, a fenced code block is acceptable.
- If it is clearly longer than that, or would materially bloat scrollback, create a `.md` or other appropriate text artifact and return the direct file link.
- As a mechanical fallback when page length is uncertain, prefer an artifact once the payload is roughly **>1,200 words or >8,000 characters**, unless the owner explicitly requested inline text.
- If the payload contains large tables, generated data, verbose logs, or long machine-readable structures, prefer an artifact even below the word threshold when inline rendering would be cumbersome.

Do not split one large directive across several chat messages merely to avoid the file rule. Package it as one artifact.

## Owner-facing response shape

When a long artifact is used, chat should contain only what the owner needs to orient and act:

1. a concise statement of the decision or action taken;
2. the direct artifact link;
3. when the artifact is a ZIP/folder/multi-file packet, the launch instruction naming its controlling entrypoint and required action;
4. critical caveats/blockers that would be unsafe or misleading to hide only inside the file;
5. provenance such as branch/PR/commit only when useful.

Do **not** duplicate the full artifact inline after linking it.

The file is for reusable operational detail. The chat remains the decision and navigation surface.

## Say each thing once (owner, 2026-10-21)

The owner got the same steps twice in one turn. The agent sent them in an interim message while it was still working, then wrote them out again in its final answer. The owner's read: the agent says what matters first, before it has finished, which can be a good thing, and then repeats it when it is done, as if it hadn't noticed it already said it.

What counts as said: a message of the same turn that reached the owner as written, in the same conversation, and stays in view above the final answer (a progress note, an early instruction, a mid-task answer). Text a surface summarizes, folds away or doesn't show as written (on some surfaces the narration between tool calls), reasoning and tool output were not said, so the final answer carries what the owner needs from them.

- The final answer adds only what is new or changed since then. It may point back ("the steps above still stand") but does not restate them.
- If part of the interim message turned out wrong or changed, the final answer says what changed, not the whole message again.
- Before writing the final answer, reread what this turn already sent to the owner.
- Saying something early is fine and often useful. Saying it twice is the failure.

Saying once never drops what a rule requires of the final answer itself, even when an interim message said it already: the timestamp first line, an access failure the per-turn bootstrap requires the final answer to state, the direct answer to the owner's question first, a terminal status label, and any line a standing owner or surface rule puts in every final answer (a closing resume line, for example). These stay, kept short. What a rule only requires the owner to receive, such as a command to run or the steps to take, the owner has received once an interim message showed it as written, so the final answer points back to it. This is how `patterns/task-time-lesson-activation.md` §1A applies here: a message the owner saw as written, still in view above the final answer, is not an intermediate surface.

A final answer that will be read alone stands on its own. This applies when it is known, as the final answer is written, that it goes on without the interim messages: it is relayed, posted or handed off (a receipt to a supervisor, a notification, a handoff to another agent). Its reader then gets what it needs from the final answer itself, and pointing back to messages that reader never saw is the failure. Standing on its own takes precedence over saying once: the final answer carries a short self-contained summary of what that reader needs, even where it repeats an interim message. A forward the owner might make later doesn't count; the rest of this section applies to the owner reading the conversation.

This holds on every surface where the owner reads the interim messages and the final answer together. Work is not among this rule's actors: the representative Work contract is at its size limit, and a Work job's result reaches its supervisor alone, as a receipt, so it has to stand on its own in any case.

## Preserve substantive visibility

Output minimization must not hide consequential decisions.

Keep in chat:

- the selected strategy or recommendation;
- important interpretation changes;
- material safety/integrity caveats;
- whether a study/run/result is valid or invalid;
- any real owner decision still required;
- what was actually handed off or created;
- for packaged worker artifacts, the entrypoint and execution instruction needed to start them.

Move to the artifact:

- exhaustive implementation steps;
- full acceptance matrices;
- detailed worker constraints;
- long test inventories;
- large schemas/examples;
- verbose provenance lists;
- reusable operational instructions.

## Interaction with Chat / Work routing

This pattern does not make Work/Codex the default.

First apply `patterns/chat-work-execution-routing-threshold.md`:

- if Chat can safely perform the bounded GitHub/action itself, do it in Chat;
- if terminal/local/browser/long-range execution is genuinely required, use Codex/Work for that residue;
- Chat authors the substantive directive and retains reasoning authority.

Then apply this pattern to close the handoff:

```text
Chat decides worker execution is next
-> Chat composes the complete runnable directive now
-> short directive: deliver in one fenced code block
-> long directive: materialize as .md/text artifact and link it
-> multi-file packet: also state the authoritative entrypoint + exact launch action
-> direct handoff available/accepted: send the exact directive
-> owner receives only concise orientation + launch instruction + artifact/handoff status
```

A declined direct Work handoff does not erase the obligation to deliver runnable instructions when the owner still wants to use an existing Codex/worker surface. Deliver the owner-runnable directive through the available artifact surface instead.

## Anti-patterns

Reject:

```text
"I would tell Codex to..."
"The next worker should..."
"Here is what the worker needs to cover..."
"Want me to turn this into Codex instructions?"
```

when worker execution has already been selected as the next action and enough information exists to author the directive.

Also reject:

```text
<several screens of worker instructions pasted into ordinary chat>
```

when the same content can be delivered as a `.md` artifact with a short owner-facing summary.

Also reject attaching or linking a ZIP/folder/multi-file worker packet without an explicit launch instruction naming the controlling entrypoint and required action.

## Completion check

Before sending the final owner-facing response for a worker-bound task, ask internally:

```text
1. Did I merely discuss the worker instructions, or did I actually deliver them?
2. Can the worker run from the delivered directive without reconstructing prior chat?
3. If the directive is packaged, did I name the controlling entrypoint and exact launch action?
4. Is the payload small enough for inline chat?
5. If not, did I create/link an artifact instead of bloating scrollback?
6. Did I keep the consequential decision/caveat visible in chat without duplicating the artifact?
7. For ChatGPT Work, did the directive contain the exact originating Chat title + URL and require the final receipt to echo a clickable backlink?
8. If repository output must be integrated elsewhere, did the directive state how it becomes remotely retrievable and what fallback is used if shell Git cannot publish?
```

Any `NO` on 1, 2, 3 when applicable, 5, 6, or 7 when applicable is a delivery defect that should be repaired before ending the turn.
