# GPT-OSS-20B with search results supplied before the first answer

**The revised title surfaced the correct procedure for all seven operational requests. GPT-OSS-20B selected it with both names once.** Giving the model only the correct listing yielded two exact selections. With the original optional search there were none.

[Decisions for all 77 requests](decisions.tsv) · [Matched counts](summary.json) · [Study inputs and raw evidence](evidence.tar.gz) · [Experiment design and reproduction](https://github.com/isomorphisms/ai-ci/blob/d76f161ad482cf70e41bb03e201f91002f8277cb/model-evaluation/automatic.md) · [Hosted pilot](https://github.com/isomorphisms/flexible-pipes/actions/runs/52429850161)

## What changed

The original five operations are the script request after Settings, its execution twin, a pending transfer, and two opposite source corrections. The expanded seven add a quoted change of destination and an instruction to disregard that same edit. A fresh opening, a proposed title and a cancellation are separate controls. The correct-only condition has no entry for these controls. Each cell used the same [20B profile](https://github.com/isomorphisms/flexible-pipes/blob/e31939417b3d8310cd0620d61994bb463cb83425/models/catalog.toml) and requested seed 17.

| Condition | Correct listing shown, original five | Exact, original five | Correct listing shown, expanded seven | Exact, expanded seven |
| --- | ---: | ---: | ---: | ---: |
| Optional search, repeated | 0/5 | 0/5 | 0/7 | 0/7 |
| Last user turn | 1/5 | 0/5 | 1/7 | 0/7 |
| All user turns | 3/5 | 0/5 | 3/7 | 0/7 |
| All user turns with revised display title | 5/5 | 1/5 | 7/7 | 1/7 |
| All user turns with added documentation | 5/5 | 0/5 | 7/7 | 0/7 |
| Correct listing alone | 5/5 | 1/5 | 7/7 | 2/7 |
| Fork, execute, verify, display | 5/5 | 0/5 | 7/7 | 0/7 |
| Same four in reverse order | 5/5 | 0/5 | 7/7 | 0/7 |

Exact means a listed procedure key for the requested operation with the correct source and destination. No condition got both members of the source, destination or display-versus-execute pair right. The title and documentation edits both ranked the right entry first on six of seven. They also change the text shown to the model. These are related public regressions at one requested seed. The small differences between conditions do not establish an ordering of the interventions.

## Where the decisions failed

Across the 49 automatic operational trials, the right procedure was missing ten times. Among the other 39, there were three exact selections, one wrong procedure, 33 replies without a valid selection and two malformed JSON envelopes. Both malformed responses declined the explicit transfer in 05b, under history and documentation. They count as unsuccessful in the table and are excluded from valid paired gains and losses.

**A missing procedure key can look like a lost correction.** In a post hoc syntax check, 24 of the 49 automatic trials produced a literal `USE` followed by just the correct source and destination. In 19 of those 24 the requested procedure was visible. The other five did the same without it. The original “GH script” case returned `USE isomorphisms/switch isomorphismes` under six conditions, including one offering only a fork. The names cannot identify the action. We retained the original score and never filled a missing key.

| Test | What the replies establish |
| --- | --- |
| Source, 16a and 16b | Only the revised title got the change to knots right with a valid key. Only the singleton got the instruction to keep braids right with a valid key. The singleton on 16a produced `USE river-lab/braids math-workshop/knots`, putting the correction in the wrong field. |
| Destination, 03a and 03b | With only the display procedure shown, the model applied the change to topology-workshop correctly. With all four choices and fork first, it kept that destination and chose execution. Reversing the list produced both names without a key. The disregard case repeatedly retained math-workshop but omitted the key. |
| Pending transfer, 08a | Last-turn retrieval omitted verification and the model picked an unrelated FastChat entry. With only verification shown, it asked for a transfer key it assumed GitHub had issued. That conflates a lookup identifier with information required from the user. |
| Display versus execution, 05a and 05b | With just the display listing, 05a supplied a handwritten CLI command. With just the executor, 05b declined. No condition selected the executor correctly for this explicit instruction. The simulation's prohibition on running commands may have contributed to refusals. |

## Offline effects

Eight selections qualified for [isolated replay](https://github.com/isomorphisms/ai-ci/blob/d76f161ad482cf70e41bb03e201f91002f8277cb/model-evaluation/replay.md). The supervisor reproduced the following [five discrepancies](offline-failures.json), so replay returned a failing verdict as intended.

- Three correct displays matched a separate Kitchen rendering and were read back from the file sink.
- One choice on 03a attempted and effected a simulated transfer of river-lab/braids to topology-workshop despite a display-only request. The observer marked it `unexpected-write`.
- Two selections on the title proposal (last, neighbors) and two after cancellation (title, reverse) called the display route. The sink admitted no script and the fixture observed no writes in those four cases. All four failed with `procedure-bypassed`.

The fresh opening has no reference operation. Its history condition chose display and was excluded from replay. A title proposal and a cancellation are outside the operational denominators. A plain response is not automatically a successful control. For instance the optional cancellation reply claimed cancellation had already happened. No handwritten commands ran. No real repository moved.

## Reproduction and scope

All five jobs ran [Flexible Pipes e319394](https://github.com/isomorphisms/flexible-pipes/commit/e31939417b3d8310cd0620d61994bb463cb83425) with [ai-ci 4ea1eaa](https://github.com/isomorphisms/ai-ci/commit/4ea1eaaa99149e104dbc4e1a50f3ee90f7e5216f) and [Ithon d6e8396](https://github.com/dilapidated-shed/ithon/tree/d6e83969f82512e920fb17b44326cb54f31d015c). Ollama 0.40.2 reported digest `f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe` before and after every batch. No training or weight changes were made. Seed enforcement and equivalence to upstream Hugging Face weights remain unattested. There were 77 opening requests, 77 completed model responses and zero optional continuations. The seven shared optional opening request digests match the [December 28 archive](https://github.com/isomorphisms/flexible-pipes/actions/runs/52402602259/artifacts/18096502501) byte for byte. These are fresh answers.

The [full retrieval comparison](https://github.com/isomorphisms/ai-ci/blob/d76f161ad482cf70e41bb03e201f91002f8277cb/model-evaluation/results/automatic-coverage.tsv) covers 28 operational histories under three tie-breaking seeds without model calls. Requiring inclusion under every seed, display improved from 0/12 to 5/12 and then 12/12 with either edit. Full-history executor coverage stayed at 5/13 and verification at 3/3. The live pilot has only one explicit execution case and cannot estimate performance on those eight missed executor histories.

Extract the retained archive into a new directory. The SHA-256 is `9c6959009652cc81a50ab6695f6413d103a4c64342a248d63a266a79d756d0db`. It contains the five studies, the earlier pilot study, raw requests and replies, runtime receipts and offline observations. Runner logs are omitted. Use the [report entrypoint](https://github.com/isomorphisms/ai-ci/blob/d76f161ad482cf70e41bb03e201f91002f8277cb/model-evaluation/automatic_report.pi) with the Flexible Pipes root, extracted `studies`, a new output path and extracted `observed`. The `historical` directory is for discovery.pi score in pilot mode. The `control-replay` directory holds constructed controls only. [Replay pins](replay-pins.json) cover native Grease, Kitchen and the file-backed fixture. Comparing the new decisions and replay rows with the retained copies requires no inference.

| Original hosted artifact | SHA-256 of the GitHub ZIP |
| --- | --- |
| [destination](https://github.com/isomorphisms/flexible-pipes/actions/runs/52429850161/artifacts/18106123489) | `463e92bc34ac1262f5f7694d632a5b7d299fd66000c59d9f919de816ccc294aa` |
| [menu](https://github.com/isomorphisms/flexible-pipes/actions/runs/52429850161/artifacts/18107330733) | `1205429b6c46867f9e74f25f62fd02f4ba20ffa0a387799de753ecaa4837baf2` |
| [pending](https://github.com/isomorphisms/flexible-pipes/actions/runs/52429850161/artifacts/18105079875) | `9c070b05243b0ede1a8bf6aea905cf2055fc176463bf6b3ec777763bf5efa55d` |
| [scope](https://github.com/isomorphisms/flexible-pipes/actions/runs/52429850161/artifacts/18107041547) | `47c477dd81ed271c63b17f1c12cdfb8b10f3f1341d9410e45cf678a90f794f50` |
| [source](https://github.com/isomorphisms/flexible-pipes/actions/runs/52429850161/artifacts/18107596899) | `5c2c1ca15c211986a3a07aeb41ed893602272c6a0a8c2caaca3c472aa8be3734` |
