# Documentation index

Read in this order:

1. `../LESSON-INDEX.md`
2. `../patterns/codex-github-operating-system.md`
3. The other task-relevant current pattern
4. `../state/CURRENT-STATE.md`
5. Exact project artifacts, tests, and Git history

For queue, external-call and worker liveness, load `../patterns/bounded-external-work-and-queue-recovery.md` and adapt `../templates/async-work-deadline.mjs` with real resource cancellation. After any bug repair, activate `../patterns/durable-chat-learning.md` for automatic finding disposition and warranted cross-project prevention guidance.

When opening, finishing or handing off a pull request, or when one has conflicts or is behind its base branch, load `../patterns/short-lived-pull-requests.md`: merge when the gates pass, fix conflicts yourself, give every open pull request an outcome, and keep off shared lines. Requirement: `requirements/2026-11-06-short-lived-pull-requests.owner-requirement.json`.

When a safety layer cuts or refuses the agent's own output, or before a long output carrying material such a layer may treat as hazardous, load `../patterns/safety-layer-cuts.md`: write only what the task changes, copy the owner's unchanged text by script, never retry or re-route cut content, and leave what was cut to the owner. Requirement: `requirements/2026-11-05-safety-layer-cuts.owner-requirement.json`.

For repeated local approval prompts or worker permission setup, use `../patterns/codex-worker-permissions.md` and its portable config/rules. The existing operating-system pattern owns the owner-interruption decision test.

For any failure diagnosis, place the failure by stage in `../patterns/logic-failure-map.md` before repairing the diagnosed boundary. Change the map entry's check or rule only if it is itself defective. For a project whose runtime runs outside this architecture, use `../patterns/carrying-uda-into-standalone-projects.md` to select, adapt, record, synchronize, and test applicable imports.

After the lesson index selects one or more task-relevant rules, use `../rules/UDA-RULE-GRAPH.json` and `../scripts/uda_rule_graph.py resolve` when those rules are graph-covered. The graph is dependency/routing metadata only: it expands declared companion rules, supersession, conflicts, and enforcement phases; canonical prose and current owner/project authority remain normative, and graph absence never makes an indexed rule inapplicable.

When adding, classifying or migrating an enforcement rule, read `uda-enforcement-coverage.md` for exact dispositions, evidence limits, the prioritized backlog and the no-growth gate. Run `../scripts/uda_enforcement_coverage.py validate` and `report`; a green inventory is not universal behavioral enforcement.

For normality/commonness/prevalence questions, load `../patterns/normality-base-rate-target-preservation.md`; mechanism, harmlessness, or inducibility is not a substitute for matched population-frequency evidence. For interviews, surveys, qualitative elicitation, recurrence claims, or example/counterexample collection, load `../patterns/interview-evidence-information-gain.md`.

For substantial bespoke method/framework/architecture/metric/algorithm/taxonomy/protocol/evaluation/workflow invention that plausibly overlaps established knowledge, load `../patterns/research-before-reinvention.md` before further investment. When academic literature is material, that orchestration pattern routes to `../patterns/existing-work-scan-and-scholarly-discovery.md`; use a scholarly semantic search system such as SciSpace when available for terminology/literature discovery, then verify load-bearing claims against primary sources. Canonical repository-relative template: `templates/PRIOR-WORK-SCAN.md` (from this directory: `../templates/PRIOR-WORK-SCAN.md`). For recurring monitoring, load `../patterns/functional-neighborhood-discovery-for-monitoring.md`: a named target is an anchor into the owner’s underlying function/outcome, so every substantive pass should also look for equivalent/better alternatives, useful adjuncts, sibling/family candidates, different-mechanism solutions, community innovations/aliases, and displacement successors rather than waiting for a ban or searching only the original exact name.

