#!/usr/bin/env python3
"""Rewrites the status block in README.md and README.ru.md from GitHub issues and the upstream comparison."""
import csv
import datetime
import json
import os
import re
import sys
import urllib.request

REPO = os.environ.get("STATUS_REPO", "tribune-project/tribune-port")
PORT_REPO = "tribune-project/Dictator"
PORT_BRANCH = "tribune"
UPSTREAM = "TelegramMessenger:main"
WORK_PACKAGES = ["WP0", "WP1", "WP2", "WP3", "WP4", "WP5", "WP6", "WP7", "WP8", "WP9", "WP11", "WP12", "WP13",
                 "WP7b", "WP10", "WP14", "WP15", "W1", "W2", "W3", "W4", "W5", "W6"]
MVP = set(WORK_PACKAGES[:13])
PACKAGE_FIELD = re.compile(r"###\s*Work package[^\n]*\n+\s*(W[P]?[0-9]+b?)\b", re.IGNORECASE)
ESTIMATE = re.compile(r"###\s*Estimate[^\n]*\n+\s*([0-9]+(?:[.,][0-9]+)?)", re.IGNORECASE)
XY_THEME = ('%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {'
            '"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", '
            '"xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", '
            '"xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BURNDOWN = os.path.join(ROOT, "data", "burndown.csv")
TEXT = {
    "en": {
        "progress": "Linux MVP by work package, % of estimated person-days done",
        "later": "After the MVP: {post:.0f}% done · Windows: {win:.0f}% done",
        "burndown": "Linux MVP burndown, person-days left",
        "lag": "Port branch is **{n}** upstream commits behind",
        "updated": "Updated automatically on {date}",
        "summary": "Linux MVP: **{done:.0f} of {total:.0f}** person-days done ({pct:.0f}%) · {open} open tasks",
        "empty": "No tasks on the board yet.",
    },
    "ru": {
        "progress": "Linux MVP по пакетам работ, % выполненных человеко-дней",
        "later": "После MVP: выполнено {post:.0f}% · Windows: выполнено {win:.0f}%",
        "burndown": "Burndown Linux MVP, осталось человеко-дней",
        "lag": "Ветка порта отстаёт от апстрима на **{n}** коммитов",
        "updated": "Обновлено автоматически {date}",
        "summary": "Linux MVP: выполнено **{done:.0f} из {total:.0f}** человеко-дней ({pct:.0f}%) · открытых задач: {open}",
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
        if name.startswith("wp:") and name[3:] in WORK_PACKAGES:
            return name[3:]
    match = PACKAGE_FIELD.search(issue.get("body") or "")
    return match.group(1) if match and match.group(1) in WORK_PACKAGES else None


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


def render(lang, totals, burndown, lag, today):
    text = TEXT[lang]
    lines = []
    mvp_total = sum(v["total"] for k, v in totals.items() if k in MVP)
    mvp_done = sum(v["done"] for k, v in totals.items() if k in MVP)
    open_tasks = sum(v["open"] for v in totals.values())
    if totals:
        pct = 100 * mvp_done / mvp_total if mvp_total else 0
        lines.append(text["summary"].format(done=mvp_done, total=mvp_total, pct=pct, open=open_tasks))
        packages = [p for p in WORK_PACKAGES if p in totals and p in MVP]
        values = [round(100 * totals[p]["done"] / totals[p]["total"]) if totals[p]["total"] else 0 for p in packages]
        lines += ["", "```mermaid", XY_THEME, "xychart-beta", f'  title "{text["progress"]}"',
                  f"  x-axis [{', '.join(chr(34) + p + chr(34) for p in packages)}]", '  y-axis "%" 0 --> 100',
                  f"  bar [{', '.join(str(v) for v in values)}]", "```"]
        share = lambda keys: 100 * sum(totals[k]["done"] for k in keys) / (sum(totals[k]["total"] for k in keys) or 1)
        later = [k for k in totals if k not in MVP]
        lines += ["", text["later"].format(post=share([k for k in later if k.startswith("WP")]), win=share([k for k in later if not k.startswith("WP")]))]
    else:
        lines.append(text["empty"])
    if len(burndown) > 1:
        top = max(float(row[1]) for row in burndown) or 1
        lines += ["", "```mermaid", XY_THEME, "xychart-beta", f'  title "{text["burndown"]}"',
                  f"  x-axis [{', '.join(chr(34) + row[0][5:] + chr(34) for row in burndown)}]", f'  y-axis "pd" 0 --> {top:g}',
                  f"  line [{', '.join(row[1] for row in burndown)}]", "```"]
    if lag is not None:
        lines += ["", text["lag"].format(n=lag)]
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


def upstream_lag():
    try:
        return api(f"repos/{PORT_REPO}/compare/{PORT_BRANCH}...{UPSTREAM}")["ahead_by"]
    except Exception as error:
        print(f"upstream comparison failed: {error}", file=sys.stderr)
        return None


def main():
    today = datetime.date.today().isoformat()
    totals = tally(fetch_issues())
    remaining = sum(v["total"] - v["done"] for k, v in totals.items() if k in MVP)
    burndown = record_burndown(today, remaining) if totals else []
    lag = upstream_lag()
    replace_block(os.path.join(ROOT, "README.md"), render("en", totals, burndown, lag, today))
    replace_block(os.path.join(ROOT, "README.ru.md"), render("ru", totals, burndown, lag, today))


if __name__ == "__main__":
    main()
