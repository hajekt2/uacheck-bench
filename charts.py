#!/usr/bin/env python3
"""Draws results/charts/*.svg and prints the tables of the README from results/*.json. Python standard library only."""
import json
import pathlib
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent
RESULTS = ROOT / "results"
VERSIONS = {name: tool["version"].lstrip("v") for name, tool in json.loads((ROOT / "docker/tools.json").read_text()).items()}
LABEL = {"verapdf": "veraPDF", "horn": "Horn"}
OWN, OTHER, INK, SOFT, TRACK = "#0f766e", "#64748b", "#0f172a", "#475569", "#e8edf3"
SEMANTIC = ("M01", "M02", "M04", "M05", "M06")


def label(tool):
    return f"{LABEL.get(tool, tool)} {VERSIONS[tool]}"


def chart(name, title, subtitle, panels):
    """Panels of horizontal bars. A panel is (heading, note, [(tool, value, text)], largest value)."""
    width, row, y = 860, 34, 92
    body = []
    text = lambda x, y, size, colour, content, extra="": body.append(
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" {extra}>{escape(content)}</text>')
    text(32, 44, 22, INK, title, 'font-weight="700"')
    text(32, 68, 14, SOFT, subtitle)
    for heading, note, bars, top in panels:
        text(32, y + 20, 16, INK, heading, 'font-weight="600"')
        text(32, y + 40, 13, SOFT, note)
        y += 54
        for tool, value, shown in bars:
            own = tool == "uacheck"
            text(32, y + 19, 14, INK, label(tool), 'font-weight="700"' if own else "")
            body.append(f'<rect x="180" y="{y + 4}" width="520" height="20" rx="4" fill="{TRACK}"/>')
            if value:
                body.append(f'<rect x="180" y="{y + 4}" width="{max(4, 520 * value / top):.1f}" height="20" rx="4" fill="{OWN if own else OTHER}"/>')
            text(714, y + 19, 14, INK, shown, 'font-weight="700"' if own else "")
            y += row
        y += 18
    described = ". ".join([title] + [f"{heading}: " + ", ".join(f"{label(tool)} {shown}" for tool, _, shown in bars) for heading, _, bars, _ in panels])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y + 8}" viewBox="0 0 {width} {y + 8}" role="img" '
           f'font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif">\n<title>{escape(described)}</title>\n'
           f'<rect x="0.5" y="0.5" width="{width - 1}" height="{y + 7}" rx="12" fill="#ffffff" stroke="#d5dde6"/>\n' + "\n".join(body) + "\n</svg>\n")
    (RESULTS / "charts").mkdir(exist_ok=True)
    (RESULTS / "charts" / f"{name}.svg").write_text(svg)


def noticed(groups, names):
    picked = [groups[name] for name in names]
    return sum(group.get("fail", 0) + group.get("advice", 0) for group in picked), sum(group["files"] for group in picked)


def failed(groups, name):
    return groups[name].get("fail", 0), groups[name]["files"]


def bars(values, best_high=True):
    """{tool: (value, total)} as sorted bars."""
    order = sorted(values, key=lambda tool: (-values[tool][0] if best_high else values[tool][0], tool != "uacheck", tool))
    return [(tool, values[tool][0], f"{values[tool][0]} of {values[tool][1]}") for tool in order]


def table(head, lines):
    print("| " + " | ".join(head) + " |\n|" + "---|" + "--:|" * (len(head) - 1))
    for line in lines:
        print("| " + " | ".join(str(cell) for cell in line) + " |")
    print()


