# Design the feedback, then the repetition

Read in Step 3 for fresh closed contracts and watchers, and use the relevant checks in Step 6.
For a narrow refine, inspect only the part affected by the requested change. Keep the existing
goal, authority and state. This guide designs a contract; it does not introduce a runner.

Loop engineering connects a goal to observations that change the next decision. Design the unit
of work, the evidence it produces, the response to that evidence, and the state needed to resume.
A scheduler supplies another opportunity to act; the contract supplies the decision about what
that opportunity is for. Ship the smallest version that closes this feedback path.

## Closed work: make the next decision depend on evidence

Before assembly, resolve these five items from the request and Project Profile:

| Item | Bind to this project |
| --- | --- |
| Outcome | Original goal, explicit non-goals, stable criterion IDs and required delivery/review |
| Observation | For each criterion: check, valid target/input, pass rule, evidence location and what invalidates it |
| Action | Smallest useful change or experiment, the criterion it serves, and the expected observable result |
| Feedback | What constitutes progress; when to retain a change, investigate, change approach, or stop |
| Continuity | One owner, attempt reservation, compact current state, evidence pointers and exact resume/stop behavior |

Write the criterion-to-evidence mapping into the saved contract, not only the generation chat.
Tests that all pass while a requested outcome has no check leave an acceptance gap. Verify the
observation itself: the intended source was read, required tests were collected, and the check
applies to the current target. A valid zero-violation result can pass; an undiscovered mandatory
suite or unreadable source cannot. Mark missing proof explicitly without changing the criteria.

**Check a new or changed verifier.** Explain why a representative acceptable outcome passes and a
plausible wrong or partial outcome fails, using existing fixtures or reference examples when
available. Successful execution and complete collection do not establish that the check measures
the criterion. Put needed calibration into the contract; do not execute it during generation.
For judgment-based review, bind a concrete rubric to inspected evidence; unobserved dimensions
remain unknown. A different checker or model family alone does not establish grading quality.
Diagnose disputed grades against the original requirement without relaxing its acceptance rule.

Keep acceptance stable and the task list provisional. At first observation and each decision,
compare the requested usable/delivered outcome with current evidence along its actual path.
Reuse pending work in existing state; retain each item's outcome relation, necessity evidence,
actual status and next action. A green suite may cover only one part of the result. Derive necessary
in-scope tasks/checks even if absent from the initial list, without changing the accepted outcome
or approval boundaries. Only a material change to those decisions needs a user choice.

Plan one useful step ahead. Choose a small change when the cause is known; choose a discriminating
experiment when it is not. Before acting, state the expected observable result. Afterwards,
compare it with the actual result and use the difference to select the next step. A disproved
hypothesis can be useful progress when new evidence rules out a cause and changes the plan.

**Measure progress through evidence.** Use newly proved criteria, a reduced reproducible failure,
an eliminated cause, or confirmed delivery. Identify which observation demonstrates the change.
Do not count changed lines, commits, tool calls, paraphrased plans or a repeated assertion of
learning. Re-running the same test against an improved target is normal. Changing command text
while reproducing the same state is not progress. A finite diagnostic branch may advance once;
restating it cannot keep resetting the streak.

**Make adaptation bounded.** Track a short window of criterion + failure signature + attempted
approach + observed delta. After two attempts at the same failure without evidenced progress,
narrow the failing unit or change the hypothesis/check. An internal review threshold (for example,
three evaluated no-progress attempts) triggers a saved diagnosis and replan, not count-only
termination. An explicit user stop policy remains binding. If no productive safe action exists,
record the concrete blocker and resume condition rather than repeating failed work.
Record retryable infrastructure
errors and wait/backoff separately; neither creates progress nor resets the cumulative budget.
Count a recurring failure after a reverted fix as oscillation even when the wording changes.

**Reconcile the whole goal after each useful result.** A cleared plan or a review with no findings
is evidence about that plan/review. Before completion, inspect all original criteria, required
delivery and uncovered aspects of the requested outcome, not just the initial task list. Admit
a next task only when it is necessary for that outcome, repairs a caused regression or obtains
required proof. Prioritize by impact and dependencies.
Before first-VERIFY or later success, return to the original use/delivery path: all criteria,
required review/delivery and any newly uncovered original-purpose work must have current proof.
If so, finish without manufacturing work. A work unit is not a mandatory return boundary unless
the user selected a bounded pass. Continue productive safe work in the current execution; ordinary
execution alone does not configure cross-turn persistence. If only actual blockers/approval or
other-owner waits remain, checkpoint as incomplete with their conditions, not success.
Unrelated improvements
belong in a separate proposal; they do not extend this loop's goal or budget.

