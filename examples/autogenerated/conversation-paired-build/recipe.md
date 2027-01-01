# Paired conversation runtime

Use checked Ithon at the revision in `SOURCE.tsv`. Run `test_build.pi`
first. It exercises two synthetic inspection records, eight wrong-output
cases and a changed compiler frontend. These tests never issue a build receipt.

Run `build.pi` on a Linux x86-64 build host. Supply these absolute paths
without spaces or make metacharacters.

| Arguments | Inputs |
| --- | --- |
| `--source` | Pinned infer.c beside the exact runtime Makefile |
| `--targets` | Cat Food conversation-targets.tsv |
| `--ndk` | Android NDK r29 (29.0.14206865) |
| `--ick-a1`, `--ick-c67` | Qualified installed ICK drivers for the two targets |
| `--qualification-a1`, `--qualification-c67` | Respective independent ai-ci ick-android qualification directories from this host and NDK |
| `--output` | Unused private output directory |

Supply the actual qualification files (receipt.tsv, compiler.sha256 and
ndk.sha256) at the original tool paths. Their provenance must be checked
by the host. The producer checks internal consistency and actual bytes.
The qualifier's API 26 probe covers the compiler. The runtime's Makefile
separately builds each API 21 executable from a snapshot of the same source.
Both use ICK for C and the NDK for assembly and linking. An error stops the
pair without a completion marker. Retain the exact failing log. No attempt
is classified by guessing the reason from a nonzero status.

Inspect both resulting ELF identities, interpreters, PIE flags and
relocations. The A1 must be 32-bit ARM and the C67 64-bit AArch64.
The producer checks each stripped executable again under the other target
label. Both exchanges must fail at the ELF byte identity check before the
producer records `exchanged_abi_labels`. The source pin covers the topic
plane reader and alternating queries in the same executable.
The final receipt describes a cross-build only. October hashes are retained
in the historical job file. The [paired build](https://github.com/fuego-ironworks/takeout-svm/actions/runs/53093801022)
used producer `bf58a82e026c11fbfbd074479b9eace96adec040` and the unchanged
runtime bytes from `1877ed400e09b907d50321bb79940d8136cfe5d7`. Both exchanged
labels were refused. The two hashes in `physical-jobs.tsv` identify the
stripped executables extracted from that run. Physical execution remains
pending. For each phone record executable, model and index digests, a cold launch and the
1,000-response alternating-query run with its text, vector, winner, memory
and timing evidence. Timing the score loop alone cannot qualify the runtime.
