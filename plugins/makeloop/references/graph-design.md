# Design a loop with a graph

Use this when the user asks to design, review, edit, or build from a flow. For ordinary
generation, report a concrete unnecessary wait, missing branch, or wrong join as prose
only; do not add the editable table by default. If explicitly asked to show a single
edit/check cycle, show the cycle without extra gates.

## Show a draft that the user can change

Use short editable Markdown rows (condition | next action | why), with stable step or criterion
names. Show the smallest relevant slice: what must wait, what can proceed independently,
which branches converge, and what evidence changes the next action. Give one concrete
editing suggestion and its consequence. Accept pasted tables, arrows, or prose; normalize
their meaning instead of requiring a diagram language.

| Observation | Next action | Why |
| --- | --- | --- |
| Matching PR verified | Update that PR within scope | No second PR is needed |
| Verified no matching PR | Create one only if authorized | A successful lookup is not permission |
| Lookup failed or timed out | Hold create/update; draft PR text | Unknown is not absent |

Ask only about unresolved facts or decisions that change a route: for example, “What
observation is enough to establish that no matching PR exists?” Do not re-ask an answered
question or turn a simple loop into a graph interview. An observation to be made at run time
does not need a question if the route for each relevant outcome is already clear.

### Replay a material edit before presenting it

Use `python3 <skill-root>/scripts/replay-routes.py` with JSON on stdin; resolve the script
relative to this reference (one directory up), not the user's project. Invoke it, rather
than simulating results in prose. Build the payload from the two versions of the same table:

```json
{
  "before": [{"id": "R3", "when": {"lookup": "absent"}, "next": "create_if_authorized"}],
  "after": [{"id": "R3", "when": {"lookup": "absent"}, "next": "review_before_create"}],
  "cases": [{"id": "confirmed_absence", "observation": {"lookup": "absent"}}]
}
```

This is a transport format, not a second saved policy. Use named string observations and
one next-action label per row. Conditions are ANDed exact matches; an omitted condition is
unconstrained and a missing observation never matches a required value. Encode exclusions
explicitly instead of relying on row order. Reuse a next-action label only for the same action.
The response includes the matching row IDs, distinct actions, and status (matched, undefined,
or conflict) on both sides. Report any undefined or conflicting material case rather than
picking a default or marking the draft ready. If the helper is unavailable or fails, show
the editable draft and say replay was not verified; do not claim a validated launch from it.

Use the changed route and material unchanged counterexamples. For a PR flow a successful,
complete search of the agreed scope with zero matches is confirmed absence; a failed or
partial lookup, including timeout, is unknown. Test both, as well as a confirmed match and
an uncertain prior create. Make the prior-effect condition explicit and exclusive: reconcile
before another create. Within the affected route, include the review pending/approved/denied
or unknown outcomes if review was added. Keep independent description drafting available;
when preserving existing text, fetching it still precedes updating that PR. Review is not
permission to create. Use one or two sentences outside paste blocks to report what changed
and what can still proceed. Replay predicts routing for supplied observations; it does not
classify live observations, run actions, enforce permissions, or verify native concurrency.

### Keep drafts separate

A design-only or materially undecided graph is an inline draft by default. If saving was
requested, write a separate short Markdown file such as `pr.draft.md` in the project root,
using an unused name. Never target a contract/state/launch file, register the draft in
`.loop/INDEX.md`, configure a runtime, or show a paste-ready launch. Return from the
design path before any normal refine/save steps.

## Adopt into a runnable loop

When the user requests runnable output and the routes are resolved, replay a success,
an unknown observation, and any join or return route that materially affects the result.
For a first draft with no user edit, use the same routes as both inputs to check coverage.
Check current evidence after a prerequisite changes, distinguish selected alternatives from
all-required inputs, and reconcile an uncertain external effect before replaying it.
Missing future observations are fine if their safe routes are explicit.

If the existing contract is in use or its use cannot be determined, save the accepted
contract under an unused short versioned path (e.g. `.loop/pr-v2.md`). Do not overwrite
the current paths, point the old index alias at the new version, create a second state
owner, or offer a competing launch. For a continuation, keep the existing state path and
wait to expose a launch until the existing ownership/readiness check confirms a safe
handoff. Preserve the old contract even when the new version is ready.

Put accepted closed-work routing in **Dependency gates** only, using readable condition/action
rows or bullets, carrying the tested conditions and actions without paraphrasing their
meaning. Observation definitions may be referenced, not duplicated as routing. Do not keep
a second editable execution graph. Optional chat diagrams are
views, not policy. For a watcher, bind the accepted flow to existing observation, cursor,
action and reconciliation sections instead. Preserve the scope, authority, state and native
owner. Do not replace a live contract with an unapproved design or add a graph runtime.
For a simple loop, the graph can just be “change -> verify -> finish or revise”; no extra gate.
