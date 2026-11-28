# Design a loop with a graph

Use this when the user wants to design or edit a flow, supplies one to build from, or an
actual dependency, branch, join, or recovery route would benefit from explanation. Do not
turn a normal edit/check cycle into a graph unless the user asks to see it.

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

After the user edits a material decision, replay one representative observation against the
old and new routes. State what changes, what now waits, and what can still proceed, in one or
two sentences outside any paste block. For example: “A verified absence previously led to
creation if authorized; now it leads to drafting and waits for your approval before publishing.
A timed-out lookup still never authorizes creation.” Do not add an approval step unless the
user chose it or a real authority boundary requires it.

A design-only or materially undecided graph is an inline draft by default. If saving is
requested, use a separate short Markdown path outside active contract/state/launch paths.
Do not register it, configure a runtime, change existing files, or show a paste-ready launch.

## Adopt into a runnable loop

When the user requests runnable output and the routes are resolved, walk a success, an
unknown observation, and any join or return route that materially affects the result.
Check current evidence after a prerequisite changes, distinguish selected alternatives from
all-required inputs, and reconcile an uncertain external effect before replaying it.
Missing future observations are fine if their safe routes are explicit.

Put accepted closed-work routing in **Dependency gates** only, using readable condition/action
rows or bullets. Do not keep a second editable execution graph. Optional chat diagrams are
views, not policy. For a watcher, bind the accepted flow to existing observation, cursor,
action and reconciliation sections instead. Preserve the scope, authority, state and native
owner. Do not replace a live contract with an unapproved design or add a graph runtime.
For a simple loop, the graph can just be “change -> verify -> finish or revise”; no extra gate.
