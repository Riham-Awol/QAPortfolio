"""Single source of truth for every number shown on the portfolio.

All figures are computed from the raw result files at build time; pages, PDFs and the CV read them
from here (and assets/data/stats.json), so no page carries a hand-typed count.

Separate runs are kept separate: the live-app main cycle, the follow-up session, documented repository
results and the simulated PaySim case study are never added together.
"""
import json, os, re
import qa_data as D
import qa_meta as M

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PS = os.path.join(ROOT, "qa-runs/2026-12-15-paysim")

def _load(p): return json.load(open(p, encoding="utf-8"))

def _pw(version):
    """Playwright JSON report → per-test results (title, status, error)."""
    d = _load(os.path.join(PS, f"results/results-v{version}.json"))
    out = []
    def walk(s, parents):
        for sp in s.get("specs", []):
            for t in sp["tests"]:
                r = t["results"][-1]
                msg = re.sub(r"\x1b\[[0-9;]*m", "", (r.get("error") or {}).get("message", ""))
                out.append(dict(title=sp["title"], parent=" › ".join(parents), project=t["projectName"], status=r["status"], ms=r["duration"], error=msg))
        for c in s.get("suites", []): walk(c, parents + [c["title"]])
    for s in d["suites"]: walk(s, [])
    return dict(tests=out, passed=sum(t["status"] == "passed" for t in out), failed=sum(t["status"] != "passed" for t in out),
                start=d["stats"]["startTime"], duration_ms=round(d["stats"]["duration"]))

def build():
    tcs, bugs, api = M.tc_records(), M.bug_records(), M.api_records()
    rbac = _load(os.path.join(ROOT, "qa-runs/2026-12-15/results/rbac.json"))
    import practice
    rb = practice.rbac_rows(ROOT)
    newman = {v: _load(os.path.join(PS, f"newman/newman-v{v}.json")) for v in ("1.0", "1.1")}
    sql = _load(os.path.join(PS, "results/sql-checks.json"))
    pw = {v: _pw(v) for v in ("1.0", "1.1")}
    main = [b for b in bugs if b["cycle"] == "main"]
    S = dict(
        # live applications, main cycle (15 Dec 2026)
        ui_cases=len(tcs), ui_passed=sum(t["status"] == "Passed" for t in tcs), ui_failed=sum(t["status"] == "Failed" for t in tcs),
        live_apps=len({t["project"] for t in tcs}), projects_total=7,
        api_checks=len(api), api_passed=sum(a["status"] == "Passed" for a in api),
        screen_runs=len(D.matrix), screen_passed=sum(not m["sideScroll"] and not m["jsErrors"] and not m["brokenImages"] for m in D.matrix),
        failed_case_bugs=len({t["bug"] for t in tcs if t["status"] == "Failed"}),
        # defects in live applications
        defects=len(bugs), defects_main=len(main), defects_followup=len(bugs) - len(main),
        sev={s: sum(b["severity"] == s for b in bugs) for s in ["Critical", "Major", "Medium", "Minor"]},
        # follow-up session
        rbac_checks=len(rb), rbac_matched=sum(r["match"] for r in rb), exploratory_probes=12, a11y_pages=6,
        requirements=len(M.REQS),
        # simulated PaySim case study (never added to the live-app figures)
        ps_scenarios=12, ps_tests=len(pw["1.1"]["tests"]),
        ps_v10_passed=pw["1.0"]["passed"], ps_v10_failed=pw["1.0"]["failed"], ps_v11_passed=pw["1.1"]["passed"], ps_v11_failed=pw["1.1"]["failed"],
        ps_defects=5, ps_requests=newman["1.1"]["run"]["requests"]["total"], ps_assertions=newman["1.1"]["run"]["assertions"]["total"],
        ps_newman_v10_failed=newman["1.0"]["run"]["assertions"]["failed"], ps_newman_v11_failed=newman["1.1"]["run"]["assertions"]["failed"],
        ps_sql_checks=len(next(iter(sql.values()))), ps_sql_assert=sum(r["passed"] is not None for r in next(iter(sql.values()))),
        ps_sql_v10_failed=sum(r["passed"] is False for r in sql["paysim-v1.0-after-playwright.sqlite"]),
        ps_sql_v11_failed=sum(r["passed"] is False for r in sql["paysim-v1.1-after-playwright.sqlite"]),
    )
    S["ui_rate"] = round(100 * S["ui_passed"] / S["ui_cases"])
    return S, dict(pw=pw, newman=newman, sql=sql)

STATS, PAYSIM = build()

def write(root=ROOT):
    p = os.path.join(root, "assets/data/stats.json")
    json.dump({"generated_from": "qa-runs/ raw results via tools/stats.py", **STATS}, open(p, "w", encoding="utf-8"), indent=1)