## Dependencies and conditional routes

Select the template's **Dependency gates** block only for closed work with actual prerequisites
between work items, conditional routes or a join. A simple edit/verify cycle needs no extra block;
open watchers keep their trigger/cursor rules. Do not decompose work merely to draw a graph.

Bind each gated next action to the prerequisite artifact or observation, its applicable target,
input/environment and evidence pointer. Reuse existing task/criterion references; a native task's
completed label is a locator, not proof that its result is applicable now. Put the decision in
existing pending work/evidence/next-action records, not a new registry or mandatory state schema.
Generation and narrow refinements still preserve existing state bytes.
Bind only prerequisites needed by that next action: knowing the current API specification can
enable independent client work before the API suite passes; require both proofs at their actual
integration join, not before every upstream action.

Distinguish **all-required prerequisites** from **conditional alternatives**. For a branch,
record the observed condition and chosen route; for a join, require every applicable prerequisite.
An observed false may legitimately select the alternative route; it is not an observation failure.
An unselected alternative needs no execution, but its exclusion needs evidence. This must not
make an original mandatory criterion or required review optional. An unknown condition is neither
pass nor fail: obtain the smallest authorized observation before selecting a dependent route.

| Situation | Decision to materialize in the contract |
| --- | --- |
| Prerequisite says done, but a relevant input changed | Reassess affected proof before dependent work; retain valid unaffected evidence |
| A supported route was selected by a valid observation | Advance that route; do not wait for the unselected alternative as another required input |
| A join requires API and UI proof, but only API is verified | Obtain the missing UI proof or repair; one success does not release the join |
| Observation failed or an external write has no acknowledgement | Keep the condition unknown; reconcile the actual artifact/receipt before routing or resending |
| Two tasks wait on each other | Diagnose the mistaken dependency or missing evidence; perform useful authorized repair/discovery without removing a real requirement |
| Only a real external condition remains | Retain its party, evidence and resume condition; follow the selected host's wait/stop rules |

An edit/verify/repair cycle may revisit a step with new evidence. Mutual waiting with no changed
condition is not progress. Apply the existing remediation and META-LOOP BRAKE rules, continue
independent authorized work where possible, and do not create a coordinator to monitor the same
wait. Revalidate only affected evidence on edits/resume; do not reset completed history, budgets
or tasks, or automatically repeat the prerequisite's side effects. Reuse the existing run owner
and native continuation; this block supplies no retry policy, timer, scheduler or runtime lock.

## Routine perspective and test stewardship

Materialize the CLOSED CORE's EXECUTE inventory and DECIDE zoom-out in the saved contract.
They are brief decisions using the current diff/state, not additional verification jobs. Meaningful
slice boundaries provide a regular occasion even when everything is green; disproportionate
local activity triggers a decision sooner. No timer, fixed attempt quota or separate audit ledger.

For a focused policy change, reason through only the applicable cases below. These are design
examples, not instructions to create fixtures or run this matrix on every iteration:

| Evidence already available | Required next decision |
| --- | --- |
| Existing regression exposes the exact fault | Reuse it; no automatic new test for the fix |
| This run added overlapping checks; distinct behavior remains covered | Consolidate locally and retain the needed assertions; no replacement quota |
| A concrete failure is not detectable by existing checks | Add/extend the smallest missing proof; test-count reduction must not suppress it |
| A failing or slow test has unclear value | Diagnose/retain; neither red nor cost alone proves obsolescence |
| Tests/helpers grow while the actual feature remains unwired | Reassess the dominant outcome gap and execute the needed integration/simplification; no extra audit suite |
| A successful slice closes a real gap | Briefly select the next unmet outcome; do not invent problems or force a strategy switch |
| All outcome and mandatory release evidence is current | Deliver/finish; no final inventory loop or new tests merely to demonstrate diligence |

A zoom-out changes the next action, not the accepted outcome. Removing self-invented busywork is
allowed; dropping requested behavior, genuine safety/release checks or missing proof is not.
Record changed decisions tersely in existing state. Unchanged decisions do not need extra logs.

