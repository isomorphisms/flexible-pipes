# Does the shop know whether to add the gold shoes?

[The question](https://github.com/walnut-burgundy/Eisenbud-Harris/issues/1) is what can be derived from the construction of a measured variable. The [display example](https://github.com/walnut-burgundy/Eisenbud-Harris/tree/notes/modcloth-design-ideals/notes) asks whether the same two-way reports could justify opposite recommendations.

[modcloth-pooled](../pipelines/modcloth-pooled.json) runs through the [exploratory runner](invocation.md#existing-generic-execution). The [consumer workflow](https://github.com/walnut-burgundy/Eisenbud-Harris/blob/notes/modcloth-design-ideals/.github/workflows/modcloth.yml) owns the source pins, fresh run directory and executable paths. All parameters are absolute paths. Use only trusted checkouts.

1. `m2` runs the original `design` script on the seven observed displays.
2. The same Macaulay2 runs `measurement`. It eliminates slot probabilities and checks the implications of pooling. Its four output rows give the assignment label, the mass of 110, the numerator of the sales change and the mass with at least two slots filled. The common mass unit is 1/4000.
3. `ithon` runs Econometrician's [independent enumeration](https://github.com/bl4ckb4ll/econometrician/blob/08b880af179782f95649be0fc6705cb8e8c2bb05/notes/three-factor-displays/check_pooled.pi). Pass the script as `check` and this run's second-stage stdout as `observed`. The checker reconstructs the tables from their margins and requires exact agreement on every row.

For a replay, set a fresh numeric `GITHUB_RUN_ID` and an absolute `FLEXIBLE_PIPES_RUNS_ROOT`. Run `scripts/run-pipeline-legacy.py` with Python 3, pipeline name `modcloth-pooled` and one `--param name=value` for each parameter. The value of `observed` must be `$FLEXIBLE_PIPES_RUNS_ROOT/modcloth-pooled-$GITHUB_RUN_ID/02-measurement/stdout.bin`. The runner creates this file and refuses to reuse a run directory. The consumer must bind that path to the current run. The generic runner accepts caller-supplied paths.

The receipt records command exits and output hashes. Its scope is exploratory. A successful run checks the synthetic example. The actual assignment procedure and stability of sales rates require separate evidence.
