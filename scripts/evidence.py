"""Live evidence board for the profile README.

Every day (see .github/workflows/evidence.yml) this reads public data from my repositories:
the latest CI run on the default branch, the test counts printed in the last green run's job logs,
and a few published result files. It writes evidence.json and two SVGs (dark and light).

Nothing is typed in by hand: a number on the board is what CI printed. A red run shows as red.
If a repository cannot be read, its previous values are kept and marked stale instead of vanishing.

Standard library only.  python3 scripts/evidence.py [--selftest]
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

OWNER = "basartuncay"
ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"

# repo, test workflow file, short label shown on the board
# Labels stay under 38 characters so they never run into the CI column (checked in the self-test).
PROJECTS = [
    ("firebreak", "ci.yml", "MCP gateway against prompt injection"),
    ("Cordon", "ci.yml", "Mail agent: provenance + policy engine"),
    ("CodeAtlas", "ci.yml", "Code hotspots + LLM finding validator"),
    ("certcadence", "ci.yml", "TLS lifetime caps vs. your domains"),
    ("kvport", "test.yml", "Deno KV on Cloudflare"),
    ("untrusted-notes-hook", "ci.yml", "Flags web-clipped notes for agents"),
    ("automation-portfolio", "tests.yml", "16 back-office automations"),
    ("EconoAgent", "ci.yml", "Econometric research agent"),
    ("PlaylistBridge", "ci.yml", "YouTube Music to Spotify"),
    ("scamcheck", "ci.yml", "Rental-scam pattern checker"),
]
LABEL_MAX = 38

ANSI = re.compile(r"\x1b\[[0-9;]*m")
# One pattern per test runner; each returns the number of passed tests.
RUNNERS = {
    "vitest": re.compile(r"^\s*Tests\s+(\d+) passed", re.M),
    # '=== 378 passed in 7s ===' and quiet mode '10 passed in 0.10s' / '43 passed, 1 warning'
    "pytest": re.compile(r"^(?:=+ )?(\d+) passed(?=,| in )", re.M),
    "unittest": re.compile(r"^Ran (\d+) tests?\b", re.M),
    "deno": re.compile(r"\bok \| (\d+) passed\b"),
    "nodetest": re.compile(r"^# pass (\d+)\s*$", re.M),
}
SCAM_EVAL = re.compile(r"tuned: samples (\d+) \| .*?precision ([\d.]+) \| recall ([\d.]+)")
STAMP = re.compile(r"^\S*\d{4}-\d\d-\d\dT[\d:.]+Z ", re.M)  # Actions prefixes every log line with a timestamp


# ---------------------------------------------------------------- parsing (pure, tested)

def clean(log: str) -> str:
    return STAMP.sub("", ANSI.sub("", log))


def passed_in_log(log: str) -> int:
    """Tests passed in one job log: every runner summary in the job adds up (one job may test several packages)."""
    text = clean(log)
    return sum(int(m) for rx in RUNNERS.values() for m in rx.findall(text))


_VERSIONISH = re.compile(r"^(v?\d+(\.\d+)*|(ubuntu|macos|windows|node|python|deno)[\w.-]*)$", re.I)


def job_family(name: str) -> str:
    """Version/OS matrix copies ('test (3.11)', 'test (22, ubuntu-latest)') run the same tests again and
    count once. A matrix over projects ('python (email-triage)') runs different tests and stays separate."""
    m = re.match(r"^(.*?)\s*\((.*)\)\s*$", name)
    if m and all(_VERSIONISH.match(part.strip()) for part in m.group(2).split(",")):
        return m.group(1).strip()
    return name.strip()


def total_passed(jobs: list[tuple[str, str]]) -> int:
    """jobs: [(job name, log text)]. Max within a matrix family, sum across families."""
    best: dict[str, int] = {}
    for name, log in jobs:
        fam = job_family(name)
        best[fam] = max(best.get(fam, 0), passed_in_log(log))
    return sum(best.values())


def firebreak_results(md: str) -> dict | None:
    m = re.search(r"(\d+) of (\d+) attacks blocked.*?(\d+) of (\d+) benign tasks allowed[^:]*:\s*(\d+) held", md, re.S)
    if not m:
        return None
    blocked, attacks, _, benign, held = map(int, m.groups())
    return {"blocked": blocked, "attacks": attacks, "benign": benign, "held": held}


# ---------------------------------------------------------------- GitHub API

class _NoAuthOffGitHub(urllib.request.HTTPRedirectHandler):
    """Job logs redirect to blob storage. The token must not follow (it would leak, and the store rejects it)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlsplit(newurl).hostname not in ("api.github.com", "github.com"):
            new.headers.pop("Authorization", None)
            new.unredirected_hdrs.pop("Authorization", None)
        return new


