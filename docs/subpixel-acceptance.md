# Subpixel host qualification

`subpixel-acceptance` is a concrete named pipeline, not another planning issue.
Its immutable inputs are recorded in `registry/subpixel-acceptance.json` and
materialized by `.github/workflows/subpixel-acceptance.yml`. Kitchen version 5
performs source preflight, builds the pinned ICK compiler and Ike, runs the actual
producer preview, then runs the independently pinned ai-ci oracle, four compiled
source mutants and two forged-receipt negatives. FP captures each stage's real
exit status, output hashes and the executing control commit. Child timeouts bound
the compiler build and subsequent executions.

The disposable workflow invokes the existing maintained runner with the selected
FP head and GitHub run attempt in its environment:

`python3 /absolute/fp/scripts/run-pipeline-legacy.py subpixel-acceptance --param workspace=/absolute/fp`

Run from the same FP checkout. The runner resolves stage working directories from
its own source, so the caller's launch directory does not select inputs. The one
absolute parameter is checked by the pinned Kitchen recipe. Missing parameters,
changed runtime/recipe digests and mismatched producer revisions are tested to
stop before build. Previous output directories are refused rather than reused.

In the independent phase, Flexible Pipes supplies `tasks/subpixel/caller-plan.tsv`
for the committed `accept` rule and its one `sh accept.sh` recipe, using the
literal `POSIX-system()` runner. It compiles the independently pinned ai-ci
verifier with ICK, checks the committed Ikefile and previously observed Ike
digests, and freezes the attempt inputs before invoking Kitchen. The Ike digest
comes from two independent runs of the same pinned FP bootstrap. An external
process trace requires exactly one successful launch of the pinned Ike
executable with target `accept` and records its process exit. The caller checks
the fresh receipt against its plan and separately rejects an actual successful
Ike run with no recipe events. The numerical oracle and existing receipt
negatives still run inside Kitchen. The retained `ike-caller/` observations
bind the attempt, plan, source guards, launch, accepted receipt and oracle
outputs. The trace observes a source-pinned disposable host fixture running
under one runner account.

The workflow builds the pinned native D Grease fixture runtime from source using
ai-ci's shared action. The staged `_subpixel/grease` must match both the committed
digest and the action's retained build receipt before any recipe runs. This is
the disposable Linux x86_64 host fixture scope. The executable pin comes from
repeated builds in the Flexible Pipes workspace. The same action built a
different executable in the ai-ci workspace.

The preexisting Python FP
controller and the retained producer/ai-ci POSIX recipe interfaces remain
explicit migration debt.
Host GCC/Make build ICK itself; only ICK compiles Ike and consumer/oracle C.
The host driver then links those objects with the declared Linux runtime.

The workflow qualifies this draft registration at the exact checked-out head.
It does not deploy the separate protected admission service, dispatch a coding
model, grant merge/publication authority, implement the whole-curve engine, or
qualify Android. `result.tsv` preserves those boundaries. Future producer edits
require a reviewed producer pin and corresponding independent oracle update.
The next implementation remains the existing FP issue #145.