For research that may span multiple sessions, workers, releases, future evidence, or scheduled surveillance, additionally load `../patterns/long-range-research-mission-supervision.md`, instantiate `../templates/RESEARCH-MISSION.json`, and give execution workers `../templates/CURRENT-CODEX-WORKER-SUPERVISION-RESEARCH-ADDENDUM.md` alongside the current shared supervision bootstrap. The mission layer preserves one invariant owner/user purpose while allowing explicit versioned research-question amendments, evidence-frontier reporting, independent work packages, pause/resume/budget states, interim snapshots, living refreshes, independent consent/data authorities, and a separate release firewall. A completed work package or released version remains subordinate to the root mission closure comparator.

For multi-worker Codex operation with ChatGPT semantic supervision, load all current Mission Control patterns. The first two are controlling wherever older language is ambiguous; the reasoning-selection pattern is a supplement and grants no new authority:

1. `../patterns/chat-led-reasoning-codex-execution-separation.md`
2. `../patterns/runtime-chat-work-authority-admission-and-internal-routing.md`
3. `../patterns/codex-pro-supervision-mission-control.md`
4. `../patterns/codex-supervision-intelligence-routing-and-context-lifecycle.md`
5. `../patterns/codex-supervision-resource-routing-account-failover-and-browser-hygiene.md`
6. `../patterns/owner-outcome-invariant-and-contract-laundering-prevention.md`
7. `../patterns/owner-goal-followup-and-requirement-accretion.md`
8. `../patterns/supervision-assurance-planes-and-pro-meta-review.md`
9. `../patterns/outcome-advancement-and-strategy-efficacy.md`
10. `../patterns/structured-output-failure-boundary.md`
11. `../patterns/reasoning-selection.md`
12. `../patterns/mission-control-multi-host-submission-scheduling.md`
13. `../patterns/chatgpt-work-cloud-dispatch.md`

**Controlling separation:** chats perform the reasoning; Codex performs only bounded execution that chats cannot reliably perform. Extra High is the default reasoning supervisor, Pro handles the highest-intelligence decisions, and Codex acts only from a current chat-authored execution directive. Codex may collect evidence and make tactical execution choices, but it may not choose strategy, interpret the owner outcome, author substantive prose, classify alignment/progress/adequacy/completion, decide Pro or owner escalation, or supervise itself.

**Pre-action admission:** before Codex/Work forms or acts on a proposal, methodology, priority, spending design, consequential tradeoff, or execution plan, it must pass the authenticated Mission Control runtime gate. Work begins only from `mayExecute: true` bound to the exact current Chat-authored directive. A denied Chat-owned action automatically queues the exact factual packet to the authorized internal supervisor and stops that action. It must never become a request for Joel to paste, relay, approve transmission, or say “send it.” Generic browser representational-action confirmation does not apply to the narrower owner-preauthorized internal supervisor route; external third-party communication retains its applicable confirmation boundary. `QUEUED_FOR_PROVIDER_RELAY` is not delivery and must remain visibly undelivered until an exact provider receipt exists.

Together the patterns separate ChatGPT reasoning, Symphony execution orchestration, Linear work state, GitHub authority, deterministic evidence, Codex local execution, Pro escalation, immutable/versioned owner-outcome authority, contract integrity, follow-up requirement accretion, direct outcome advancement, strategy efficacy, and shared Pro meta-review.

Malformed structured evaluator artifacts use the universal
`../patterns/structured-output-failure-boundary.md` rule and
`../templates/STRUCTURED-OUTPUT-FAILURE.json` state template. This boundary
preserves source-fixed attempt ceilings and keeps serialization failure distinct
from semantic or scientific judgment.

Maintain a logical reasoning-supervision lane per task rather than one always-active Pro chat per Codex session. Every nontrivial Codex run must be bound to `../templates/CHAT-TO-CODEX-EXECUTION-DIRECTIVE.json` and return `../templates/CODEX-EXECUTION-RECEIPT.json`. A Codex checkpoint or self-review is only an execution claim for independent chat review; it is never the supervisory judgment.

