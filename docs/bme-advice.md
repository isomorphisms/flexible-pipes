# What did the adviser ask for before recommending a degree?

[Read the case](https://github.com/fuego-ironworks/gym/blob/7007aaec57999890149ebd894cdacf8edfc158cd/cases/bme-advice/README.md) · [19 turns](https://github.com/fuego-ironworks/gym/blob/7007aaec57999890149ebd894cdacf8edfc158cd/cases/bme-advice/turns.tsv) · [Python code](../scripts/bme_advice.py) · [Pipeline](../pipelines/bme-advice.json) · [Model catalog](../models/catalog.toml)

The student wants to design the motors and gears of prosthetic hands. Given a choice of two biomedical engineering programs, an adviser asked for course records. Adding a question about who else must act led it to ask about actual hiring and design assignments. Applying that question indiscriminately also made it assume a visitor touring a lab wanted a job.

## What ran

The original trial used manually staged prompts. The adviser wrote its lookup request in prose. An operator supplied fictional evidence in c, e and f, even when it differed from what the adviser requested. All other cases ended after one reply. No search, automatic verification or special stopping rule ran.

In the loop in §3.1 of Gappy's *The Little Book of Agent Engineering*, a normal text reply without calls ends the loop. The extra turn here came from outside that loop. In the [reconstruction](../scripts/bme_advice.py), `read_trial` builds the prompts and `conduct` iterates over the turns in one case. The turn count comes from the archive. The proposed experiment in which a verifier can reject premature recommendations remains untested.

## Replay offline

Use Python 3.11 or newer. Supply the absolute path of Gym's [turns.tsv](https://github.com/fuego-ironworks/gym/blob/7007aaec57999890149ebd894cdacf8edfc158cd/cases/bme-advice/turns.tsv) from commit `7007aaec57999890149ebd894cdacf8edfc158cd`. The reader checks the file digest before emitting any prompt. Use the following commands from the Flexible Pipes checkout, replacing the absolute example path with the file's actual location.

| Purpose | Invocation |
| --- | --- |
| Read both turns of e | `python3 scripts/bme_advice.py replay /absolute/path/to/turns.tsv --case e` |
| Inspect the future first prompt without the observed answer | `python3 scripts/bme_advice.py prepare /absolute/path/to/turns.tsv --case e` |
| Capture both offline stages for all cases | `python3 scripts/run-pipeline-legacy.py bme-advice --param transcript=/absolute/path/to/turns.tsv` |
| Test with a stand-in | `python3 tests/test_bme_advice.py` |

The [exploratory runner](invocation.md) captures each command's stdout, stderr and exit status. The first stage reconstructs 19 turns and labels the original model unknown. The second includes the catalog settings and 16 first prompts. Neither stage calls a provider.

## Future model requests

The original sessions inherited their model. Their exact selector and revision were never recorded. The [hosted.bme-codex](../models/catalog.toml) entry selects `gpt-6.3-astra` with medium reasoning for a new run and disallows fallback. It is a Codex selector. It has no downloadable weights or provider revision here. The existing Hugging Face fetcher continues to read only the `models` table.

For a fresh trial a host supplies a callable to `conduct(read_trial(path)["e"], model_call)`. The callable receives `model`, `reasoning_effort`, `fallback` and the complete ordered `messages` tuple of role and text pairs. Use a fresh session per case. The callable must return observed `model`, `reasoning_effort`, `fallback`, `stop` and `text`. It must not fill missing observations from the request. A mismatched model, changed effort, fallback, cutoff or empty reply stops the case. The second request uses the fresh first answer. Archived answers never enter the request.

The host transport is outside this offline reproduction. Preserve inputs, returned bytes, settings, runtime identity and failures separately for each new trial. Until an immutable revision is known, any such run remains a hosted observation under the [pipeline contract](pipeline-contract.md). It cannot establish that the original weights were used.
