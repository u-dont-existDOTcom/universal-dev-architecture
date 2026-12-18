# Human-readable operational references

## Purpose

Repository and automation work naturally accumulates opaque identifiers: pull-request numbers, issue numbers, branch names, commit SHAs, workflow/run/job IDs, artifact IDs, detector measurement keys, and similar handles. These are useful for exact retrieval and audit, but they are poor user-facing nouns when the owner has not memorized the repository graph.

The communication contract is therefore: **explain the thing first; give its identifier second.**

## Required owner-facing form

On the first occurrence of an operational object in a response, name its plain-language function or role before the identifier:

- `the local Playwright Pangram GUI runner (PR #78)`
- `the older Browserbase Pangram GUI layer it builds on (PR #35)`
- `the exact detector-result commit (abc123…)`
- `the workflow run that validated the parser (run 123456)`

Do not make an opaque identifier carry meaning by itself:

- avoid `PR #78 is ready but #35 is still draft`;
- prefer `the local Playwright GUI runner is live-validated, while the older Browserbase layer it is stacked on is still draft (PR #78 over PR #35)`.

When the same referent remains obvious in the immediately continuing discussion, the identifier may be used tersely afterward. Re-establish the plain-language referent after a topic shift, a long response, or any point where ambiguity is plausible.

## Owner-facing outbound-link quality

Immediately before surfacing any outbound link to the owner, open the exact destination, follow redirects, and verify that the final page resolves successfully to the intended current content—not an error, 404, dead, parked, or stale page. Search snippets, cached previews, remembered URLs, and earlier checks do not count as verification. If the exact link cannot be verified in the current turn, do not surface it. Never present a broken or unverified link as a recommendation.

## Owner-facing artifact delivery

**Delivery is part of task completion.** When the owner needs a file, packet, handoff, protocol, report, generated artifact, or other usable output, do not make repository navigation the delivery mechanism.

Required priority:

1. **Prefer zero-click local delivery when direct authorized filesystem access is available.** Resolve the owner's OS-designated Downloads directory with the platform-native mechanism when possible (for example, `xdg-user-dir DOWNLOAD` on Linux), materialize the artifact there automatically, and report the exact local path.
2. Otherwise **give the actual file or attachment** when the active surface can materialize or attach it.
3. Otherwise give a **direct clickable file/download link** that opens the intended artifact itself.
4. Only when none of those are technically possible, provide the complete usable contents inline when practical, or explain the exact tool limitation and provide the nearest direct retrievable link.

Do not make the owner click a sandbox/download link merely to transfer an artifact onto a machine that the authorized execution surface can already write to. If the owner machine is offline, direct local placement is unavailable, or local placement would cross an unapproved access boundary, use the ordinary attachment/link fallback instead.

A repository branch name, commit SHA, directory path, or instruction such as `go to branch X and find path Y` is **retrieval metadata only**. It is never an adequate primary handoff when the artifact itself or a direct link can be supplied. Do not tell the owner to browse branches, traverse directory trees, copy opaque paths into GitHub, or rediscover an artifact that the agent can retrieve or link directly.

For repository-hosted artifacts, attempt retrieval/link generation before giving navigation instructions. A response may include the repository path or branch after the direct file/link for provenance, but the owner should not need that metadata to obtain the artifact.

### Interactive files and pages the owner opens from a chat

An interactive HTML file or page that the owner will open from a chat is tested the way he will open it. A chat app shows such a file inside a sandboxed frame that allows scripts and little else: a form there sends no `submit` event, so a submit button does nothing and says nothing; `alert`, `confirm` and `prompt` are refused; browser storage may be missing or throw. A page that passed every check as a page of its own is untested on that route. Before such a file goes to the owner:

1. every button that starts or completes something does it from its own click handler, never only from a form's `submit`;
2. storage reads and writes are wrapped so the page still works without them, and nothing depends on a browser dialog;
3. a browser opens the file inside a frame sandboxed with `allow-scripts` and nothing else, and plays it through the first full step of what it is for: a game's first card, a form's submission, a tool's first result;
4. any step the owner must complete that such a frame blocks, such as downloading or exporting his answers, is tested on the route he will use, and where the chat's frame blocks it, he gets a verified way to open the file outside the chat.

Origin: **OWNER** report, 2026-11-25, and his request of 2026-11-27 to add this rule here (`docs/requirements/2026-11-27-card-game-lessons.owner-requirement.json`). Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT): a card game's start button did nothing on the owner's phone when he opened the HTML file from a chat, after every one of its checks had opened it as a page of its own; the game's next version started the game from the tap, and its browser check now plays the game inside such a frame.

### Handoff completeness

When one artifact is not usable without companion material—such as a reader protocol plus source windows, an installation script plus configuration, a generated packet plus controller instructions, or a report plus its data file—deliver the required companions together in the same owner-facing handoff.

Prefer a single ZIP or file set when that reduces handling burden. If experimental isolation, security, staged disclosure, or another substantive constraint requires artifacts to remain separate, preserve that separation but still provide the owner direct files/links for every artifact they need at that stage. Do not mention a companion file only by repository path and assume the owner will retrieve it later.

Before closing a handoff, ask internally: **Can the owner use the output from what I have actually handed them, without navigating GitHub or reconstructing missing pieces?** If not, the handoff is incomplete unless an explicit technical or safety boundary prevents delivery.

### Examples

Avoid:

> The Pro protocol is on `experiment/foo` under `docs/experiments/PROMPT.md`.

Prefer:

> Here is the Pro protocol: [PROMPT.md](direct-file-link). I have also included the source-window packet it requires.

Avoid:

> Go into PR #71, switch to the experiment branch, then open `HANDOFF-PROMPTS.md`.

Prefer:

