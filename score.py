#!/usr/bin/env python3
"""Counts the results of a run and writes results/summary.json and results/<set>.csv.

    python3 score.py [--out OUT] [--results RESULTS]

A defect counts as caught when the checker says something about the broken file that it does
not say about the healthy original: a rule that did not fail before, or that fails more often.
Files of the conformance set have no original. There, any failure counts.
"""
import argparse
import csv
import json
import pathlib
import statistics
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent


def grew(after, before):
    """The rules with more findings than before."""
    return sorted(rule for rule, count in after.items() if count > before.get(rule, 0))


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def judge(spec, answers):
    """Yields one row for each labelled file: what the tool said about it, compared with the original if there is one."""
    for entry in spec["files"]:
        if entry.get("expect") not in ("bad", "good"):
            continue
        answer = answers[entry["file"]]
        base = answers[entry["base"]] if "base" in entry else {"failed": {}, "advice": {}}
        row = {"file": entry["file"], "expect": entry["expect"], "type": entry.get("type", "")}
        if "none" in answer or "none" in base:
            yield row | {"result": "none", "rules": answer.get("none") or base.get("none")}
            continue
        # A healthy file must not fail at all, unless the original fails for the same reason.
        failed, advice = grew(answer["failed"], base["failed"]), grew(answer["advice"], base["advice"])
        yield row | {"result": "fail" if failed else "advice" if advice else "silent", "rules": " ".join(failed or advice)}


def count(judged):
    total = defaultdict(Counter)
    for row in judged:
        group = total[row["type"] or row["expect"]] if row["expect"] == "bad" else total["good"]
        group[row["result"]] += 1
        group["files"] += 1
    return {name: dict(group) for name, group in sorted(total.items())}


def reading_alarms(spec, answers):
    """Healthy files on which a rule speaks that also reacted to a defect of this set."""
    rules = set()
    for entry in spec["files"]:
        if entry.get("expect") == "bad":
            for part in ("failed", "advice"):
                rules.update(grew(answers[entry["file"]].get(part, {}), answers[entry["base"]].get(part, {})))
    healthy = [entry["file"] for entry in spec["files"] if entry.get("expect") == "good"]
    said = lambda answer: set(answer.get("failed", {})) | set(answer.get("advice", {}))
    return {"files": len(healthy), "alarms": sum(bool(said(answers[file]) & rules) for file in healthy)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, default=ROOT / "out")
    parser.add_argument("--sets", type=pathlib.Path, default=ROOT / "sets")
    parser.add_argument("--results", type=pathlib.Path, default=ROOT / "results")
    args = parser.parse_args()
    args.results.mkdir(exist_ok=True)
    summary = {"sets": {}}
    for path in sorted((args.out / "answers").glob("*.jsonl")):
        name, spec = path.stem, json.loads((args.sets / f"{path.stem}.json").read_text())
        by_tool = defaultdict(dict)
        for row in rows(path):
            by_tool[row["tool"]][row["file"]] = row
        summary["sets"][name], lines = {}, []
        for tool, answers in by_tool.items():
            judged = list(judge(spec, answers))
            lines += [{"tool": tool} | row for row in judged]
            summary["sets"][name][tool] = {
                "groups": count(judged),
                "no_result": sum("none" in row for row in answers.values()),
                "seconds_median": round(statistics.median(row["seconds"] for row in answers.values()), 3),
                "seconds_max": round(max(row["seconds"] for row in answers.values()), 2),
                "mb_median": round(statistics.median(row["mb"] for row in answers.values())),
                "mb_max": round(max(row["mb"] for row in answers.values())),
            }
            if name.startswith("blind"):
                summary["sets"][name][tool]["healthy"] = reading_alarms(spec, answers)
        if lines and not name.startswith("blind"):
            with open(args.results / f"{name}.csv", "w", newline="") as out:
                writer = csv.DictWriter(out, lines[0].keys(), lineterminator="\n")
                writer.writeheader()
                writer.writerows(sorted(lines, key=lambda row: (row["file"], row["tool"])))
    speed = args.out / "speed.jsonl"
    if speed.exists():
        times = defaultdict(list)
        for row in rows(speed):
            times[row["tool"], str(row["cores"])].append(row["seconds"])
            summary["speed"] = summary.get("speed") or {"set": row["set"], "files": row["files"], "seconds": defaultdict(dict)}
        for (tool, cores), seconds in times.items():
            summary["speed"]["seconds"][tool][cores] = {"median": round(statistics.median(seconds), 2), "min": min(seconds), "max": max(seconds)}
    (args.results / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