## Recover an impediment before declaring a terminal blocker

Bind REMEDIATION SCOPE to existing project/user authority: necessary permitted repair actions,
their source and real boundaries. A missing command, dependency, local config or failing tool
can be a repair task inside the original outcome, not an external wait. Diagnose the first
failure and identify which assumption made the current route unproductive. Do not wait for a
failure quota to change strategy. Compare plausible authorized routes (prerequisite repair,
different implementation/tool/observation path, a smaller or reordered unit, isolation of the
failing part), select the cheapest useful discriminating action and execute it. Keep criterion,
failed assumption, changed approach, expected observation and actual delta in existing state.
No fixed alternative count, speculative search tree or extra test/review gate is required.
After two unchanged failures, the same route needs new evidence before reuse; changing command
wording or discussing alternatives alone is not adaptation. Repeat-safe infrastructure backoff
is allowed inside actual limits, but it is not outcome progress or a counter reset.
If consultation was authorized, ask for concrete alternative routes with evidence, triage the
reply and execute the useful next action; consultation receipt is not a terminal checkpoint.
Verify the repair/alternative's relevant effect, then return to the original pending criterion.
Narrowing or reordering work must not narrow the accepted outcome or weaken its evidence.

A terminal blocker needs an assessment that no productive authorized repair/alternative and
no independent safe work remains. Record diagnosis, actions/results or concrete reasons actions
cannot be tried, unresolved original requirements and what would unblock them. Do not try a
prohibited action just to produce failure evidence. Existing external/global authorizations carry;
do not invent new permission, ask again for existing approval, or turn every failure into a stop.
Surface the assessment in conversation for host evaluators that cannot read files themselves.
After a legitimate resume, recheck the unblock condition first and retain cumulative state.
Native impasse rules and stop/resume controls remain binding; no counter spoofing, Goal recreation
or automatic resume runner is supplied by this prompt.
User approval does not remove host sandbox/approval enforcement. A denied authorized repair is
a runtime boundary: use an available legitimate native approval path, not a repeated denied
operation or permission-setting bypass; otherwise record the minimum necessary user unblock
action and continue independent authorized work. A review/other-owner wait needs its party and
condition surfaced, not a repair attempt on another party's decision.

### Avoid coordination-only recovery

The core rules distinguish progress toward a prerequisite from delivery; both can matter, but
rewriting the same blocker or sending another packet must not restart a no-progress assessment.
Use these cases only when refining the corresponding policy, not as another recurring gate:

| Observed condition | Next decision |
| --- | --- |
| Output cannot be bounded; an agent called this a hold | Preserve the technical constraint, establish a bounded authorized probe and exit evidence; do not invent a user prohibition |
| No exact next source locator is known | Identify one useful authorized discovery question and bounded search, or its concrete restriction; do not require its answer as an entry condition |
| Helper/provenance work expands while the product waits | Return to the named unlock condition; use the minimal sufficient path and then perform the product action |
| User approved, recipient cannot verify origin | Preserve approval and diagnose the verification capability once; no quote replay, identity switch or repeated approval question |
| One delegation route is unavailable | Assess an already-authorized direct/existing route without violating ownership or independence; no speculative new agents |
| A plan, reviewer or helper is proposed only to organize another plan/review/helper for the same unresolved constraint | Apply META-LOOP BRAKE immediately: suppress the coordination branch and execute a useful product/discovery action; no new anti-loop monitor |
| Necessary prerequisite repair yields new evidence that changes the next action | Retain that real progress; do not suppress it merely because product acceptance is still incomplete |
| A suppressed route becomes useful after new evidence or a real boundary change | Reassess using that change, preserving history; a renamed task or document is not a reset |
| The requested deliverable is a revised loop contract | Finish the bounded contract change and deliver it; do not recursively optimize the refinement process |
| Every useful route is genuinely unavailable | Report the exact technical/authority gap, retain pending work and obey native stop rules; no claim that prompt text repairs the transport |

Keep these distinctions in existing state, not a new registry, per-turn questionnaire or audit.
A legitimate prerequisite repair counts when evidence changes the next action. It need not complete
a product criterion immediately; repeated bookkeeping with the same decision does not count.

## Keep state useful through interruption