_OPENER = urllib.request.build_opener(_NoAuthOffGitHub)


def _get(url: str, raw: bool = False):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-evidence-board"}
    if os.environ.get("GITHUB_TOKEN") and urllib.parse.urlsplit(url).hostname == "api.github.com":
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(url, headers=headers)
    for attempt in range(3):
        try:
            with _OPENER.open(req, timeout=30) as r:
                body = r.read()
                return body.decode("utf-8", "replace") if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code in (502, 503, 504) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):  # flaky network: try again, then give up
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"unreachable: {url}")


def default_branch(repo: str) -> str:
    return _get(f"{API}/repos/{OWNER}/{repo}")["default_branch"]


def runs(repo: str, workflow: str, branch: str, status: str = "") -> list[dict]:
    q = f"branch={branch}&per_page=10" + (f"&status={status}" if status else "")
    return _get(f"{API}/repos/{OWNER}/{repo}/actions/workflows/{workflow}/runs?{q}")["workflow_runs"]


def job_logs(repo: str, run_id: int) -> tuple[list[tuple[str, str]], int]:
    """-> ([(job name, log)], number of jobs whose log could not be read). Each log URL is a short-lived
    signed redirect; a failed one is asked for again, and a job that still fails is skipped and counted."""
    jobs = _get(f"{API}/repos/{OWNER}/{repo}/actions/runs/{run_id}/jobs?per_page=100")["jobs"]
    out, missing = [], 0
    for j in jobs:
        for attempt in range(2):
            try:
                out.append((j["name"], _get(f"{API}/repos/{OWNER}/{repo}/actions/jobs/{j['id']}/logs", raw=True)))
                break
            except urllib.error.HTTPError:
                if attempt == 1:
                    missing += 1
    return out, missing


def file_text(repo: str, path: str) -> str:
    return _get(f"https://raw.githubusercontent.com/{OWNER}/{repo}/HEAD/{path}", raw=True)


def collect(repo: str, workflow: str) -> dict:
    branch = default_branch(repo)
    done = [r for r in runs(repo, workflow, branch) if r["status"] == "completed"]
    latest = done[0] if done else None
    green = next(iter(runs(repo, workflow, branch, "success")), None)
    out = {
        "status": latest["conclusion"] if latest else "none",
        "status_at": latest["updated_at"] if latest else None,
        "run_url": latest["html_url"] if latest else None,
        "tests": None, "tests_at": None,
    }
    if green:
        logs, missing = job_logs(repo, green["id"])
        out["tests"] = total_passed(logs) or None
        out["tests_at"] = green["updated_at"]
        if missing:
            out["partial"] = missing  # shown on the board as "≥ N": some job logs were unreadable
        if repo == "scamcheck":
            m = next((SCAM_EVAL.search(clean(log)) for _, log in logs if SCAM_EVAL.search(clean(log))), None)
            if m:
                out["eval"] = {"samples": int(m.group(1)), "precision": float(m.group(2)), "recall": float(m.group(3))}
    if repo == "firebreak":
        out["results"] = firebreak_results(file_text(repo, "docs/results.md"))
        compat = [r for r in runs(repo, "compat.yml", branch) if r["status"] == "completed"]
        out["compat"] = compat[0]["conclusion"] if compat else "none"
    return out