> [Open the handoff instructions directly](direct-file-link). The PR/branch is listed afterward only as provenance if useful.

## Decision requests

Never ask an owner to choose among PR numbers, branch names, commit SHAs, or other repository handles as though those handles were the substantive options.

State:

1. the real decision in ordinary language;
2. what each option changes operationally;
3. any meaningful tradeoff, risk, reversibility, cost, or publication effect;
4. the recommended default when one is justified;
5. the identifiers only as retrieval metadata.

Example:

> Decide whether to promote the working local Pangram GUI runner into the repository's main tooling line now, or leave it as a validated experimental stack. I recommend promotion after extracting it cleanly from the older Browserbase branch so article-specific history does not ride into main. The current implementation is PR #78 and its Browserbase base layer is PR #35.

## Relationship explanation

A sequence such as `branch A → PR #35 → PR #78 → commit X` is not self-explanatory. If several operational objects matter, explain their topology in plain language: which object is the base, which adds functionality, which contains evidence, which is canonical, and which remains experimental.

This is especially important for stacked pull requests, multi-repository work, recovery branches, and long-running automation projects where numeric ordering does not imply conceptual ordering.

## Scope

This rule applies to:

- user-facing status reports;
- outbound citations, references, downloads, product listings, and recommendations;
- file/artifact delivery and download handoffs;
- handoffs and recovery summaries intended for a human owner;
- requests for approval or substantive decisions;
- explanations of failures, CI state, merges, promotions, and rollbacks;
- references to detector runs, artifacts, and repository evidence when the identifier is not intrinsically meaningful to the owner.

It does not require verbose expansion inside:

- code;
- machine-readable JSON/YAML;
- shell logs;
- exact audit tables where a descriptive column already establishes the referent;
- developer-only diagnostics where identifier density materially improves precision.

## Anti-patterns

Do not:

- assume the owner remembers what a PR or issue number means;
- surface an outbound link that was not opened and verified in the current turn;
- recommend a broken, error, dead, parked, or stale destination;
- use a branch name as a substitute for explaining what work it contains;
- use a branch/path as a substitute for delivering a file the owner needs;
- tell the owner to navigate GitHub to retrieve an artifact when a file or direct link can be provided;
- omit required companion instructions/files from a handoff and merely name where they live;
- present a commit SHA as if it conveyed the nature of the change;
- ask `merge #35 or #78?` without explaining the actual architectural choice;
- repeat long identifiers unnecessarily once the semantic referent is established.

## Recovery rule

After context loss or a fresh conversation, assume opaque operational identifiers have lost their human meaning even if they remain retrievable from Git. This includes device IDs, host/service/session handles, container IDs, cloud resource IDs, and similar machine-generated target labels—not only repository identifiers. Recover the relevant system/repository state and authorized topology, then reconstruct and state each relevant identifier's plain-language referent before using it in owner-facing reasoning. If the recovered task requires the owner to use an artifact, retrieve/materialize it or create a direct link rather than making the owner reconstruct its repository location.

Do not ask the owner to recognize or access an opaque target until the system has first tried to resolve it from authorized topology evidence. A direct connector outage is route-specific evidence, not a semantic explanation of what the target is and not proof that every authorized route to it has failed.

## Transfer rationale and limits

This pattern is universal because the failure modes are independent of any one repository: machine-friendly identifiers are exact but cognitively opaque, a syntactically valid link can still lead to unusable content, and repository locations are not equivalent to owner-facing delivery. The rule does not prohibit identifiers or reduce technical precision; it requires live destination verification, changes identifier presentation order, and makes artifact handoff an explicit completion responsibility so semantic meaning, retrieval precision, and usability coexist.

## Compact rules moved from root `AGENTS.md`

Moved verbatim on 2026-09-26 from the root `AGENTS.md` subsection **Owner-facing artifact delivery** so the root keeps only always-needed rules and its instruction chain keeps headroom inside Codex's 32 KiB default discovery budget. The root keeps the delivery-is-completion rule, the identifier and outbound-link rules, and a pointer here. The full artifact-delivery rules are in **Owner-facing artifact delivery** above.

Use this priority:

1. give the actual file/attachment when the active surface can materialize or attach it;
2. otherwise give a direct clickable file/download link to the artifact itself;
3. only if neither is technically possible, provide the usable contents inline when practical, or explain the exact tool limitation and give the nearest direct retrievable link.

Branch names, repository paths, PR numbers, and commit SHAs may be included **afterward as provenance**, but they are never a substitute for owner-facing delivery. Before saying `go to branch X`, `open path Y`, `grab the file from GitHub`, or equivalent, first attempt to retrieve/materialize/attach the artifact or create a direct link.

When a handoff needs companion material, deliver the complete usable set. For example, a packet that requires a controller prompt or reader protocol is incomplete if only the data windows are handed over and the instructions are merely named by repository location. Prefer one ZIP/file set where useful; when isolation or staged disclosure requires separation, give direct files/links for every artifact needed at the current stage.

Before closing an owner-facing handoff, verify that the owner can use what was delivered **without browsing GitHub or reconstructing missing pieces**, unless a real technical, security, privacy, or experimental-isolation constraint prevents that.

On first use, and again after a topic shift, state the plain-language object or function first and put the identifier in parentheses; when several identifiers are involved, explain how they relate in ordinary language, not as a bare chain (examples: `patterns/human-readable-operational-references.md`).

When an owner decision is required, state the actual choice, consequences, and recommended default in plain language. Do not ask the owner to decide among opaque identifiers or branch/PR numbers. Keep every open owner question on one continuously updated page: `patterns/owner-questions-page.md`. Internal logs, code, machine-readable receipts, and developer-only diagnostics may remain identifier-dense when that precision is useful.
