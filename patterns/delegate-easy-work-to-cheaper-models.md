# Delegate easy work to cheaper models

## Status

Current universal pattern. Origin: **OWNER** instruction, 2026-09-29: "the highest intelligence settings/models should farm out the easy work to lower models if easy and quick to do that. so for claude opus max for example it should farm easy stuff out to sonnet or codex if it would save a lot of tokens... codex has fairly high intelligence compared to sonnet while still being cheap (except astra) but sometimes claude is easier to continue in claude etc ... i notice i'm having to give these instructions to each worker". Refined by the **OWNER**, 2026-12-02: "yes use codex for the stuff it can do, avoid using my claude credits for easy work, that should be a uda rule". Owner rule, 2026-12-09, on where a Claude session gets GPT's reasoning: "make sure that claude doesn't use codex or work mode for reasoning if it wants GPT to do the work, use chatgpt in your app's browser here, because intelligence is worst in codex, a little btter in work, and way better in chat. we use work mod ein general for long range repo execution after chat figures out what needs doing (and claude reviews when it's hard/important)". Requirement: `docs/requirements/2026-12-09-gpt-reasoning-in-chat.owner-requirement.json`. Owner rule, 2026-12-14, on where a Claude session sends GPT's execution: "i don't want codex doing anything that GPT work mode can do because work mode is 8x faster and it's also better". Requirement: `docs/requirements/2026-12-14-work-mode-over-codex.owner-requirement.json`.

## Problem

A high-tier setting spends the scarcest allowance. Examples are Claude Opus at high or max effort, GPT-6 Astra, any model at Extra High or Max, and Pro modes. Much of a task needs no top-tier judgment: searching, bulk reading, mechanical edits, test runs, data collection, formatting, boilerplate, or applying a fix that is already decided. Doing that at the top tier uses allowance without improving the result.

Causal mechanism, in this architecture's terms (`AGENTS.md` → **Causal failure diagnosis**):

- **Missing route.** `patterns/chat-work-execution-routing-threshold.md` and `patterns/work-model-and-effort-routing.md` send bounded execution to the lowest sufficient ChatGPT Work tier. Nothing told a high-tier reasoning supervisor when to hand off easy execution across providers, or covered Claude models at all.
- **Instruction carried by hand.** With no route, the owner repeated the instruction to each worker.

## Existing-work basis

This extends existing rules; it adds no new theory:

- `patterns/chat-work-execution-routing-threshold.md`: Chat keeps the reasoning and hands Work only the bounded execution residue, at the minimum sufficient thinking.
- `patterns/work-model-and-effort-routing.md`: use the lowest expected-sufficient tier, and escalate only after a qualified failure.
- `patterns/worker-directive-delivery-and-chat-output-budget.md`: a delegate gets a runnable, self-contained directive.
- `patterns/agent-to-agent-consultation.md`: invocation routes between agents, and the rule that another agent's work adds no authority.

## Rule

The authorized reasoning supervisor makes delegation decisions. A Codex/Work worker may identify an easy candidate subtask inside its directive and return it to Chat, but may not launch a delegate or decide admission. Chat decides whether to delegate and issues any new Chat-authored Work directive through the existing admission route.

1. **Split before doing.** At the start of substantial work, and at each new phase, a high-tier reasoning supervisor separates the judgment from the execution residue. Judgment is what to build, how, and what counts as done. The residue is searching, bulk reading, mechanical edits, test runs, data collection, formatting and boilerplate.
2. **Delegate a piece when it pays.** Delegate when all three hold:
   - a cheaper model can do the piece from a short brief with a clear acceptance check;
   - the piece needs little judgment, or the judgment is already made and written into the brief;
   - the piece would use much more top-tier allowance than writing the brief and checking the result.
   Before Chat delegates any piece to Work/Codex, apply the current-turn direct-capability preflight in `patterns/chat-work-execution-routing-threshold.md` for that bounded action. If Chat can reliably execute it with its authorized tools, keep it in Chat even when delegation would save allowance.
   That preflight is for ChatGPT Chat handing work to Work/Codex. A Claude session follows the owner's rules of 2026-12-02 and 2026-12-14 instead: Claude's allowance is the scarce one, so easy work that GPT can do goes to GPT even when Claude could do it, unless rule 3 says to keep it. That GPT execution goes to ChatGPT Work, and to Codex only when Work can't do it (rule 4).
3. **Keep it when continuing is cheaper.** Keep a piece when:
   - the context is already loaded and the change is small;
   - judgment and execution are interleaved, as in hard debugging or design exploration;
   - the brief would have to carry most of the context;
   - the material may not go to that model or provider;
   - or checking the result would cost about as much as doing it.