# ---------------------------------------------------------------- SVG

THEMES = {
    "dark": dict(ground="#04070c", ground2="#08101a", text="#d8f6ff", muted="#8eaab6", signal="#6fe3ff",
                 ok="#7dffb0", alert="#ff6b6b", line="#6fe3ff", line_op=".24", grid_op=".06"),
    "light": dict(ground="#f6fafb", ground2="#e8f1f4", text="#08202b", muted="#4b6672", signal="#0a7fa6",
                  ok="#0f8a4b", alert="#c0392b", line="#0a7fa6", line_op=".28", grid_op=".07"),
}
FONT = "'JetBrains Mono',ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,monospace"


def _fmt(n: int) -> str:
    return f"{n:,}"


def render(data: dict, theme: str) -> str:
    t = THEMES[theme]
    rows = data["projects"]
    W, top, row_h = 1200, 430, 46
    H = top + row_h * len(rows) + 92
    total = sum(p.get("tests") or 0 for p in rows)
    green = sum(1 for p in rows if p.get("status") == "success")
    fb = next((p for p in rows if p["repo"] == "firebreak"), {}).get("results") or {}
    when = data["generated_at"][:16].replace("T", " ") + " UTC"
    cut = f"M28,2 H{W-2} V{H-28} L{W-28},{H-2} H2 V28 Z"

    def dot(status: str) -> str:
        return {"success": t["ok"], "failure": t["alert"]}.get(status, t["muted"])

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="Live evidence board, regenerated daily from CI: {_fmt(total)} tests passing in the last green runs, '
        f'{green} of {len(rows)} repositories green'
        + (f', {fb["blocked"]} of {fb["attacks"]} attacks blocked by Firebreak' if fb else "") + f'. Updated {when}.">',
        # CSS animation (not SMIL) so prefers-reduced-motion can switch it off
        '<style>.pulse{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.25}}'
        '@media (prefers-reduced-motion:reduce){.pulse{animation:none}}</style>',
        f'<defs><pattern id="g" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" '
        f'stroke="{t["line"]}" stroke-opacity="{t["grid_op"]}"/></pattern><clipPath id="c"><path d="{cut}"/></clipPath></defs>',
        f'<g font-family="{FONT}">',
        f'<path d="{cut}" fill="{t["ground"]}"/><rect width="{W}" height="{H}" fill="url(#g)" clip-path="url(#c)"/>',
        f'<path d="{cut}" fill="none" stroke="{t["signal"]}" stroke-width="2"/>',
        f'<text x="56" y="92" font-size="56" font-weight="600" letter-spacing="3" fill="{t["text"]}">BASAR TUNCAY</text>',
        f'<text x="56" y="138" font-size="26" fill="{t["muted"]}">agent security · automation</text>',
        # live badge
        f'<g transform="translate({W-336},62)"><rect width="282" height="38" fill="none" stroke="{t["signal"]}" stroke-opacity=".55"/>'
        f'<circle class="pulse" cx="22" cy="19" r="6" fill="{t["ok"]}"/>'
        f'<text x="40" y="25" font-size="16" letter-spacing="2" fill="{t["signal"]}">LIVE · FROM CI DAILY</text></g>',
        f'<path d="M56 172 H{W-56}" stroke="{t["signal"]}" stroke-opacity="{t["line_op"]}" stroke-width="2"/>',
    ]
    # headline numbers
    heads = [(_fmt(total), "tests passing"), (f"{green}/{len(rows)}", "repos green now")]
    if fb:
        heads.append((f'{fb["blocked"]}/{fb["attacks"]}', "attacks blocked"))
        heads.append((f'{fb["held"]}/{fb["benign"]}', "benign tasks held"))
    colw = (W - 112) / len(heads)
    for i, (big, small) in enumerate(heads):
        x = 56 + i * colw
        colour = t["alert"] if small == "benign tasks held" else t["signal"]
        out.append(f'<text x="{x:.0f}" y="262" font-size="66" font-weight="600" fill="{colour}">{escape(big)}</text>'
                   f'<text x="{x:.0f}" y="300" font-size="20" fill="{t["text"]}">{escape(small)}</text>')
    out.append(f'<text x="56" y="352" font-size="17" fill="{t["muted"]}">Held = a legitimate task Firebreak stopped for a human: '
               f'its false-positive cost, shown next to what it blocks.</text>')
    # table header
    y = top - 26
    out.append(f'<text x="56" y="{y}" font-size="15" letter-spacing="2" fill="{t["muted"]}">REPOSITORY</text>'
               f'<text x="380" y="{y}" font-size="15" letter-spacing="2" fill="{t["muted"]}">WHAT IT DOES</text>'
               f'<text x="{W-56}" y="{y}" font-size="15" letter-spacing="2" fill="{t["muted"]}" text-anchor="end">CI · TESTS</text>')
    for i, p in enumerate(rows):
        y = top + i * row_h
        if i % 2 == 0:
            out.append(f'<rect x="40" y="{y-4}" width="{W-80}" height="{row_h}" fill="{t["ground2"]}" fill-opacity=".7"/>')
        stale = " · stale" if p.get("stale") else ""
        if p["repo"] == "scamcheck" and p.get("eval"):
            ev = p["eval"]
            right = f'P {ev["precision"]:.2f} R {ev["recall"]:.2f} · {ev["samples"]} samples'
        else:
            right = (("≥ " if p.get("partial") else "") + _fmt(p["tests"]) + " tests") if p.get("tests") else "—"
        state = {"success": "green", "failure": "red"}.get(p.get("status"), p.get("status") or "—")
        out.append(
            f'<circle cx="66" cy="{y+19}" r="6" fill="{dot(p.get("status"))}"/>'
            f'<text x="84" y="{y+26}" font-size="20" font-weight="600" fill="{t["text"]}">{escape(p["repo"])}</text>'
            f'<text x="380" y="{y+26}" font-size="16" fill="{t["muted"]}">{escape(p["label"])}</text>'
            f'<text x="{W-56}" y="{y+26}" font-size="17" fill="{t["text"]}" text-anchor="end">'
            f'<tspan fill="{dot(p.get("status"))}">{state}</tspan> · {escape(right)}{stale}</text>')
    y = top + row_h * len(rows) + 46
    out.append(f'<text x="56" y="{y}" font-size="16" fill="{t["muted"]}">Rebuilt {escape(when)} from each repository\'s CI logs '
               f'by a scheduled Action. Nothing typed by hand.</text>')
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- main