Use the existing state format; do not install a database or migrate files merely for these fields.
Keep a compact current summary (goal/version, criteria/evidence, cumulative attempts, pending work,
recent failed approaches, selected next step, owner and stop status). For each limit/checkpoint,
retain value/unit, source (user/platform/agent-default), evidence and enforcement. Investigate
unknown provenance from original instructions/state; do not silently discard a real limit. Append terse attempt records
with evidence pointers; keep full tool logs outside the repeatedly loaded summary.

An attempt is one meaningful plan/action/evidence/decision cycle, not each command.
Reserve the attempt ID and increment cumulative consumption **before** its first action, including
a baseline check or bootstrap. Mark it running, then settle its outcome. An interrupted attempt
stays consumed. On resume, reconcile actual work and any uncertain effects before taking another
slot; do not repeat the action merely because its completion record is absent. At an applicable
user/platform limit, stop
new project work while still reconciling existing results, reporting and stopping the exact native
run. Agent-default review counts instead trigger internal replanning with history intact; do not
request another batch merely to extend that horizon. This is not unlimited-spend permission.
Persist each state update atomically when possible. Prose budgets are not hard host limits.

Define distinct decisions: continue (evidence supports the next action), change approach (stalled),
wait (known external condition), complete (all original requirements proved), and incomplete stop
(budget, cancellation or blocker). Record the concrete reason and resume condition. Only completion
emits FINAL. A native goal condition must also permit the declared incomplete terminal checkpoints;
stopping that execution must never be reported as achieving the project goal.

## Watchers: preserve event identity and effect outcomes

Bind the observable source, valid-reading conditions, occurrence identity, trigger, permitted
reaction, acknowledgement lookup and cancellation. Distinguish an entity ID from an occurrence ID:
two crashes of one worker are two events. Use a real source event ID or a persisted transition
generation (recovery followed by another failure); never invent a field the source does not expose.

Keep `last_seen` as the read frontier and `last_fired_digest` as confirmed dedup state. Preserve
unsettled events separately. Before a notification or action, save the occurrence key and intended
effect as pending. Afterward, record confirmed, definite failure, or unknown with receipt/evidence.
Advance the read frontier only once every observed event is durably represented or intentionally
ignored; advancing it must not discard pending work. Stop-on-event requires confirmed reaction.

On restart or timeout, reconcile pending/unknown effects through a receipt or authoritative state.
Do not blindly resend or mark them handled. A definite failure remains pending for bounded retry
within the same authority, selected independently of the read frontier. An unknown result without
a lookup stays blocked with a local handoff. Independent observations may continue. A key prevents duplicate effects only
if the destination enforces it; never promise exactly-once delivery from a cursor file alone.

Failed/partial observation is not an empty healthy tick: retain the previous frontier and report
the observation gap. Apply the cold-start/backlog policy only on the first valid observation, not
on every process restart. Bound retained receipts to the source's documented replay/retry horizon;
do not prune unresolved events or turn an old replay into a new occurrence.

## Check the design before saving

Walk a short concrete trace appropriate to the task: already satisfied; a real repair; repeated
failure; interruption before result recording. For a watcher, include the same event twice, a new
event on the same entity, and an acknowledgement lost after the reaction. State the resulting next
action and state transition. Repair any contradiction in the generated contract before delivering.
Do not execute the project or its launch commands for this assembly check.

Measure efficiency only when data exists: elapsed time and actual spend per accepted outcome,
including failed attempts and review. Gate duration estimates describe the gate portion, not total
wall time. Keep unmeasured values unknown; no universal acceptance-rate threshold decides value.

## Maintain the smallest effective contract

Each optional scaffold should address a concrete project need or observed failure. When the model,
host or tools change, reconsider inherited decomposition, reviewer cadence and context-management
workarounds. A historical workaround is a hypothesis about a limitation, not a permanent requirement.
Preserve explicitly required review, acceptance, authority and state; do not remove those controls
under the name of simplification. Narrow refinements still preserve unrelated contract choices.

For a generator change, compare one optional component at a time on representative cases, keeping
acceptance and authority fixed. Read the actual trace to distinguish a generator defect, a bad
grader and a host/tool failure. Record the checked model/host, capabilities, input/state and source
revision when available. Assembly examples and decision simulations establish only the behavior
they exercise; standalone scores do not prove behavior in the deployed Claude Code or Codex host.
Repeat model runs only to resolve observed variability or a declared reliability requirement,
never to select a lucky pass. Preserve failures as evidence and compare cost per accepted outcome.