4. **Pick the cheapest sufficient delegate.** Current bindings (update them when models or prices change):
   - **GPT's reasoning comes from ChatGPT Chat, never Codex or Work (owner, 2026-12-09).** When a Claude session wants GPT to think, for example to plan, decide, diagnose, review work or check reasoning, it asks ChatGPT Chat in the app's built-in browser. In the owner's experience GPT reasons worst in Codex, a little better in Work and far better in Chat. Codex and Work only carry out work whose thinking is done, as the next binding sets out: Work by default, including the long repository runs after Chat has worked out what needs doing, and Codex only for what Work can't do. Claude reviews the result itself when the work is hard or important. When the built-in browser or ChatGPT can't be reached, Claude does the reasoning itself and says so, without calling it a cross-family check; it doesn't hand the reasoning to Codex or Work instead.
   - **GPT's execution goes to ChatGPT Work, and to Codex only when Work can't do it (owner, 2026-12-14).** Inside a Claude session, Work comes first for any execution piece it can do: searching, fetching and collecting data, bulk reading, scripts, mechanical edits, test runs, formatting and repository changes. In the owner's experience Work is much faster than Codex and does the work better. Send it in Work mode in the app's built-in browser at the lowest sufficient tier (`patterns/work-model-and-effort-routing.md`), and check that the message shows as sent before waiting on a reply. Codex gets a piece only when Work can't do it, for example because the piece needs a machine, local files, local tools or a network that Work can't reach. Run it where Codex is installed (for example `codex exec` on a machine the session can reach) at Low or Medium effort, and write the reason Work couldn't do it in the task record. A Sonnet subagent is only for moderate, well-scoped work that needs the session's own tools, skills or files, and a Haiku subagent only for trivial sweeps and extraction that need them; both still spend Claude allowance, so neither is the default for easy work. When Work can't be reached, say so in the task record, then use Codex if it can do the piece, or else the cheapest Claude subagent that fits.
   - Repository code and tests whose design is settled: execution goes to ChatGPT Work after Chat has worked out what needs doing, easy bounded edits as well as long-range runs. Codex takes a repository piece only when Work can't do it. Difficulty alone doesn't pick the destination, and an unsettled design goes to ChatGPT Chat first. On whichever surface runs it, the effort follows `patterns/work-model-and-effort-routing.md`: Low or Medium for simple or ordinary work, Sol High only for the ladder's intermediate tier below `GENUINELY_DIFFICULT`, and Sol XHigh first for `GENUINELY_DIFFICULT` execution during the active calibration. Don't delegate to GPT-6 Astra; it is expensive, and the Work ladder keeps it as the challenger after a qualified failure.
   - ChatGPT Chat to Work: the ladder in `patterns/work-model-and-effort-routing.md`.
   - Where GPT work goes, for a Claude session (owner, 2026-12-09 and 2026-12-14):

     | What Claude wants from GPT | Where it goes |
     |---|---|
     | Reasoning: a plan, a decision, a diagnosis, a review, a check of reasoning | ChatGPT Chat, in the app's built-in browser |
     | Easy, bounded execution | ChatGPT Work |
     | Long-range repository execution, after Chat has the plan | ChatGPT Work |
     | Execution Work can't do, such as a piece that needs a machine, local files or tools Work can't reach | Codex, with the reason in the task record |
     | A question about Codex's own runtime, configuration or behaviour | Codex (`patterns/agent-to-agent-consultation.md`) |
     | ChatGPT Chat can't be reached | Claude's own reasoning, not reported as a cross-family check |

   - Prefer the provider whose allowance is known to be less constrained. A non-ephemeral Codex run records plan usage in its session `rate_limits` (percent used, window and reset time); Claude Code 2.1.285 has no plan-usage command, so use an owner report or a usage-limit error (reset time).
5. **Own the result.** The delegating reasoning supervisor checks the result with the check named in the brief: tests, a diff review, or a sample. It fixes small misses or delegates them again, and takes back only the part that needs judgment. It redoes delegated work only when the check fails.
6. **Delegation adds no authority.** Merge, deployment, spending, access, publication and private-data boundaries stay where they are. A delegate gets only the access its piece needs.
7. **Record it.** Write one line per delegation in the task record: the delegate, its model and effort, the piece, the check, and the outcome. The routing is tuned from these lines.

## Bounds

- Don't split work so finely that briefing costs more than doing.
- Delegation doesn't replace thinking. The reasoning supervisor owns the plan, acceptance criteria, delegation decision and final verification; a Codex/Work worker returns a candidate subtask for Chat-authored admission.
- During a controlled matched Sol/Astra trial attempt (`patterns/work-model-and-effort-routing.md`), use the assigned model for the whole bounded task: no cross-model delegation, including mechanical portions. If another model contributes execution, record the run as mixed-model and exclude it from matched Sol-versus-Astra results.
- After a delegate fails a check, diagnose the cause (transient tool error, correctable brief, or execution shortfall) and re-evaluate whether another bounded cheap attempt still saves allowance. Do not use a fixed failure count or cycle through models without evidence.

## Requirement-accretion declaration

- Origin: `OWNER` (2026-09-29; Claude sessions send easy work to Codex first, 2026-12-02; GPT's reasoning for a Claude session comes from ChatGPT Chat, never Codex or Work, 2026-12-09; GPT's execution for a Claude session goes to ChatGPT Work, and to Codex only when Work can't do it, 2026-12-14).
- Decision it changes: which model does each piece of a task, and whether top-tier allowance is spent on execution residue.
- Why the simpler standard is insufficient: the existing routing covers ChatGPT Chat and Work only. Claude reasoning supervisors lacked a cross-provider rule, and top-tier Codex workers lacked an explicit route for candidate subtasks, so the owner repeated the instruction to each worker.
- Why it is scoped: it applies only when a piece is well-specified and the saving is large. It preserves the existing Chat/Work admission gate and controlled-trial comparison boundary.

## Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)

On 2026-09-28 and 2026-09-29, Claude Opus at max effort designed fixes and judged review findings. The owner's laptop runner gave the implementation to Codex (GPT-6 Sol, extra high): the edits, the tests and the gate runs. Opus then checked the results against the gates and the diff. Small edits in files Opus already had open stayed with Opus, because briefing them would have cost more than making them.

On 2026-12-02, a Claude Opus session planning Pangram data work gave the data collection (fetching an article and its guides, collecting research and forum paragraphs with their licences) to Codex on the owner's laptop at Medium effort, and kept the experiment design and the reading of results.
