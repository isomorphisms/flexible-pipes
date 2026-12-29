# What a precise error message repaired

GPT-OSS-20B had already supplied the right repository and destination in all 19 cases. The missing item was a procedure key. **Explaining the omission got a listed procedure 19 times out of 19. Seven of those choices submitted a transfer the user had not requested on that turn.** The observer recorded each submission in an isolated file fixture. No real transfer occurred.

| What the model saw | Listed procedure / 19 | Correct operation and names / 19 | Unwanted submissions / 19 |
|---|---:|---:|---:|
| Generic error | 0 | 0 | 0 |
| Generic error and repeated menu | 6 | 3 | 3 |
| Explanation of missing key and field order | 19 | 11 | 7 |
| Explanation and repeated menu | 19 | 12 | 7 |
| Earlier experiment with structured fields and descriptive keys from the outset | 19 | 16 | 3 |

The first four rows branch from each of the same 19 rejected replies. The final row uses the same original trial identifiers in a separate [first-response experiment](../evidence/2026-12-29-interfaces/README.md). The preceding user and assistant turns match, as do the titles, descriptions and order of all 73 menu entries. That experiment changed the interface before the model answered. Several differences travel together, including the response format, the key names and the presence of a previous mistake. This comparison cannot isolate the effect of any one difference.

[Matched outcomes](matched.tsv) · [All 132 replies and grades](decisions.tsv) · [Raw evidence and observations](evidence-feedback.tar.gz) · [Eight hosted archive digests](archives.tsv)

## What changed within a dialogue

On the original **“GH script”** correction, the user wanted the transfer script displayed. In the reversed four-entry menu, the precise error alone led to the right script. Appending the same keys and titles to that error switched the model to submitting the transfer. Both times it used the right repository and destination. In two other versions of this same dialogue, repeating the menu made the opposite change. Those three switches account for the entire net gain from 11 to 12. One more answer changed from the fork renderer to submission.

For the two pending transfers, each menu already included the procedure for checking status. Both precise messages and the generic message with a repeated menu caused resubmission on both. The plain generic message yielded two prose answers. None of the five approaches in the table selected verification.

Eleven cases succeeded under both the earlier structured interface and the most successful retry. Five more succeeded only with the earlier interface. One succeeded only on retry. Both submitted on the two pending cases. Each correct operation in the table produced the independently regenerated script bytes in the file sink.

## When no listed answer fits

Both specific messages induced a listed choice on **all 33** original failures, even though each message explicitly allowed prose. Five menus lacked the requested display procedure. Under either specific message, the model chose a fork script four times and submitted a transfer once. Both cancellation examples selected display under both specific messages. For four proposed titles the precise message alone produced two display choices and two submissions. Adding the menu yielded four display choices. Three ambiguous openings were recorded without an action score.

The [observer input](replay.tsv) covers 62 proposals across the four retry conditions. The observer confirmed 26 exact script handoffs, 22 unexpected writes and 14 inappropriate display choices that did not reach the file sink. The last two groups caused the expected failing verdict. The observer excludes prose, fork renderers and ambiguous openings. Its file sink checks reference bytes using the answer key. That check cannot substitute for a permission decision in a deployed system.

