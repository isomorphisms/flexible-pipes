# Registered Android native APK producer (candidate)

Run the existing pipeline runner using the registered operation named
android-native-apk, with a build host that has already materialized and
verified the input checkouts and ICK object. The application table binds each repository to its reviewed recipe, contracts
and APK names. An individual request cannot choose a recipe or omit a package.

Required environment for Wegert (the five-field ICK object recipe):
  FP_ANDROID_REPOSITORY (an entry in registry/android-native-applications.tsv)
  FP_ANDROID_SOURCE_SHA (full exact 40-character Git commit)
  FP_ANDROID_APP_ROOT (verified checkout at that revision)
  FP_CATFOOD_CHECKOUT (pinned policy checkout)
  FP_AICI_CHECKOUT (pinned policy checkout)
  FP_ANDROID_NDK_CHECKOUT (pinned direct packager checkout)
  FP_ANDROID_ICK_OBJECT (actual source-built ICK AArch64 object)
  FP_ANDROID_ICK_OBJECT_SHA256 (exact object bytes)
  FP_ANDROID_OUTPUT_DIR (new output directory)
  ANDROID_HOME and ANDROID_NDK_HOME (build-host Android SDK/NDK)

Invoke:
  python3 scripts/run-pipeline-legacy.py android-native-apk

The command uses the *registered* application recipe and source revision to
produce both required APKs. It then constructs the exact target/APK map and
delegates artifact acceptance to AICI's independently approved Cat Food
companion-plan gate. AICI failure fails the entire pipeline. The runner's
stage receipt distinguishes build output from independent artifact approval;
the operation never reports physical-device PASS.

Cat Food #128, android-NDK #18 and AICI #230 are now accepted on main,
at merge commits 395cdb37a542e653b77d606879bcb78362f2485e,
2b93dc9a84641e5f7eeb373c4360ff0538facd78 and
35cb2749be232e6cd0ac9d9ae3e33266b1d19aa3 respectively. The producer checks
ancestry against the `catfood`, `android-NDK` and `ai-ci` branches,
respectively, before execution. Wegert #72
retains unique paired NativeActivity work after #73 and is being reconciled
against actual main. Current-head missing-input, tampered-object and
unregistered-recipe negatives pass, as do the existing preflight fixtures.
Hosted execution of this exact registered operation remains required; fixture
registration is not a positive producer or artifact receipt. It cannot publish
completed builds on the strength of an unmerged policy or unverified ICK object.
Bash and the legacy Python runner are migration debt, not a newly authorized
general shell/scheduler framework.

## Paired NDK applications

Crystal runs one recipe for Halite, Quartz, Bismuth and Pyrite. Flower runs
one recipe for its own package. Each six-field row in
[the application table](../registry/android-native-applications.tsv) adds a
package ID. All the rows for a repository must have a common Grease recipe
and unique contracts, packages and output names. Register both file names
and one split Cat Food contract per package. Never select a single row as a
shortcut to build one model.

Use the same checkout, source and output variables as above. For these
NDK recipes replace the two Wegert object inputs with absolute paths for
`GREASE_BINARY`, `ITHON`, `ICK` (the host verifier compiler) and
`AICI_ANDROID_BUILD_TOOLS`. Supply the reviewed dependencies of the app
recipe separately. All inputs must be clean sibling checkouts. The build
host provisions them at exact revisions. The app source is checked against
its origin and full SHA. The host verifies both NDK targets in
`ci/build-toolchain.tsv` against ai-ci. It never chooses a different compiler
to make an unsupported Android stage pass.

From the Flexible Pipes checkout choose one operation and a new output
directory for each run.

* `python3 scripts/run-pipeline-legacy.py android-native-apk-candidate`
  exercises a test build with candidate policy pins. It checks the signed
  package, SDK, label, launcher, version agreement and test signer on both
  phones. It issues no independent companion receipt.
* `python3 scripts/run-pipeline-legacy.py android-native-apk` requires
  approved Cat Food, ai-ci and android-NDK ancestry before invoking the
  recipe. It additionally requires an independent ai-ci companion receipt
  per package. A failed registered run never falls back to candidate mode.

Cat Food selects the maintained phone plan before compilation. The recipe
reads `$FP_ANDROID_PLANS/<package>/android-plan.tsv` and builds into the new
`FP_ANDROID_OUTPUT_DIR`. Both operations replay Cat Food against the actual
APK map. Only a complete run populates `paired/run.tsv` and the per-package
plans, maps and native coverage digests under `paired/<package>/`. Discard
partial output on failure. The runner reports exploratory execution. These
operations confer no deployment authority, release identity, install or
physical-device evidence.