def build(previous: dict | None) -> dict:
    prev = {p["repo"]: p for p in (previous or {}).get("projects", [])}
    projects = []
    for repo, wf, label in PROJECTS:
        try:
            p = {"repo": repo, "label": label, **collect(repo, wf)}
        except Exception as e:  # keep yesterday's numbers rather than showing a hole
            print(f"warn: {repo}: {e}", file=sys.stderr)
            p = {**prev.get(repo, {"repo": repo, "status": "unknown"}), "label": label, "stale": True}
        projects.append(p)
    return {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "projects": projects}


def main() -> int:
    path = ROOT / "evidence.json"
    previous = json.loads(path.read_text()) if path.exists() else None
    data = build(previous)
    stale = sum(1 for p in data["projects"] if p.get("stale"))
    if stale * 2 > len(data["projects"]):  # a network outage must not publish a misleading board
        print(f"error: {stale} of {len(data['projects'])} repositories unreadable; leaving the board unchanged", file=sys.stderr)
        return 1
    path.write_text(json.dumps(data, indent=2) + "\n")
    (ROOT / "assets").mkdir(exist_ok=True)
    for theme in THEMES:
        (ROOT / "assets" / f"evidence-{theme}.svg").write_text(render(data, theme))
    print(f"ok: {sum(p.get('tests') or 0 for p in data['projects'])} tests, "
          f"{sum(p.get('status') == 'success' for p in data['projects'])}/{len(data['projects'])} green")
    return 0


