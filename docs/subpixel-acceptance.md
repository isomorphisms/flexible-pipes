# Subpixel host qualification

`subpixel-acceptance` is a concrete named pipeline, not another planning issue.
Its immutable inputs are recorded in `registry/subpixel-acceptance.json` and
materialized by `.github/workflows/subpixel-acceptance.yml`. Kitchen version 5
performs source preflight, builds the pinned ICK compiler and Ike, runs the actual
producer preview. Flexible Pipes seals the final result. The shared Kitchen Ike preparation
adapter runs the independently pinned ai-ci oracle. The caller checks the four
compiled source mutants and two forged-receipt negatives. FP captures each stage's real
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

The independent phase advances BUILD-CAMPAIGN-01 through the existing
[Flexible Pipes Ike adoption job](https://github.com/isomorphisms/flexible-pipes/issues/79).
Flexible Pipes owns the expected ordered rule and recipe events in
`tasks/subpixel/caller-plan.tsv`. It binds the admitted Grease executable as
Ike's external-source-file runner and supplies a digest-checked TSV of the four
recipe input paths. Kitchen checks the committed `subpixel/Ikefile` and its
checkout, then emits the standalone program. Two launches from unrelated
directories must emit exactly the independently assembled prefix and the
committed Kitchen body. The caller freezes the approved bytes and runs them
under the existing process observer. The observer requires the prepared
program's exact arguments and one successful launch of the pinned
`ike accept` executable with exit zero.

The ai-ci verifier checks the actual receipt against the caller plan, and the
existing Subpixel receipt checker verifies the runner and graph identities.
The caller rejects substituted programs, plans, bindings and Ike, stale source,
reused attempts, forged receipts and an actual successful no-recipe Ike run.
The final seal binds the observed launch, approved program, accepted receipt,
inputs and outputs.

The numeric oracle independently checks exact rational sample coverage and
alpha blending. Its transcript and the exact diagnoses of all four compiled
mutants are checked against caller expectations. The preview has an additional
byte-level check. Its expected P6 header is `P6\n192 72\n255\n`, followed by two
96 × 72 panels side by side in row order. For each `t = i/384` for
`i = 0…384`, use the cubic point
`P(t) = (8 + 57t + 69t² − 46t³, 62 − 168t + 360t² − 242t³)`.
With `s = |P′|`, unit tangent `T = P′/s` and normal `N = (−T_y, T_x)`,
the graph coefficients are `a₂ = (N·P″)/(2s²)` and
`a₃ = ((N·P‴)/s³ − 3(T·P″)(N·P″)/s⁴)/6`.
In panel `j ∈ {0,1}`, consider the radius-`(j+1)` neighborhood of each
rounded point. For each in-bounds pixel, project its 8 × 8 midpoint samples
(offsets `(2k−7)/16` on each axis) onto tangent/normal coordinates `u,v`
relative to `P(t)`. Union the samples satisfying `|u| ≤ 1.5` and
`|v − (a₂ + j a₃u)u²| ≤ 0.52` over `t`. A pixel with `n` occupied samples
has RGB channels `floor((255(64−n)+32)/64)`. These bytes match the earlier
host artifact and their SHA-256 is recorded in `caller-outputs.sha256`.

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