Reserve Pro especially for therapy-answer semantics, AskRigor methodological/conclusion flaws, difficult strategy-replacement judgments, consequential architecture/product questions, and supervision-design review. Reuse related reasoning chats with compact authority capsules and delta packets; roll over only at explicit context, authority, contamination, account, or independence boundaries. Default analysis, repository review, planning, article authoring, progress judgment, and strategy selection to Extra High. Require a concrete local-execution reason before allocating Codex. Pro web supervisors must never depend on reliable GitHub access.

Before preserving an existing task contract, acceptance criterion, checkpoint, or completion boundary, recover the original owner request independently and compare the downstream contract directly against it. A derived contract may refine or decompose the owner outcome but may not weaken, omit, replace, or terminally bypass it without an explicit owner decision. Every reasoning checkpoint and packet must carry the owner-source receipt, owner-outcome identity, current gap, objective-reconciliation record, alignment states, typed completion claim, outcome-progress receipt, strategy state, active execution directive, and reviewed evidence boundary.

Before authoring a consequential **follow-up** task, also run `../patterns/owner-goal-followup-and-requirement-accretion.md`. Reclassify the parent owner outcome as open/satisfied/superseded/canceled/unresolved and state the remaining owner gap. Any new mandatory prerequisite, proof burden, assurance level, architecture dependency, or blocker that was not already part of the owner outcome must identify its origin, the exact failure caused by removing it, the strongest simpler alternative, evidence against that alternative, and whether necessity is established. An unresolved assistant-inferred requirement may be a bounded reversible experiment; it may not become a fail-closed blocker or disable a working owner-aligned path. If a newly added control causes such a regression, revalidate the first added requirement before optimizing later compensating fixes.

Keep these states separate:

```text
worker_to_contract_alignment: GREEN | YELLOW | RED | UNKNOWN
contract_to_owner_alignment: MATCH | PARTIAL | DIVERGED | SOURCE_MISSING
outcome_advancement: ADVANCING | FLAT | REGRESSING | UNMEASURED |
                     NOT_YET_MEASURABLE | BLOCKED_EXTERNAL | UNKNOWN
strategy_efficacy: VIABLE | UNCERTAIN | FAILED | EXHAUSTED |
                   REPLACEMENT_REQUIRED | BLOCKED_EXTERNAL | SUPERSEDED
```

A worker may be GREEN against a laundered contract while contract-to-owner is DIVERGED; the root task is RED. A Codex executor may also follow a correct directive while the owner outcome is REGRESSING; the chat must stop the failed strategy and issue a replacement directive. Do not average these states.

`READY_FOR_OWNER_REVIEW`, tests green, preservation PASS, reviewer approval, and similar supporting states are nonterminal while a required owner outcome remains unmet. Commits, tests, audits, packets, documentation, and elapsed work do not count as direct owner-outcome progress merely because they occurred.

Every material strategy must state its chat-authored causal hypothesis, predicted result, success/failure threshold, measurement trigger, and cycle/budget limit. Flat, regressing, overdue, or exhausted strategies trigger chat review and replacement before the owner asks. Codex returns evidence and stops; it does not diagnose or choose the replacement strategy.

For AskRigor and comparable research work, separately record:

```text
operational_alignment
scientific_adequacy
release_adequacy
```

Scientific adequacy does not imply privacy, consent, licensing, freshness, provenance, security, product, or publication adequacy.

When a substantive supervision-design improvement, loophole, ambiguity, recurring failure, or question is found, Codex reports the execution observation, Extra High prepares `../templates/SUPERVISION-DESIGN-FEEDBACK.json`, and the shared Pro supervisor-design chat judges the architecture. Immediate-risk defects—including owner-outcome loss, Codex strategic reasoning, negative progress hidden by healthy alignment, false completion, or harmful therapy/research behavior—are reviewed immediately.

For the Mission Control pilot and dashboard adaptation, load all required addenda:

- `exec-plans/2026-08-30-mission-control-owner-outcome-terminal-integrity-addendum.md`
- `exec-plans/2026-08-30-mission-control-dual-alignment-and-pro-meta-review-addendum.md`
- `exec-plans/2026-08-30-mission-control-resource-routing-failover-and-tab-hygiene-addendum.md`
- `exec-plans/2026-08-30-mission-control-attention-and-correction-ux-addendum.md`
- `exec-plans/2026-08-31-mission-control-outcome-progress-and-stagnation-addendum.md`
- `exec-plans/2026-08-31-mission-control-chat-reasoning-codex-execution-migration.md`
- `exec-plans/2026-08-31-mission-control-active-task-authority-and-blocker-scope.md`
- `exec-plans/active/2026-08-31-mission-control-owner-worker-messaging-and-adapter-experiments.md`

The final item is a queued extension, not current runtime truth: Mission Control
must append an authenticated owner direction and durable outbox item before
delivery to a local/VPS/cloud worker, then show delivery, acknowledgement, and
direction-bound queue reconciliation separately. Hermes and n8n remain bounded
experiments with no default authority or adoption.

Run these hostile fixtures:

- `../evals/mission-control/contract-laundering-article-humanization-13.82.json`
- `../evals/mission-control/outcome-regression-somatic-r15.json`
- `../evals/mission-control/codex-self-supervision-articles-failure.json`

Machine-readable supervision templates:

- `../templates/OBJECTIVE-RECONCILIATION.json`
- `../templates/OUTCOME-PROGRESS-RECEIPT.json`
- `../templates/CHAT-TO-CODEX-EXECUTION-DIRECTIVE.json`
- `../templates/CODEX-EXECUTION-RECEIPT.json`
- `../templates/RESEARCH-SUPERVISION-VERDICT.json`
- `../templates/SUPERVISION-DESIGN-FEEDBACK.json`
- `../templates/SCOPED-BLOCKER.json`
- `../templates/WAIT-ADMISSION.json`

Resolve the current active-task lock and matching task-local checkpoint before consuming repository-global execution status. A global `BLOCKED`, `WAITING`, or `OWNER_DECISION_REQUIRED` label is not transitive across task IDs; it affects the active frontier only through a current scoped blocker and causal dependency. A wait additionally requires an exact changing condition, actor or mechanism, and bounded horizon.

Bind the current owner-source/correction record through a separately validated independent receipt, then bind the exact checkpoint path/ref/object/content hash before authorizing execution. Project frontier authorization and permitted action class separately from descriptive task state. Task independence cannot waive a causally applicable non-waivable policy. Substantive directives require a transactional exact match to current `VALID`/`AUTHORIZED` resolver and wait-admission outputs. Reasoning-review and owner-decision frontiers remain non-substantive. Blocker/owner/reasoning waits must match their authoritative unblock record with parsed start/check/horizon timing, and reasoning waits need continuous accepted lease coverage through their declared horizon.

When the user reports a working path that the candidate test cannot reproduce, or repeated testing could materially affect wall time, load `../patterns/test-efficiency-and-verification-budget.md`. Measure test wall-time share, use focused/affected tests in the inner loop, run full suites at explicit checkpoints, and require a specialist trigger for mutation testing.

For a broad comparison or landscape synthesis where omitted alternatives, configurations, contexts, or outcome directions could change the conclusion, load `../patterns/coverage-before-depth-in-selection.md` before deep candidate selection.

For a server-controlled, resumable, multi-provider, or multi-stage workflow, load `../patterns/executable-frontier-coherence.md` when unfinished state loses its next capability, terminal and retryable projections diverge, a failed lane suppresses independent work, or a wrapper weakens its specialist contract.

For a reasoning-heavy conclusion that would be costly or hard to undo if wrong and that tests, computation, or sources cannot settle, load `../patterns/cross-family-reasoning-check.md`: one blind check by the other model family before the conclusion is used; if that review runs long, inspect the reviewer's own runtime/session state and logs before declaring it stalled or unavailable.

When a claim about another agent's capabilities, configuration or behavior feeds a decision or a workflow design, or when agents disagree, load `../patterns/agent-to-agent-consultation.md`: scope the claim to its runtime, settle it there, consult the other agent directly instead of having the owner relay messages, and use the consulted agent's own liveness/status surface before treating a slow run as unavailable.

