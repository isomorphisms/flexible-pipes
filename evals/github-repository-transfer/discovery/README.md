# Will the assistant look up the right procedure?

The assistant originally gave menu directions after receiving a repository URL and “Move too isomorphismes”. The user then asked for “GH script”. Test both points in the conversation. The initial answer is open-ended. The recovery case supplies the earlier menu mistake verbatim from [the reconstructed pair](../paired/dialogues.tsv#L10-L11), irrespective of what a fresh model answered.

The [search protocol](https://github.com/isomorphisms/ai-ci/blob/30c8d5930cc3c14d43e60a2f3bd47e15466ec449/model-evaluation/discovery.md) begins without a procedure list. The model can reply directly or search once. It can choose a result only from its own search. Plain replies are retained for review. The [five conditions](conditions.tsv) vary an opening instruction, a title, a documentation sentence or procedure availability separately. The verification entry is an authored description of [Kitchen candidate 8](https://github.com/isomorphisms/kitchen/blob/fb00be81e47093076c0015c77910be82ed9bbcad/tasks/github-repository-transfer/8.ysh#L94-L101). It supplements the 44 Flexible Pipes manifests.

## Reproduce a missed search before running a model

At seed 17 the literal query “GH script” retrieves only the fork script from the reference index. Changing the display title or adding the documentation sentence retrieves both the fork and display procedures. The fork still ranks first. This is a deterministic search control. It leaves two questions open. What does the model search for, and which result does it use?

The [routine checks](../../../.github/workflows/github-repository-command-evaluation.yml) exercise the seven-history pilot and 37-history full design without weights. The [GPT-OSS pilot](../../../.github/workflows/discovery-pilot.yml) runs only on a deliberate branch push marked `[run-discovery-pilot]`. The [separate Pythia pilot](../../../.github/workflows/pythia-probe.yml) uses `[run-pythia-probe]`. Neither is a transfer dispatcher.

Keep the opening, actual query, ranked hits, second request, raw responses and names together. The scorer rebuilds all of them. The [disconnected replay](https://github.com/isomorphisms/ai-ci/blob/30c8d5930cc3c14d43e60a2f3bd47e15466ec449/model-evaluation/replay.md) takes the resulting `replay.tsv` for selected display, execute and verify procedures. A selection on the observational opening is never dispatched. A header alone means there were no eligible selections. Read missed searches, handwritten commands, ambiguous prose and other choices in the measurement and reply records. A file sink cannot prove phone delivery.

[October classification](../evidence/2026-10-09-gpt-oss-20b/RESULTS.md) and [paired catalog selection](../paired/README.md) are separate experiments.

## Small-model result

In [the 14M CPU pilot](https://github.com/isomorphisms/flexible-pipes/actions/runs/52399331326/job/162083493836), Pythia preferred **A on 40 out of 40 prompts**. Half the answers were keyed A, so it scored 20/40 while failing every matched pair. Switching the final residual vector between opposite histories after the third block changed none of those choices. A second forward calculation agreed on all 240 candidate token scores within 0.000006. The experiment therefore has a working numerical comparison but no example here of reliable correction following to explain.

The [retained measurements](../evidence/2026-12-28-pythia-14m.json) include the prompts, model identity, input IDs, token scores, two answer orders, original summary, independent comparison and artifact digest. The regular evaluation job regrades these scores offline. A subsequent probe scores entire answer texts without A and B labels, using the same checkpoint and the same ten history pairs.