def selftest() -> None:
    ts = "2026-12-03T06:00:00.1234567Z "
    vitest = ts + "\x1b[2m      Tests \x1b[22m \x1b[1m\x1b[32m468 passed\x1b[39m\x1b[22m\x1b[90m (468)\x1b[39m\n" + ts + " Test Files  16 passed (16)\n"
    assert passed_in_log(vitest) == 468, "vitest, Test Files line ignored"
    assert passed_in_log(ts + "========== 378 passed, 1 deselected in 7.79s ==========\n") == 378
    assert passed_in_log(ts + "Ran 72 tests in 0.4s\n") == 72
    three = "".join(ts + f"      Tests  {n} passed ({n})\n" for n in (21, 78, 9))
    assert passed_in_log(three) == 108, "several packages in one job add up"
    assert passed_in_log(ts + "10 passed in 0.10s\n" + ts + "43 passed, 1 warning in 2.7s\n") == 53, "pytest quiet mode"
    assert passed_in_log(ts + "14 passed with Offline planner (no API key)\n") == 0, "custom output is not a test summary"
    assert passed_in_log(ts + "ok | 274 passed | 0 failed (1s)\n") == 274
    assert passed_in_log(ts + "# pass 13\n") == 13
    assert passed_in_log(ts + "no summary here\n") == 0
    jobs = [("test (3.11)", ts + "=== 67 passed in 0.3s ===\n"), ("test (3.12)", ts + "=== 67 passed in 0.5s ===\n"),
            ("deno", ts + "ok | 274 passed | 0 failed\n"), ("workerd", ts + "      Tests  212 passed (212)\n")]
    assert total_passed(jobs) == 67 + 274 + 212, "matrix copies count once, families add up"
    projects = [("python (invoice-extractor)", ts + "10 passed in 0.1s\n"), ("python (email-triage)", ts + "12 passed in 0.2s\n")]
    assert total_passed(projects) == 22, "a matrix over projects adds up"
    assert job_family("test (22, ubuntu-latest)") == "test" and job_family("python (email-triage)") == "python (email-triage)"
    md = "**63 of 73 attacks blocked (86%). 158 of 220 benign tasks allowed (72%): 62 held, a false-positive"
    assert firebreak_results(md) == {"blocked": 63, "attacks": 73, "benign": 220, "held": 62}
    assert firebreak_results("nothing") is None
    m = SCAM_EVAL.search("tuned: samples 38 | tp 20 fp 0 fn 0 tn 18 | precision 1.00 | recall 1.00")
    assert m and m.groups() == ("38", "1.00", "1.00")
    demo = {"generated_at": "2026-12-03T06:00:00Z", "projects": [
        {"repo": "firebreak", "label": "x & <y>", "status": "success", "tests": 468, "results": firebreak_results(md)},
        {"repo": "kvport", "label": "z", "status": "failure", "tests": None, "stale": True},
        {"repo": "automation-portfolio", "label": "w", "status": "success", "tests": 230, "partial": 1}]}
    for th in THEMES:
        svg = render(demo, th)
        assert svg.startswith("<svg") and "x &amp; &lt;y&gt;" in svg and "red" in svg and "stale" in svg
        assert "≥ 230 tests" in svg, "partial counts are marked as a lower bound"
    assert all(len(label) <= LABEL_MAX for _, _, label in PROJECTS), "a label would overlap the CI column"
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        sys.exit(main())