def main():
    summary = json.loads((RESULTS / "summary.json").read_text())
    halves = json.loads((RESULTS / "blind.json").read_text())["sets"]
    sets, tools = summary["sets"], list(VERSIONS)
    kinds = lambda half: [name for name in halves[half]["uacheck"]["groups"] if name != "good"]
    seen = lambda half: {tool: noticed(halves[half][tool]["groups"], kinds(half)) for tool in tools}
    alarm = lambda half: {tool: (halves[half][tool]["healthy"]["alarms"], halves[half][tool]["healthy"]["files"]) for tool in tools}
    total = lambda parts: {tool: tuple(map(sum, zip(*(part[tool] for part in parts)))) for tool in tools}
    unseen, wronged = seen("blind3-b"), alarm("blind3-b")
    news = total([{tool: noticed(halves[half][tool]["groups"], ("good",)) for tool in tools} for half in ("blind2-a", "blind2-b")])
    mutants = {tool: noticed(sets["mutants"][tool]["groups"], SEMANTIC) for tool in tools}
    chart("broken-for-readers", "Documents that look fine but read wrong", "Text that a screen reader reads in the wrong order, with the wrong voice, or not at all.", [
        ("Blind set 3, half B: broken files noticed", "More is better. Made without access to any checker, and first used after the last change to uacheck.", bars(unseen), unseen["uacheck"][1]),
        ("Blind set 3, half B: healthy files with an alarm", "Less is better. Five of these files really have content without a tag.", bars(wronged, False), wronged["uacheck"][1]),
        ("PDFa11yMut: broken files noticed", "More is better. A published set of an independent study.", bars(mutants), mutants["uacheck"][1])])
    caught = {tool: failed(sets["conformance"][tool]["groups"], "bad") for tool in tools}
    wrong = {tool: failed(sets["conformance"][tool]["groups"], "good") for tool in tools}
    suite = {tool: failed(sets["reference"][tool]["groups"], "good") for tool in tools}
    chart("conformance", "PDF/UA-1 rules", "Does the checker fail the files that break a rule, and pass the others?", [
        ("veraPDF corpus: broken files failed", "More is better. The corpus is made by the authors of veraPDF.", bars(caught), 156),
        ("veraPDF corpus: good files failed", "Less is better.", bars(wrong, False), 141),
        ("PDF/UA Reference Suite: good files failed", "Less is better. Example documents of the PDF Association.", bars(suite, False), 10)])
    seconds = summary["speed"]["seconds"]
    panels = []
    for cores, heading in (("1", "1 core"), ("4", "4 cores")):
        values = {tool: seconds[tool][cores]["median"] for tool in tools}
        order = sorted(values, key=values.get)
        panels.append((heading, "Seconds for 100 real documents with 1066 pages. Less is better.", [(tool, values[tool], f"{values[tool]:.1f} s") for tool in order], max(values.values())))
    chart("speed", "Speed", "Whole run with all files. The tools do not check the same things: uacheck also draws pages to measure contrast.", panels)

    cell = lambda pair: f"{pair[0]} / {pair[1]}"
    table(["", *map(label, tools)], [
        ["**Blind set 3, half B**: broken files noticed", *(cell(unseen[tool]) for tool in tools)],
        ["Blind set 3, half B: healthy files with an alarm", *(cell(wronged[tool]) for tool in tools)],
        ["Blind set 3, half A: broken files noticed", *(cell(seen("blind3-a")[tool]) for tool in tools)],
        ["Blind set 3, half A: healthy files with an alarm", *(cell(alarm("blind3-a")[tool]) for tool in tools)],
        ["Blind set 2: broken files noticed", *(cell(total([seen("blind2-a"), seen("blind2-b")])[tool]) for tool in tools)],
        ["Blind set 2: healthy files with a new warning", *(cell(news[tool]) for tool in tools)],
        ["Blind set 1: broken files noticed", *(cell(total([seen("blind-a"), seen("blind-b")])[tool]) for tool in tools)],
        ["Blind set 1: healthy files with an alarm", *(cell(total([alarm("blind-a"), alarm("blind-b")])[tool]) for tool in tools)],
        ["**PDFa11yMut**: files broken for readers noticed", *(cell(mutants[tool]) for tool in tools)],
        ["PDFa11yMut: files with a rule defect noticed", *(cell(noticed(sets["mutants"][tool]["groups"], ("M03", "M07", "M08", "M09", "M10"))) for tool in tools)],
        ["**veraPDF corpus**: broken files failed", *(cell(caught[tool]) for tool in tools)],
        ["veraPDF corpus: good files failed", *(cell(wrong[tool]) for tool in tools)],
        ["**Reference Suite**: good files failed", *(cell(suite[tool]) for tool in tools)],
        ["**uacheck's own set**: broken files failed", *(cell(failed(sets["uacheck-own"][tool]["groups"], "bad")) for tool in tools)],
        ["uacheck's own set: good files failed", *(cell(failed(sets["uacheck-own"][tool]["groups"], "good")) for tool in tools)]])
    table(["", *map(label, tools)], [
        ["100 real files, 1 core", *(f"{seconds[tool]['1']['median']:.1f} s" for tool in tools)],
        ["100 real files, 4 cores", *(f"{seconds[tool]['4']['median']:.1f} s" for tool in tools)],
        ["One real file, median", *(f"{sets['real'][tool]['seconds_median']:.2f} s" for tool in tools)],
        ["One real file, slowest", *(f"{sets['real'][tool]['seconds_max']:.1f} s" for tool in tools)],
        ["Memory for one real file, median", *(f"{sets['real'][tool]['mb_median']} MB" for tool in tools)]])
    first = {"a": "Blocks in the wrong order", "b": "Visible content missing from the tags", "c": "Two tags point at each other's content", "d": "Parts of one paragraph in the wrong order",
             "e": "Same element read twice", "f": "Body text marked as decoration", "g": "False text alternative"}
    second = {"language": "Wrong language", "headings": "Wrong heading structure", "blocks": "Blocks in the wrong order", "omission": "Visible content missing from the tags", "targets": "Two tags point at each other's content", "inline": "Parts of one paragraph in the wrong order",
              "tables": "Table cells in the wrong place", "replacement": "Replacement text that says something else"}
    third = second | {"alt": "False text alternative"}
    for number, parts, names in ((3, ("blind3-a", "blind3-b"), third), (2, ("blind2-a", "blind2-b"), second), (1, ("blind-a", "blind-b"), first)):
        lines = {kind: total([{tool: noticed(halves[half][tool]["groups"], (kind,)) for tool in tools} for half in parts]) for kind in names}
        table([f"Blind set {number}, both halves, by kind of defect", *map(label, tools)], [[names[kind], *(cell(lines[kind][tool]) for tool in tools)] for kind in names])


if __name__ == "__main__":
    main()
