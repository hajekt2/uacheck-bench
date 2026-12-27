"""How to run each checker, and how to read its report.

A reader returns a Report: how many times each rule failed, and how many times each rule
gave advice (a warning that does not decide the result). What counts as a failure is the
tool's own decision:

  uacheck   conformance rules with failed items; its quality rules are advice
  verapdf   failed rules; it gives no advice
  page      failures; it gives no advice
  horn      results with the status Fail; severity error is a failure, the others are advice
  pdfa11y   checks with the state FAIL; WARN is advice
  outloud   findings with the severity error; warning is advice
"""
import json
import pathlib
from collections import Counter
from dataclasses import dataclass, field

ROOT = "/opt/tools"
SETUP = pathlib.Path(__file__).resolve().parent.parent / "docker/tools.json"
BIN = {name: f"{ROOT}/{name}/{tool.get('bin', f'bin/{name}')}" for name, tool in json.loads(SETUP.read_text()).items()}


@dataclass
class Report:
    failed: Counter = field(default_factory=Counter)
    advice: Counter = field(default_factory=Counter)


class NoResult(Exception):
    """The checker gave no result for the file."""


def _json(raw: bytes) -> dict:
    """The first JSON object. Some tools print messages before it, one prints one object per line."""
    text = raw.decode("utf-8", "replace")
    start = text.find("{")
    if start < 0:
        raise NoResult("no JSON")
    try:
        return json.JSONDecoder().raw_decode(text[start:])[0]
    except json.JSONDecodeError as error:
        raise NoResult(str(error)) from None


def read_uacheck(raw):
    data, report = _json(raw), Report()
    if data["verdict"] == "error":
        raise NoResult("verdict error")
    for rule in data["rules"]:
        name, counts = rule["rule_id"], rule.get("counts", {})
        # Guidance is there for every rule with a finding.
        quality = data["guidance"].get(name, {}).get("category") == "quality"
        if counts.get("failed"):
            (report.advice if quality else report.failed)[name] += counts["failed"]
        if counts.get("warned"):
            report.advice[name] += counts["warned"]
    return report


def read_verapdf(raw):
    job, report = _json(raw)["report"]["jobs"][0], Report()
    if not job.get("validationResult"):
        raise NoResult("no validation result")
    for rule in job["validationResult"][0]["details"]["ruleSummaries"]:
        if rule["ruleStatus"] == "FAILED":
            report.failed[f"{rule['clause']}-{rule['testNumber']}"] += rule["failedChecks"]
    return report


def read_page(raw):
    report = Report()
    for failure in _json(raw)["failures"]:
        report.failed[failure["rule_id"]] += max(1, len(failure["locations"]))
    return report


def read_horn(raw):
    report = Report()
    for result in _json(raw)["files"][0]["results"]:
        if result["outcome"]["status"] == "Fail":
            (report.failed if result["severity"] == "error" else report.advice)[result["rule_id"]] += 1
    return report


def read_pdfa11y(raw):
    report = Report()
    for check in _json(raw)["results"]:
        target = {"FAIL": report.failed, "WARN": report.advice}.get(check["state"])
        if target is not None:
            target[check["id"]] += max(1, len(check["findings"]))
    return report


def read_outloud(raw):
    result, report = _json(raw)["results"][0], Report()
    if result.get("error") or result["verdict"] == "unreadable":
        raise NoResult(str(result.get("error")))
    for finding in result["findings"]:
        target = {"error": report.failed, "warning": report.advice}.get(finding["severity"])
        if target is not None:
            target[finding["rule"]] += finding.get("count") or 1
    return report


@dataclass
class Tool:
    command: list      # The file or the files follow.
    read: callable
    batch: str         # How it takes many files: "files", "directory" or "one".
    batch_args: callable = lambda cores: []


TOOLS = {
    "uacheck": Tool(
        [BIN["uacheck"], "check", "-format", "json", "-rules", "-limit", "0"],
        read_uacheck, "directory", lambda cores: ["-format", "jsonl", "-jobs", str(cores)]),
    "verapdf": Tool(
        [BIN["verapdf"], "--flavour", "ua1", "--format", "json"], read_verapdf, "files"),
    "page": Tool(
        [BIN["page"], "--profile", "ua1", "--format", "json"], read_page, "one"),
    "horn": Tool([BIN["horn"], "validate", "--format", "json"], read_horn, "files"),
    "pdfa11y": Tool(
        [BIN["pdfa11y"], "--spec", "pdfua1", "--format", "jsonl"], read_pdfa11y, "files"),
    "outloud": Tool([BIN["outloud"], "--json", "-", "-q"], read_outloud, "files"),
}