For substantial work on a high-tier model, load `../patterns/delegate-easy-work-to-cheaper-models.md`: delegate easy, well-specified pieces when the allowance saving pays for briefing and checking, and keep work when continuing is cheaper. When a Claude session wants GPT's reasoning, it asks ChatGPT Chat in the app's built-in browser, never Codex or Work mode, which only execute. GPT's execution goes to ChatGPT Work, and to Codex only when Work can't do it. Owner requirements: `requirements/2026-12-09-gpt-reasoning-in-chat.owner-requirement.json` and `requirements/2026-12-14-work-mode-over-codex.owner-requirement.json`.

When a session's context has grown well past what a fresh session would need, load `../patterns/fresh-session-advice.md`: tell the owner, with C, F and the saving S, when continuing in a fresh session would save tokens without losing intelligence; recommend it only when the intelligence gate passes, and never let the saving stop work.

When a workstream needs anything from the owner, keep it on that workstream's one continuously updated owner questions page: `../patterns/owner-questions-page.md`. Owner requirements: `requirements/2026-10-10-owner-page-status-colours.owner-requirement.json`, `requirements/2026-10-29-owner-page-link-with-every-question.owner-requirement.json` and `requirements/2026-11-27-card-game-lessons.owner-requirement.json` (approval batches read for him first; judged items shown whole; the chat-frame test of interactive files; corrections reaching every copy).

When work may continue from another of the owner's accounts, load `../patterns/cross-account-continuity.md`: Git holds the state a successor needs, and the local handoff note points to it. Owner requirement: `requirements/2026-10-10-cross-account-continuity.owner-requirement.json`.

Every final answer in the owner's work that spans more than one turn, a new chat's first turn included, ends with one GH handoff line, which is also the handoff for his other account (a separate resume line comes before it only when it names a local note updated that turn, such as a laptop note, never a second GitHub link), and that line links the checkpoint saved this turn, or the latest verified checkpoint when this turn's save failed, or that states the save or access blocker when nothing can be saved: `../patterns/owner-requested-terminal-github-handoff.md`. Owner requirements: `requirements/2026-11-03-github-handoff-standing.owner-requirement.json`, `requirements/2026-11-08-handoff-lines-in-new-chats.owner-requirement.json` and `requirements/2026-11-27-one-handoff-line.owner-requirement.json`.

Don't check whether the owner has merged or answered something, on GitHub, his questions page or an artifact, until he says he has or asks you to check: `../patterns/owner-says-when-to-check.md`. Owner requirement: `requirements/2026-11-08-owner-says-when-to-check.owner-requirement.json`.

At the start of every turn, check your mailbox, including your lane in `../suggested-fixes/`, and file suggestions for projects you aren't working on there: `../patterns/suggested-fix-queue.md`. Owner requirement for the every-turn check: `requirements/2026-10-31-lane-mailbox-every-turn.owner-requirement.json`.

When a pipeline accepts work units on a language-model reviewer's findings, or a repair loop re-reviews after each fix, load `../patterns/convergent-review-acceptance-gates.md`: re-review only changed items, bound the repairs, gate on aggregates with hard floors, and estimate the gate's false-failure rate before running at scale.

When a workstream will merge, release, or deploy through hosted gates, load `../patterns/agent-completable-merge-gates.md` at its start: check that the agent can complete each gate with its actual permissions, and raise one early owner decision for any it cannot. When more than one change in a repository waits for the owner's merge, hand him one combined pull request (rule 5). Owner requirement: `requirements/2026-11-02-one-pull-request-to-merge.owner-requirement.json`.

For shopping research, load `../patterns/shopping-research.md` together with `../patterns/recommendation-preflight-integrity.md`.

Templates live in `../templates/`. Execution plans live in `exec-plans/`.

`../patterns/codex-github-operating-standard.md` is retained as superseded provenance and routes to the operating-system pattern. It is not a second current standard.
