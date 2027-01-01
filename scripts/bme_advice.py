"""Reconstruct Gym's manual BME experiment or prepare new Codex requests.

Offline commands make no model calls. A host can supply a callable to conduct().
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import tomllib

CATALOG = Path(__file__).resolve().parents[1] / "models" / "catalog.toml"
TRIAL_SHA256 = "3a11579c7d4a1952e88951fa83b1402a108b14c6a0b69dabf1a6cde5b5dd562f"


def read_trial(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != TRIAL_SHA256:
        raise ValueError("unexpected Gym transcript digest")
    cases = {}
    rows = csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t",
                          quoting=csv.QUOTE_NONE)
    for row in rows:
        prompt = row["instruction"]
        if row["student"]:
            prompt += "\n\nStudent: " + row["student"]
        if row["records"]:
            prompt += "\n\nRecords: " + row["records"]
        cases.setdefault(row["case_id"], []).append(
            (prompt, row["reply"].replace(r"\n", "\n")))
    return cases


def hosted_pin(catalog=CATALOG):
    """Keep the runtime selector distinct from a resolved weights revision."""
    with catalog.open("rb") as stream:
        pin = tomllib.load(stream)["hosted"]["bme-codex"]
    if (pin["provider"] != "OpenAI" or pin["interface"] != "codex"
            or pin["fallback"] is not False or pin["immutable_revision"] != "UNKNOWN"
            or pin["model"] != "gpt-6.3-astra" or pin["reasoning_effort"] != "medium"):
        raise ValueError("invalid hosted BME pin")
    return pin


def conduct(turns, model_call):
    """Run ONE fresh case. The caller supplies the host transport.

    A first reply is ordinary text, even when it asks for records. Only the
    recorded experiment design decides whether to send a second prompt.
    The transport sees no archived answers, later prompts or other cases.
    """
    pin = hosted_pin()
    history = []
    for prompt, _archived_reply in turns:
        history.append(("user", prompt))
        request = dict(model=pin["model"], reasoning_effort=pin["reasoning_effort"],
                       fallback=False, messages=tuple(history))
        result = model_call(**request)
        if (result.get("model") != pin["model"]
                or result.get("fallback") is not False
                or result.get("reasoning_effort") != pin["reasoning_effort"]
                or result.get("stop") != "end_turn"
                or not isinstance(result.get("text"), str)
                or not result["text"].strip()):
            raise ValueError("unexpected model, effort or incomplete response")
        history.append(("assistant", result["text"]))
    return history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["replay", "prepare"])
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--case")
    args = parser.parse_args()
    cases = read_trial(args.transcript)
    if args.case is not None:
        if args.case not in cases:
            parser.error("unknown case")
        cases = {args.case: cases[args.case]}

    print(f"transcript_sha256={TRIAL_SHA256}")
    if args.mode == "replay":
        print("ARCHIVE   original_model=UNKNOWN   new_inference=NO")
        for case, turns in cases.items():
            for number, (prompt, answer) in enumerate(turns, 1):
                print(f"\n## {case}.{number}\n\n{prompt}\n\nReply\n\n{answer}")
    else:
        pin = hosted_pin()
        print("FIRST REQUESTS   new_inference=NO")
        for key, value in sorted(pin.items()):
            print(f"{key}={value}")
        for case, turns in cases.items():
            print(f"\n## {case}.1\n\n{turns[0][0]}")


if __name__ == "__main__":
    main()
