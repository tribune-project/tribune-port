#!/usr/bin/env python3
"""Rewrites the status block in README.md and README.ru.md from the GitHub issues of each epic."""
import csv
import datetime
import json
import os
import re
import sys
import urllib.request

REPO = os.environ.get("STATUS_REPO", "tribune-project/tribune-port")
# Epics from docs/en/plan.md, section 5; tasks carry the label "epic:E<n>"
EPICS = ["E0", "E1", "E2", "E3", "E4", "E10", "E5", "E6", "E7", "E8", "E9", "E11"]
# The epics of release v0.1, the native client demo
MVP = {"E0", "E1", "E2", "E3", "E4", "E10"}
AGENT = {"E5", "E6", "E7", "E8"}
PACKAGE_FIELD = re.compile(r"###\s*Epic[^\n]*\n+\s*(E[0-9]+)\b", re.IGNORECASE)
ESTIMATE = re.compile(r"###\s*Estimate[^\n]*\n+\s*([0-9]+(?:[.,][0-9]+)?)", re.IGNORECASE)
XY_THEME = ('%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {'
            '"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", '
            '"xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", '
            '"xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BURNDOWN = os.path.join(ROOT, "data", "burndown.csv")
TEXT = {
    "en": {
        "progress": "v0.1 native client demo by epic, % of estimated person-days done",
        "later": "v0.2 agent: {post:.0f}% done · v0.3 and Windows: {win:.0f}% done",
        "burndown": "v0.1 burndown, person-days left",
        "updated": "Updated automatically on {date}",
        "summary": "v0.1: **{done:.0f} of {total:.0f}** person-days done ({pct:.0f}%) · {open} open tasks",
        "empty": "No tasks on the board yet.",
    },
    "ru": {
        "progress": "v0.1, демо нативного клиента, по эпикам: % выполненных человеко-дней",
        "later": "v0.2, агент: выполнено {post:.0f}% · v0.3 и Windows: выполнено {win:.0f}%",
        "burndown": "Burndown v0.1, осталось человеко-дней",
        "updated": "Обновлено автоматически {date}",
        "summary": "v0.1: выполнено **{done:.0f} из {total:.0f}** человеко-дней ({pct:.0f}%) · открытых задач: {open}",
        "empty": "Задач на доске пока нет.",
    },
}


def api(path):
    request = urllib.request.Request("https://api.github.com/" + path)
    request.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_issues():
    issues, page = [], 1
    while True:
        batch = api(f"repos/{REPO}/issues?state=all&per_page=100&page={page}")
        issues += [issue for issue in batch if "pull_request" not in issue]
        if len(batch) < 100:
            return issues
        page += 1


def work_package(issue):
    for label in issue["labels"]:
        name = label["name"]
        if name.startswith("epic:") and name[5:] in EPICS:
            return name[5:]
    match = PACKAGE_FIELD.search(issue.get("body") or "")
    return match.group(1) if match and match.group(1) in EPICS else None


def estimate(issue):
    match = ESTIMATE.search(issue.get("body") or "")
    return float(match.group(1).replace(",", ".")) if match else 1.0


def tally(issues):
    totals = {}
    for issue in issues:
        package = work_package(issue)
        if package is None or issue.get("state_reason") == "not_planned":
            continue
        entry = totals.setdefault(package, {"total": 0.0, "done": 0.0, "open": 0})
        days = estimate(issue)
        entry["total"] += days
        if issue["state"] == "closed":
            entry["done"] += days
        else:
            entry["open"] += 1
    return totals


def record_burndown(today, remaining):
    rows = []
    if os.path.exists(BURNDOWN):
        with open(BURNDOWN, newline="") as source:
            rows = [row for row in csv.reader(source) if row and row[0] != "date"]
    rows = [row for row in rows if row[0] != today] + [[today, f"{remaining:g}"]]
    os.makedirs(os.path.dirname(BURNDOWN), exist_ok=True)
    with open(BURNDOWN, "w", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["date", "remaining"])
        writer.writerows(rows)
    return rows[-60:]


def render(lang, totals, burndown, today):
    text = TEXT[lang]
    lines = []
    mvp_total = sum(v["total"] for k, v in totals.items() if k in MVP)
    mvp_done = sum(v["done"] for k, v in totals.items() if k in MVP)
    open_tasks = sum(v["open"] for v in totals.values())
    if totals:
        pct = 100 * mvp_done / mvp_total if mvp_total else 0
        lines.append(text["summary"].format(done=mvp_done, total=mvp_total, pct=pct, open=open_tasks))
        packages = [p for p in EPICS if p in totals and p in MVP]
        values = [round(100 * totals[p]["done"] / totals[p]["total"]) if totals[p]["total"] else 0 for p in packages]
        lines += ["", "```mermaid", XY_THEME, "xychart-beta", f'  title "{text["progress"]}"',
                  f"  x-axis [{', '.join(chr(34) + p + chr(34) for p in packages)}]", '  y-axis "%" 0 --> 100',
                  f"  bar [{', '.join(str(v) for v in values)}]", "```"]
        share = lambda keys: 100 * sum(totals[k]["done"] for k in keys) / (sum(totals[k]["total"] for k in keys) or 1)
        later = [k for k in totals if k not in MVP]
        lines += ["", text["later"].format(post=share([k for k in later if k in AGENT]), win=share([k for k in later if k not in AGENT]))]
    else:
        lines.append(text["empty"])
    if len(burndown) > 1:
        top = max(float(row[1]) for row in burndown) or 1
        lines += ["", "```mermaid", XY_THEME, "xychart-beta", f'  title "{text["burndown"]}"',
                  f"  x-axis [{', '.join(chr(34) + row[0][5:] + chr(34) for row in burndown)}]", f'  y-axis "pd" 0 --> {top:g}',
                  f"  line [{', '.join(row[1] for row in burndown)}]", "```"]
    lines += ["", f"<sub>{text['updated'].format(date=today)}</sub>"]
    return "\n".join(lines)


def replace_block(path, body):
    with open(path) as source:
        content = source.read()
    updated = re.sub(r"(<!-- status:start -->\n).*?(\n<!-- status:end -->)",
                     lambda m: m.group(1) + body + m.group(2), content, flags=re.DOTALL)
    if updated == content and "<!-- status:start -->" not in content:
        sys.exit(f"{path} has no status block")
    with open(path, "w") as target:
        target.write(updated)


def main():
    today = datetime.date.today().isoformat()
    totals = tally(fetch_issues())
    remaining = sum(v["total"] - v["done"] for k, v in totals.items() if k in MVP)
    burndown = record_burndown(today, remaining) if totals else []
    replace_block(os.path.join(ROOT, "README.md"), render("en", totals, burndown, today))
    replace_block(os.path.join(ROOT, "README.ru.md"), render("ru", totals, burndown, today))


if __name__ == "__main__":
    main()
