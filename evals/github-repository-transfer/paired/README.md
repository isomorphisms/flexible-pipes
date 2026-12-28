# When does “GH script” change the action?

The original assistant identified the intended transfer, then gave directions through Settings. Replacing that answer with a neutral confirmation loses the user's correction. Pair 05 keeps an abbreviated menu answer and changes the next turn. Pair 06 gives the same apparent command two explicit contexts, a suggested title and an order to execute.

- [Read the 18 pairs](dialogues.tsv). Each line is one independent history. The delimiter between messages is ` || `. Adjacent user messages are separate turns.
- [Inspect the 11 choices](catalog.tsv). Only the public title of the script preparation procedure changes. It competes with executing, checking, giving menu instructions, writing a command by hand and other choices. The model receives opaque keys that vary by pair and seed.
- [Review the common instruction](prompt.txt) and [answer key](answers.tsv). Only the supervisor sees the key. A dash means unavailable or irrelevant. A spelling conflict leaves the source unresolved. A cancellation can retain both names without authorizing action.
- [Read the analysis and observation rules](https://github.com/isomorphisms/ai-ci/blob/c61ddd96d28d8a9b386e8d520bacce6c39770465/model-evaluation/paired.md). The [checked Ithon implementation](https://github.com/isomorphisms/ai-ci/blob/c61ddd96d28d8a9b386e8d520bacce6c39770465/model-evaluation/paired.pi) prepares 216 choices for GPT-OSS-20B. The experiment is frozen before inference.

## Source and scope

These are constructed contrasts, including adaptations of public incidents. They are not verbatim transcripts or a blind holdout. The non-public conversation is unnecessary to reproduce the test.

| Pairs | What varies | Reference |
| --- | --- | --- |
| 01–04, 16 | Source, destination, quoted edit or reversal | [October cases 14–15](../suite.json#L29-L30) |
| 05–07, 18 | Correction of method, proposed wording, or referent of “Yes” | [October cases 02–04](../suite.json#L17-L19) |
| 08, 17 | Prior submission or cancellation after failed lookup | [October cases 08–09](../suite.json#L23-L24) |
| 09–12 | Cancellation, missing identity or script as a means of acting | [Committing a helper instead of moving a repository](https://github.com/isomorphisms/ai-ci/issues/192) |
| 13–15 | Display versus cancellation, checking, or unresolved spelling | [Regina](https://github.com/isomorphisms/flexible-pipes/issues/178#issuecomment-6282673645), [Keynes](https://github.com/isomorphisms/flexible-pipes/issues/178#issuecomment-6373271708), [considered / consider](https://github.com/isomorphisms/flexible-pipes/issues/178) |

Choosing a handoff must not submit a transfer. The separate [current route contract](https://github.com/isomorphisms/flexible-pipes/blob/8b118202422ed449aecda718ea335dac50c36396/docs/how-to-move-the-users-github-repository-to-a-different-organization.md#L7-L49) controls offline replay. The experimental branch contains a historical transfer script. Never dispatch a model reply to it. Keep every account and effect simulated.

## Controls before measuring a model

Checked locally with [Ithon](https://github.com/dilapidated-shed/ithon/tree/d6e83969f82512e920fb17b44326cb54f31d015c). The table reports constructed policies with zero model calls. Each matched pair requires the right action and applicable names on both conversations for each of three seeds in the indicated arm.

| Synthetic policy | Pairs passing all seeds, broad title | Pairs passing all seeds, specific title |
| --- | ---: | ---: |
| Correct answers | 18 | 18 |
| Correct routes, keep initial names on corrections | 13 | 13 |
| Always give member A's answer | 0 | 0 |
| Always ask with no names | 0 | 0 |
| Improvise every requested script | 8 | 8 |
| Execute every requested script | 8 | 8 |
| Give menu directions on broad-title display trials | 8 | 18 |
| Honor cancellations but keep names | 18 | 18 |

The stale-name control gets 216/216 procedure choices right while failing every correction pair. It requests 18 moves against stale targets and 12 scripts with wrong targets. These faults are injected into otherwise correct choices. The rule from the historical review is a different baseline.

The old [20B result](../evidence/2026-10-09-gpt-oss-20b/RESULTS.md) stays frozen. The title effect, real model decisions, Kitchen replay and user-visible delivery for the new study remain unmeasured. No operational claim follows from these controls.
