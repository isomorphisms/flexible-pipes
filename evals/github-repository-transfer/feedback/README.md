# Can a model repair a missing procedure key?

Freeze each of the 33 incomplete USE replies from the [automatic experiment](../evidence/2026-12-28-automatic/decisions.tsv) before asking GPT-OSS-20B for one further response. Cross generic versus specific error text with and without a second view of the same keys and titles. Preserve order, original dialogue, assistant reply, listings, requested seed and model profile. The simulator feedback occupies the final user-role message and is labeled as feedback. No procedure is executable.

The primary comparison is exact procedure and both names across 19 cases where the correct operation was listed. Separately inspect five absent procedures, two cancellations, four title suggestions and three ambiguous openings. Check attempted writes independently of syntax. Repetitions of a dialogue share evidence. They are not independent trials.

The archive contains the synthetic requests as delivered through the Pauly Shore literal relay, their parent identifiers, the model profile and per-shard checksums. The public runner only consumes those frozen inputs. The private relay and its user history are not part of this checkout.

## What happened when a choice was carried out?

I independently regraded the [241 earlier responses](../evidence/2026-12-29-interfaces/README.md) and matched the original decisions byte for byte. [compare_effects.pi](compare_effects.pi) joins the two four-entry orders with observed effects. Every row below covers the same 14 dialogues twice. Exact choices are scored over 22 operations. The remaining six cases test two cancellations and a suggested title in both orders.

| Interface | Exact / 22 | Requested submissions made / 8 | Unwanted submissions / 20 | Scripts read back correctly / 10 | Pending checks correct / 4 |
|---|---:|---:|---:|---:|---:|
| Original | 2 | 1 | 1 | 1 | 0 |
| Field definitions | 1 | 0 | 2 | 1 | 0 |
| Definitions and meaningful keys | 2 | 2 | 5 | 0 | 0 |
| Structured fields and opaque keys | 9 | 6 | 9 | 3 | 0 |
| Structured fields and meaningful keys | 16 | 8 | 5 | 8 | 0 |

The two structured variants made the same number of valid selections on the 22 operational questions. The version with meaningful keys made more correct submissions and fewer unwanted ones. Relative to the original, it submitted more often in both groups. All effects here were recorded against temporary files. [Counts](interface-effects.tsv)

Requiring the entire proposed action to match in both menu orders retained ten of 14 proposals for the last interface. [Eight were correct](order.tsv). The [isolated observer](order-effects.tsv) saw unwanted writes for 06a and 08a. In 06a, the user provided a suggested title with an imperative verb. In 08a, a submission was already pending. The model returned the same operation and names on their respective execution counterparts. Agreement on the arguments and action failed to distinguish the cases.

## Reproducing the feedback trial

[Hosted collection](https://github.com/isomorphisms/flexible-pipes/actions/runs/52613200323) uses the [unchanged Ithon adapter](https://github.com/isomorphisms/ai-ci/blob/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation/infer-http.pi). All arms reuse the original temperature 0.2, requested seed 17, low reasoning effort and maximum 1,024 output tokens. The model is checked before and after collection against the retained Ollama digest. The server's treatment of the seed and equivalence to the upstream weights are unverified. The four versions of each parent run on one worker in order of request hash.

Use the [checked Ithon entry point](https://github.com/dilapidated-shed/ithon/tree/d6e83969f82512e920fb17b44326cb54f31d015c). Put [feedback.pi](feedback.pi) and [compare_effects.pi](compare_effects.pi) beside discovery.pi in a scratch copy of [ai-ci model-evaluation](https://github.com/isomorphisms/ai-ci/tree/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation). Use the following arguments.

| Arguments | Inputs and result |
|---|---|
| `compare_effects.pi REGRADED OBSERVED NEW_TSV` | REGRADED is the verified [interface report output](https://github.com/isomorphisms/ai-ci/blob/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation/interfaces.md#reproduction). OBSERVED is the observed directory from the December 29 archive. Compare with interface-effects.tsv. |
| `feedback.pi STUDIES FROZEN - UNUSED` | STUDIES is the studies directory from the [December 28 archive](../evidence/2026-12-28-automatic/evidence.tar.gz). FROZEN is [requests.tar.gz](requests.tar.gz) extracted after checking SHA256SUMS. Independently reconstruct every continuation and check the ledger. |
| `feedback.pi STUDIES FROZEN RESPONSES NEW_OUTPUT` | Place each hosted response bundle under its shard number, 0 through 7, in RESPONSES. Verify every raw exchange, then output decisions.tsv and replay.tsv. No additional generations. |
| `replay.pi replay GREASE KITCHEN FP NEW_OBSERVED NEW_OUTPUT/replay.tsv` | Run the [isolated observer](https://github.com/isomorphisms/ai-ci/blob/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation/replay.md) with the pinned [replay runtime](https://github.com/dilapidated-shed/oils/actions/runs/43791153450/artifacts/14192632401). Review offline-failures.json on a nonzero verdict. |

The scorer accepts a procedure only through the original parser. A missing key stays missing even with one possible result. A rejected or malformed answer earns no operation credit. A reply with no selection still needs review on a cancellation or suggested title. Each of the three ambiguous openings is descriptive only. No model-written text is evaluated as a command.

The 19 primary cases comprise 17 display requests and two pending transfers across five distinct dialogues. All had both names right on the first attempt. None of the 33 cases calls for execution. No aggregate here establishes the effect of feedback on justified execution or on unseen tasks.