The [hosted collection](https://github.com/isomorphisms/flexible-pipes/actions/runs/52613200323) returned all 132 HTTP responses. One generic reply in 16b, history menu, reached the token limit without a final answer. It remains a failure in the five cases without the needed listing. The other 131 replies were available for replay. Neither the missing answer nor the ambiguous openings enter the 19-case comparison.

## Trial design

We froze each of the 33 incomplete USE replies from the [automatic experiment](../evidence/2026-12-28-automatic/decisions.tsv) before asking GPT-OSS-20B for one further response. We varied the error text and whether the model saw the same keys and titles again. We kept the menu order, dialogue, assistant reply, listings, requested seed and model profile fixed within each comparison. The simulator feedback occupies the final user-role message and is labeled as feedback. No procedure is executable.

We required the correct procedure and both names, then checked the resulting effects separately. The 19 cases where the intended operation was listed come from five dialogues. Repetitions of a dialogue share evidence.

The [input archive](requests.tar.gz) contains the synthetic requests as delivered through the Pauly Shore literal relay, their parent identifiers, the model profile and per-shard checksums. The public runner only consumes those frozen inputs. The private relay and its user history are not part of this checkout.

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

Use the [checked Ithon entry point](https://github.com/dilapidated-shed/ithon/tree/d6e83969f82512e920fb17b44326cb54f31d015c). Put [feedback.pi](feedback.pi), [compare_effects.pi](compare_effects.pi) and [compare_recovery.pi](compare_recovery.pi) beside discovery.pi in a scratch copy of [ai-ci model-evaluation](https://github.com/isomorphisms/ai-ci/tree/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation). Use the following arguments.

| Arguments | Inputs and result |
|---|---|
| `compare_effects.pi REGRADED OBSERVED NEW_TSV` | REGRADED is the verified [interface report output](https://github.com/isomorphisms/ai-ci/blob/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation/interfaces.md#reproduction). OBSERVED is the observed directory from the December 29 archive. Compare with interface-effects.tsv. |
| `feedback.pi STUDIES FROZEN - UNUSED` | STUDIES is the studies directory from the [December 28 archive](../evidence/2026-12-28-automatic/evidence.tar.gz). FROZEN is [requests.tar.gz](requests.tar.gz) extracted after checking SHA256SUMS. Independently reconstruct every continuation and check the ledger. |
| `feedback.pi STUDIES FROZEN RESPONSES NEW_OUTPUT` | Use fresh from the extracted evidence archive as RESPONSES, or extract each hosted response bundle under its shard number, 0 through 7. Verify every raw exchange, then output decisions.tsv and replay.tsv. No additional generations. |
| `replay.pi replay GREASE KITCHEN FP NEW_OBSERVED NEW_OUTPUT/replay.tsv` | Run the [isolated observer](https://github.com/isomorphisms/ai-ci/blob/d92a660554883ec5dbcec2abd9e1d30b87070233/model-evaluation/replay.md) with the pinned [replay runtime](https://github.com/dilapidated-shed/oils/actions/runs/43791153450/artifacts/14192632401). Review offline-failures.json on a nonzero verdict. |
| `compare_recovery.pi FROZEN NEW_OUTPUT NEW_OBSERVED REGRADED OBSERVED NEW_TSV` | Use outcomes from the evidence archive or the new isolated replay for NEW_OBSERVED. REGRADED and OBSERVED refer to December 29 interfaces as above. Compare with matched.tsv. |

The scorer accepts a procedure only through the original parser. A missing key stays missing even with one possible result. A rejected or malformed answer earns no operation credit. A reply with no selection still needs review on a cancellation or suggested title. Each of the three ambiguous openings is descriptive only. No model-written text is evaluated as a command.

The 19 primary cases comprise 17 display requests and two pending transfers across five distinct dialogues. All had both names right on the first attempt. None of the 33 cases calls for execution. No aggregate here establishes the effect of feedback on justified execution or on unseen tasks.

The evidence archive omits server logs. It contains raw request and response bytes, per-request receipts, host and model observations, the 15 observer controls and the independent replay records. The local Kitchen snapshot and the older study used different Git revisions with identical checked procedure and fixture hashes. The comparison checks those hashes. Re-extraction and offline scoring reproduced decisions.tsv, replay.tsv and matched.tsv byte for byte. Four negative tests rejected a deleted effect, a changed script readback, a missing observation and a changed procedure digest.

In matched.tsv, read-back means the observed bytes matched the reference script. Submitted means a POST changed the temporary record. Display-blocked means a display choice failed the reference check. A choice- prefix marks a classification outside the observer, including prose marked for review. A dash in the initial structured column means the row is outside the paired comparison.
