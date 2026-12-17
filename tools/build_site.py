"""Builds the whole static site from the real run records.

    python3 tools/build_site.py      # pages + data + CSV/XLSX/Postman + document HTML
    node tools/make_pdfs.js          # document HTML -> PDF (needs Playwright)

Sources of truth: qa-runs/2026-12-15/results/*.json (via qa_data.py) and qa_meta.py.
"""
import csv, html, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import qa_data as D
import qa_meta as M
import content as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GH = "https://github.com/Riham-Awol/QAPortfolio"
RUNS = GH + "/tree/main/qa-runs/2026-12-15"
CV = "assets/docs/Riham-Awol-QA-CV.pdf"
E = "assets/evidence/"

TCS = M.tc_records(); BUGS = M.bug_records(); API = M.api_records()
N = len(TCS); P = sum(t["status"] == "Passed" for t in TCS); F = sum(t["status"] == "Failed" for t in TCS)
API_P = sum(a["status"] == "Passed" for a in API)
APPS = D.APPS

def esc(s): return html.escape(str(s), quote=True)
def num(n): return ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"][n] if n <= 10 else str(n)
def dims(path):
    w, h = Image.open(os.path.join(ROOT, path)).size
    return f' width="{w}" height="{h}"'
def tile(path, cap, short=None, pre=""):
    c = f'<span class="cap">{esc(short)}</span>' if short else ""
    return f'<button class="tile" data-full="{pre}{E}{path}" data-caption="{esc(cap)}"><img src="{pre}{E}{path}"{dims(E + path)} alt="{esc(cap)}" loading="lazy">{c}</button>'
def label(status):
    cls = {"Passed": "pass", "Failed": "fail", "PASS": "pass", "FAIL": "fail"}.get(status, "block")
    icon = {"pass": "✓ ", "fail": "✕ "}.get(cls, "")
    return f"<span class='label {cls}'>{icon}{esc(status)}</span>"
SEV_CLS = {"Critical": "fail", "Major": "fail", "Medium": "block", "Minor": "muted-l"}
def sev(s): return f"<span class='label {SEV_CLS[s]}'>{s}</span>"
def ext(url, text): return f'<a href="{url}" target="_blank" rel="noopener">{text} ↗</a>'
def write(rel, text):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)

# ======================================================================== layout
NAV = [("index.html", "Home"), ("projects.html", "Projects"), ("work.html", "Testing work"), ("qa-practice.html", "QA in practice"), ("test-cases.html", "Test cases"),
       ("defects.html", "Bug reports"), ("skills.html", "Skills"), ("docs.html", "QA docs"), ("services.html", "Services"), ("contact.html", "Contact")]
# grouped under the "QA work" drop-down in the header (links unchanged)
NAV_QA = ["work.html", "qa-practice.html", "test-cases.html", "defects.html"]
SITE = "https://riham-awol.github.io/QAPortfolio/"
TITLE = "Junior QA Engineer | Manual Testing | SaaS Testing | API Testing | Exploratory Testing"
from urllib.parse import quote as _q
HIRE_SUBJECT = "Freelance QA Testing Project Inquiry"
HIRE_BODY = """Hello Riham,

I am interested in discussing a QA testing project with you.

Application:
Testing requirements:
Expected deadline:
Available test environment:

Please let me know your availability and next steps.

Thank you."""
MAILTO = "mailto:" + C.EMAIL + "?subject=" + _q(HIRE_SUBJECT) + "&body=" + _q(HIRE_BODY)
GMAIL = "https://mail.google.com/mail/?view=cm&fs=1&to=" + _q(C.EMAIL) + "&su=" + _q(HIRE_SUBJECT) + "&body=" + _q(HIRE_BODY)
AVAIL = ["Based in Ethiopia (UTC+3)", "Available for international remote work", "Open to one-time QA testing projects", "Available for short-term freelance contracts",
         "Open to ongoing freelance QA assignments", "Manual website and SaaS testing", "API, exploratory, responsive and regression testing projects"]
TIMELINE_NOTE = "Project timelines depend on the application's size, the testing scope, access to test environments and accounts, and the testing requirements. I confirm a timeline after reviewing the scope."
SAMPLE_BUG = "assets/docs/sample-bug-report.pdf"
STATEMENT = ("My portfolio demonstrates practical QA experience through independently developed and tested web applications, alongside my professional experience. "
             "I am available for international freelance QA assignments, including one-time testing projects and short-term contracts.")
INDEPENDENT = "Independently developed and tested project: I built this application myself and tested it to demonstrate my QA skills. It is not client work."
# project covers (desktop) and phone screenshots for the home showcase
COVER = {"TaskFlow": "live/taskflow-desktop-1366-768.jpg", "BevSupply": "live/bevsupply-desktop-1366-768.jpg", "BrandAI": "live/brandai-desktop.jpg",
         "CineVault": "live/cinevault-desktop.jpg", "Her Solution": "live/hersolution-desktop.jpg", "PaySure": "paysure/paysure-dashboard-desktop.jpg", "Yora Beauty": "live/yora-desktop.png"}
PHONE = [("BrandAI", "live/brandai-mobile.jpg"), ("TaskFlow", "live/taskflow-pixel-7-emulated.jpg"), ("CineVault", "live/cinevault-mobile.jpg"),
         ("Her Solution", "live/hersolution-mobile-unlocked.jpg"), ("BevSupply", "live/bevsupply-pixel-7-emulated.jpg"), ("PaySure", "paysure/paysure-mobile-dashboard.jpg"), ("Yora Beauty", "live/yora-mobile.png")]
import stats as ST
S = ST.STATS
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Space+Mono:wght@400;700&family=Mrs+Saint+Delafield&display=swap" rel="stylesheet">')

def asset_version():
    import hashlib
    h = hashlib.sha1()
    for f in ["assets/css/style.css", "assets/js/main.js", "assets/js/app.js", "assets/js/contact.js", "assets/data/qa-data.js"]:
        p = os.path.join(ROOT, f)
        if os.path.exists(p): h.update(open(p, "rb").read())
    return h.hexdigest()[:8]

def page(rel, title, desc, body, current, scripts=("main.js",), data=False):
    V = asset_version()
    pre = "../" * rel.count("/")
    if current not in [h for h, _ in NAV]: current = "work.html"
    link = lambda h, t: f'<li><a href="{pre}{h}"{" aria-current=page class=active" if h == current else ""}>{t}</a></li>'
    nav = ""
    for h, t in NAV:
        if h in NAV_QA[1:]:
            continue
        if h == NAV_QA[0]:
            act = " active" if current in NAV_QA else ""
            nav += (f'<li class="nav-drop"><button type="button" class="nav-drop-btn{act}" aria-expanded="false" aria-controls="nav-qa">QA work <span aria-hidden="true">▾</span></button>'
                    f'<ul class="nav-sub" id="nav-qa">{"".join(link(x, y) for x, y in NAV if x in NAV_QA)}</ul></li>')
        else:
            nav += link(h, t)
    url = SITE + ("" if rel == "index.html" else rel)
    og = (f'<link rel="canonical" href="{url}">\n<meta property="og:type" content="{"profile" if rel == "index.html" else "website"}">\n<meta property="og:site_name" content="Riham Awol · Junior QA Engineer">'
          f'\n<meta property="og:title" content="{esc(title)}">\n<meta property="og:description" content="{esc(desc)}">\n<meta property="og:url" content="{url}">'
          f'\n<meta property="og:image" content="{SITE}assets/img/og-image.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
          f'\n<meta property="og:image:alt" content="Riham Awol, Junior QA Engineer: manual, SaaS, API and exploratory testing">'
          f'\n<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{esc(title)}">\n<meta name="twitter:description" content="{esc(desc)}">\n<meta name="twitter:image" content="{SITE}assets/img/og-image.png">')
    if rel == "index.html":
        og += '\n<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "Person", "name": "Riham Awol", "jobTitle": "Junior QA Engineer", "url": SITE,
              "image": SITE + "assets/img/riham.jpg", "sameAs": [C.GITHUB, C.LINKEDIN], "alumniOf": "HiLCoE School of Computer Science & Technology",
              "knowsAbout": ["Manual testing", "API testing", "Playwright", "Postman", "SQL", "Regression testing"], "address": {"@type": "PostalAddress", "addressCountry": "ET"}}) + '</script>'

    js = (f'<script src="{pre}assets/data/qa-data.js?v={V}"></script>' if data else "") + "".join(f'<script src="{pre}assets/js/{s}?v={V}"></script>' for s in scripts)
    write(rel, f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{'<meta name="robots" content="noindex">' if rel == "message-sent.html" else ""}
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{FONTS}
<link rel="icon" href="{pre}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{pre}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{pre}assets/img/apple-touch-icon.png">
<meta name="theme-color" content="#232f4b">
{og}
<link rel="stylesheet" href="{pre}assets/css/style.css?v={V}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
  <a class="logo" href="{pre}index.html"><img class="logo-mark" src="{pre}assets/img/favicon-192.png" alt="" width="28" height="28">Riham <span>· QA</span></a>
  <button class="nav-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav class="nav" id="nav" aria-label="Main"><ul>{nav}<li class="nav-cv"><a href="{pre}{CV}" download>CV ↓</a></li><li class="nav-hire"><a href="{pre}contact.html#hire">Hire me</a></li></ul></nav>
</div></header>
<main id="main">
{body.replace("{PRE}", pre)}
</main>
{footer(pre)}
<div class="lightbox" id="lightbox" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Enlarged screenshot">
  <button class="close">Close ✕</button><figure><img alt=""><figcaption></figcaption></figure></div>
<div class="tip" id="tip" role="status" aria-live="polite" hidden></div>
{js}
</body>
</html>
""")

def head(eyebrow, h2, lead="", id_=None):
    return f'<div class="section-head"><p class="eyebrow">{eyebrow}</p><h2>{h2}</h2>{f"<p class=lead>{lead}</p>" if lead else ""}</div>'
def page_head(eyebrow, h1, lead, extra=""):
    return f'<section class="page-head"><div class="wrap"><p class="eyebrow">{eyebrow}</p><h1 class="ph">{h1}</h1><p class="lead">{lead}</p>{extra}</div></section>'

# ======================================================================== shared data
def project_meta():
    out = []
    for p in C.PROJECTS:
        tcs = [t for t in TCS if t["project"] == p["name"]]
        out.append(dict(name=p["name"], slug=p["slug"], kind=p["kind"], live=p["live"], repo=p["repo"],
                        executed=len(tcs), passed=sum(t["status"] == "Passed" for t in tcs),
                        failed=sum(t["status"] == "Failed" for t in tcs),
                        bugs=[b["id"] for b in BUGS if b["project"] == p["name"]],
                        reqs=[r[0] for r in M.REQS if r[1] == p["name"]],
                        reqs_covered=[r[0] for r in M.REQS if r[1] == p["name"] and (r[4] or r[5])],
                        evidence=[t["evidence"] for t in tcs if t["evidence"]][:6]))
    return out
PM = project_meta()
import practice
RBAC = practice.rbac_rows(ROOT)
RB_OK = sum(r["match"] for r in RBAC)
MAIN_BUGS = [b for b in BUGS if b["cycle"] == "main"]; FU_BUGS = [b for b in BUGS if b["cycle"] != "main"]
V_ = '<span class="label pass">Verified</span>'
FIX_ = '<span class="label block">Corrected</span>'
LAB_ = '<span class="label block">Labelled</span>'
AUDIT = [
 (f"{N} UI cases: {P} passed, {F} failed", "Home, dashboard, test cases, reports", "results.json, results-other-apps.json", V_),
 (f"{len(API)} API checks: {API_P} passed", "Home, automation, API report", "api.json", V_),
 (f"{len(D.matrix)} screen-size runs", "Automation, project reports", "matrix.json; kept apart from the UI cases", V_),
 (f"{len(BUGS)} defects", "Home, defects, dashboard", f"Bug list: {len(MAIN_BUGS)} from the main cycle + {len(FU_BUGS)} from the follow-up session", FIX_ + " Was 7; the 2 new defects are shown separately"),
 (f"{F} failed cases vs {len({t['bug'] for t in TCS if t['status'] == 'Failed'})} defects", "Dashboard", "Failed-case mapping above", FIX_ + " Failed cases are no longer read as defect counts"),
 (f"{RB_OK}/{len(RBAC)} role checks", "Home, QA in practice", "rbac.json; a separate session, not added to the UI cases", V_),
 ("12 exploratory probes", "QA in practice", "exploratory-taskflow.json; session notes, not test cases", V_),
 (f"{len(M.REQS)} requirements", "Home, RTM", "Derived from each app's UI and README", LAB_ + " Not a formal specification"),
 ("PaySure 145/145 integration, 24/24 receipts E2E", "PaySure report, dashboard", "Repository phase reports, 2 Dec 2026", LAB_ + " Documented, not re-run by me; earlier snapshots (64, 108) never added"),
 ("Activity chart totals (435 PaySure, 555 CI)", "Dashboard (removed)", "Added several phases and runs together", FIX_ + " Removed: replaced by the timeline"),
 ("BrandAI E2E", "Automation, BUG-06", "CI log shows 47 passed but no total", FIX_ + " No “all tests pass” claim; total shown as unknown"),
 ("Yora Beauty 61 tests", "Automation, Yora report", "Spec files in the project", LAB_ + " Written, not executed: no pass rate"),
 ("Accessibility results", "QA in practice", "accessibility.json (axe-core + keyboard script)", LAB_ + " Not a WCAG audit; no compliance claim"),
]
# Separate runs are listed one by one and never added together (phase snapshots of one suite would double-count).
TIMELINE = [
 dict(date="2026-12-02", what="PaySure Phase 5 report (repository)", result="Integration 145/145 · receipts E2E 24/24", by="Documented in the repository, earlier phases listed separately"),
 dict(date="2026-12-14", what="BrandAI CI run 49236481626", result="Unit 193/193 · integration 150/150 · E2E 47 passed (total not in the log)", by="CI log reviewed"),
 dict(date="2026-12-14", what="TaskFlow CI run 49236596441", result="161/165 (4 failed: test setup, BUG-03)", by="CI log reviewed"),
 dict(date="2026-12-15", what="Main test cycle, five live apps", result=f"UI {P}/{N} · API {API_P}/{len(API)} · screen sizes {sum(not m['sideScroll'] and not m['jsErrors'] and not m['brokenImages'] for m in D.matrix)}/{len(D.matrix)}", by="Executed by me"),
 dict(date="2026-12-15", what="Follow-up session: roles, exploratory, accessibility, DevTools", result=f"Role checks {RB_OK}/{len(RBAC)} as expected · 12 exploratory probes · 6 pages checked for accessibility", by="Executed by me"),
]

def write_data():
    data = dict(generated=M.EXEC_DATE, tcs=TCS, bugs=BUGS, api=API, projects=PM, documented=M.DOCUMENTED,
                reqs=[dict(id=r[0], project=r[1], module=r[2], desc=r[3], tcs=r[4], bugs=r[5], note=r[6]) for r in M.REQS],
                lifecycle=M.LIFECYCLE, side=M.SIDE_STATES, types=M.TYPE_GROUPS,
                timeline=TIMELINE, rbac=[dict(role=r["role_name"], page=r["page"], expected=r["expected"], observed=r["observed"], match=r["match"]) for r in RBAC])
    write("assets/data/qa-data.js", "/* Generated by tools/build_site.py from qa-runs/2026-12-15 — do not edit by hand */\nwindow.QA = " + json.dumps(data, ensure_ascii=False) + ";\n")

# ======================================================================== home
# home "How I test": method only; every link is real output, and no retest result is claimed
PROCESS = [("Understand", "Read the application, its README and its UI, and write down requirements and open questions. None of the apps had a formal specification.", "docs/RTM.html", "Requirements (RTM)"),
           ("Plan and design", "Write the test plan, then positive, negative and boundary cases traced to each requirement.", "docs/Test-Plan.html", "Test plan"),
           ("Execute", "Run the cases by hand and with Playwright on the live sites, keeping a screenshot as evidence for each result.", "test-cases.html", "Test cases"),
           ("Report", "Reproduce, isolate the layer, then report the defect with severity, priority, steps and evidence.", "defects.html", "Bug reports"),
           ("Retest", "After a fix, retest the defect and run the regression checklist. No fix has been deployed yet, so no retest results are shown.", "docs/Regression-Checklist.html", "Regression checklist")]
def home():
    sev_counts = {s: sum(b["severity"] == s for b in BUGS) for s in ["Critical", "Major", "Medium", "Minor"]}
    comp = [("Manual & functional testing", "Positive, negative and boundary test cases on live apps, traced to requirements.", "test-cases.html"),
            ("Exploratory testing", "Charter-based sessions with notes, like the TaskFlow session that found BUG-09.", "qa-practice.html#exploratory"),
            ("Bug investigation", "Reproduce, isolate the layer, separate real defects from environment and access blockers.", "qa-practice.html#triage"),
            ("Roles & permissions", f"{len(RBAC)} role-based access checks on TaskFlow, expected vs observed, per role.", "qa-practice.html#rbac"),
            ("API testing", "Postman collections with assertions on status codes, bodies, auth and errors, run with Newman.", "api-testing.html"),
            ("Playwright automation", "Page objects, fixtures, API and UI tests, HTML reports, traces and CI.", "playwright.html")]
    def exp_card(x): return f"""<article class="slide exp"><div class="slide-top"><span class="etype">{esc(x['type'])}</span><span>{esc(x['when'])}</span></div>
<span class="kind">{esc(x['kind'])}</span><h3 class="deck-h">{esc(x['org'])}</h3><p class="role-line">{esc(x['role'])}</p>
{('<div class="navy-box"><b>Testing work</b><ul>' + ''.join(f'<li>{esc(q)}</li>' for q in x['qa']) + '</ul></div>') if x['qa'] else ''}
{('<div class="dev-box"><b>Development work</b><ul>' + ''.join(f'<li>{esc(q)}</li>' for q in x['dev']) + '</ul></div>') if x['dev'] else ''}
{f'<p class="small"><b>How it helps my QA work:</b> {esc(x["helps"])}</p>' if x.get('helps') else ''}
<ul class="tags">{''.join(f'<li>{esc(t)}</li>' for t in x['tech'])}</ul></article>"""
    by = {x["org"].split(":")[0]: x for x in C.EXPERIENCE}
    # B. professional experience (employers), C. paid freelance client projects and A. independent projects
    # (own applications) are kept apart
    pro, pro_wide = ["EthSwitch", "WeTech PLC"], ["Tofi Technologies"]
    cli = ["5C Mentorship", "Matrimonial platform (Mawaddah)", "Ancharo", "AFUR Import PLC"]
    ind = ["Independent QA test cycle", "Independent full-stack developer & tester"]
    assert set(pro + pro_wide + cli + ind) == set(by), "experience groups out of sync"
    wide_card = lambda k: exp_card(by[k]).replace('class="slide exp"', 'class="slide exp exp-wide"', 1)
    exp = ('<h3 class="exp-group" id="professional">Professional experience <small>Work for employers</small></h3><div class="exp-grid">'
           + "".join(exp_card(by[k]) for k in pro) + "".join(wide_card(k) for k in pro_wide) + "</div>"
           '<h3 class="exp-group" id="freelance">Freelance client projects <small>Paid work for clients · <a href="projects.html#client-work">results</a></small></h3><div class="exp-grid">'
           + "".join(exp_card(by[k]) for k in cli) + "</div>"
           '<h3 class="exp-group" id="independent">Independent projects <small>Applications I built and tested myself to demonstrate my QA skills · not client work</small></h3><div class="exp-grid">'
           + "".join(exp_card(by[k]) for k in ind) + "</div>")
    top_sk = [(cat, [n for n, l in C.SKILLS[cat] if l == "P"][:5]) for cat in ["Manual testing", "Defects", "API testing", "Automation"]]
    skills_sample = "".join(f'<a class="slide sk-card" href="skills.html"><h3>{esc(cat)}</h3><ul>' + "".join(f"<li>{esc(n)}</li>" for n in ns) + '</ul><span class="more">Full list →</span></a>' for cat, ns in top_sk)
    fan = "".join(f'<a href="projects/{next(p["slug"] for p in C.PROJECTS if p["name"] == n)}.html" style="--k:{k};--r:{k * 9}deg;z-index:{10 - abs(k)}"><img src="assets/evidence/{f}" alt="{esc(n)} on a phone screen" loading="lazy"><span>{esc(n)}</span></a>' for k, (n, f) in zip(range(-3, 4), PHONE))
    cards = []
    for p, m in zip(C.PROJECTS, PM):
        thumb = f'<a class="cover" href="projects/{p["slug"]}.html"><img src="assets/evidence/{COVER[p["name"]]}"{dims("assets/evidence/" + COVER[p["name"]])} alt="{esc(p["name"])} desktop screenshot" loading="lazy"></a>'
        if m["executed"]:
            res = f"<span class='label {'pass' if not m['failed'] else 'fail'}'>{m['passed']}/{m['executed']} passed · 15 Dec</span>"
        elif p["name"] == "PaySure":
            res = "<span class='label block'>Documented phase reports · 2 Dec</span>"
        else:
            res = "<span class='label block'>Suite written · no published run</span>"
        cards.append(f"""<article class="slide pcard"><div class="pcard-media">{thumb}</div><div class="pcard-body">
<span class="kind">{esc(p['kind'])}</span><h3 class="deck-h">{p['name']}</h3><p>{esc(p['overview'])}</p>
<p class="small">{res} {' '.join(f"<a class='bug-chip' href='defects.html#{b}'>{b}</a>" for b in m['bugs'])}</p>
<div class="links"><a class="btn sm primary" href="projects/{p['slug']}.html">Project report →</a>{(' ' + ext(p['live'], 'Live')) if p['live'] else ''}{(' ' + ext(p['repo'], 'Repo')) if p['repo'] else ''}</div></div></article>""")
    cases = "".join(f'<a class="slide case-teaser" href="case-studies.html#{c["id"]}"><span class="kind">{c["project"]}{" · " + c["bug"] if c["bug"] else " · no defect"}</span><h3>{esc(c["title"])}</h3><span class="more">Read the case study →</span></a>' for c in C.CASES)
    docs = [("Test plan", "20-section plan for the 15 Dec cycle", "PDF"), ("Requirements traceability", "Requirements → cases → bugs", "XLSX · CSV · PDF"),
            ("Test execution report", "Totals, pass rate, defects, limits", "PDF"), ("Regression checklist", "9 reusable module checklists", "PDF"),
            ("API test report", f"{len(API)} requests with payloads", "PDF · Postman"), ("Automation report", "Frameworks, scripts, CI runs", "PDF")]
    body = f"""
<section class="hero" id="home"><div class="wrap">
 <div class="hero-frame">
  <div class="hero-grid">
   <div>
    <span class="sticker lav">Junior QA Engineer · Based in Ethiopia · Open to remote work</span>
    <h1><span class="bold">Hey, it’s</span> <span class="bold">Riham</span></h1>
    <span class="script" aria-hidden="true">quality assurance</span>
    <p class="role">{TITLE}</p>
    <p class="lead">I am a junior QA engineer who tests web applications and SaaS products on my own: I plan the checks, run them, reproduce what fails and write clear bug reports with steps, evidence and severity. I also check APIs and automate repeat checks with Playwright.</p>
    <div class="btns">
      <a class="btn primary" href="work.html">View My Testing Work</a>
      <a class="btn wine" href="contact.html#hire">Hire Me for QA Testing</a>
      <a class="btn" href="{CV}" download>Download My CV</a>
    </div>
   </div>
   <div class="portrait">
    <div class="back"></div>
    <div class="photo"><img src="assets/img/riham.jpg"{dims("assets/img/riham.jpg")} alt="Portrait of Riham Awol"></div>
    <span class="pill-tag t1">junior QA engineer</span>
    <span class="sticker pink t2">open to remote roles</span>
    <span class="sticker sage t3">{P}/{N} cases passed</span>
    <div class="hero-social"><a href="{C.GITHUB}" target="_blank" rel="noopener">{svg("code")} GitHub</a><a class="li" href="{C.LINKEDIN}" target="_blank" rel="noopener">{svg("in")} LinkedIn</a></div>
   </div>
  </div>
  <nav class="quick" aria-label="Quick links"><span>Start here:</span>
   <a href="fintech-qa.html">Payment QA case study</a><a href="api-testing.html">API testing</a><a href="playwright.html">Playwright framework</a><a href="sql-testing.html">SQL checks</a><a href="defects.html">Bug reports</a><a href="{SAMPLE_BUG}" target="_blank" rel="noopener">Sample bug report (PDF)</a><a href="services.html">Services</a></nav>
 </div>
</div></section>

<section id="works" class="works" aria-label="My works">
  <div class="fan"><div class="fan-in">{fan}</div></div>
  <div class="wrap"><p class="works-title">My works</p>
  <p class="center small muted">Mobile screenshots from my own applications. Tap one to open its QA project report.</p></div>
</section>

<section class="stats-band band" aria-label="Key numbers"><div class="wrap">
  <div class="stats">
    <div class="stat"><b>{N}</b><span>UI test cases executed on 5 live apps: {P} passed, {F} failed ({round(100 * P / N)}%)</span></div>
    <div class="stat"><b>{len(BUGS)}</b><span>defects reported: {len(MAIN_BUGS)} in the main cycle, {len(FU_BUGS)} in the follow-up session ({sev_counts['Critical']} critical, {sev_counts['Major']} major, {sev_counts['Medium']} medium, {sev_counts['Minor']} minor)</span></div>
    <div class="stat"><b>{len(API)}</b><span>API checks on two back ends: {API_P} passed, {len(API) - API_P} failed with server errors (500)</span></div>
    <div class="stat"><b>{RB_OK}/{len(RBAC)}</b><span>role-based access checks on TaskFlow matched the expected access (follow-up session)</span></div>
  </div>
  <p class="source">Main cycle and same-day follow-up session on the live production sites, 15 Dec 2026, counted separately. Scripts and raw results: <a href="{RUNS}" target="_blank" rel="noopener">qa-runs/2026-12-15</a>. <a href="dashboard.html">Open the dashboard →</a></p>
</div></section>

<section id="competencies"><div class="wrap">
  {head("What I do", "How I can help <em>your team</em>", "I take an application, design the tests, run them, reproduce and isolate what fails, and report it with evidence a developer can act on. Where checks repeat, I automate them.")}
  <div class="grid g3 comp">{''.join(f'<a class="slide comp-card" href="{h}"><span class="num">0{i}</span><h3>{t}</h3><p>{d}</p></a>' for i, (t, d, h) in enumerate(comp, 1))}</div>
  <p class="more-link"><a href="services.html">QA services →</a> · <a href="skills.html">Skills matrix →</a></p>
</div></section>

<section id="skills" class="band"><div class="wrap">
  {head("Skills", "Skills I <em>use</em>", "A sample from the skills matrix: skills used in the recorded work on this site. The full matrix also lists working knowledge and what I am still learning.")}
  <div class="grid g4 sk-grid">{skills_sample}</div>
  <div class="btns center"><a class="btn primary" href="skills.html">See the full skills matrix →</a></div>
</div></section>

<section id="experience"><div class="wrap">
  {head("Experience", "Experience", STATEMENT + " Confidential employer work is not described in detail.")}
  {exp}
</div></section>

<section id="education" class="band"><div class="wrap">
  {head("Education", "Education")}
  <div class="edu-card slide"><span class="kind">BSc Computer Science</span><h3 class="deck-h">HiLCoE School of Computer Science &amp; Technology</h3><p>Addis Ababa · graduated 16 March 2026</p><p class="small muted">Previously at Hawassa University (2021–2022).</p></div>
</div></section>

<section id="process"><div class="wrap">
  {head("How I test", "From requirement <em>to retest</em>", "The same five steps behind every project below. Each step links to the real output from my 15 Dec 2026 test cycle.")}
  <ol class="grid process-steps">{''.join(f'<li class="slide"><span class="step-n">{i:02d}</span><h3>{t}</h3><p>{d}</p><a href="{h}">{l}&nbsp;→</a></li>' for i, (t, d, h, l) in enumerate(PROCESS, 1))}</ol>
</div></section>


<section id="projects" class="band"><div class="wrap">
  {head("QA projects", "Projects <em>tested</em>", f"{num(len(C.PROJECTS))} web applications I developed and tested independently to demonstrate my QA skills (not client work). Each has a full project report: scope, method, results, defects, evidence and lessons.")}
  <div class="pgrid">{''.join(cards)}</div>
  <div class="btns center"><a class="btn primary" href="projects.html">All projects →</a></div>
  <p class="more-link center">Paid freelance client projects, with their test results: {", ".join(f'<a href="projects.html#{c["slug"]}">{esc(c["name"])}</a>' for c in C.CLIENT_WORK)}</p>
  <p class="more-link center">Also built and tested, live and locally (independent projects, separate from the test cycles): {", ".join(f'<a href="projects.html#{a["slug"]}">{esc(a["name"])}</a>' for a in C.MORE_APPS)}</p>
</div></section>

<section id="featured"><div class="wrap">
  {head("Featured case study · simulated", "Payment transaction <em>QA</em>", "A full test cycle on a payment API I built for practice: no real gateway, no real data. The runs and their results are real.")}
  <div class="stats">
   <div class="stat"><b>{S['ps_scenarios']}</b><span>payment scenarios: success, decline, duplicate, reversal, amounts, timeout, retry, auth, access, reconciliation, references, concurrency</span></div>
   <div class="stat"><b>{S['ps_defects']}</b><span>defects found on the planted-defect build (3 critical, 1 major, 1 medium)</span></div>
   <div class="stat"><b>{S['ps_v10_passed']}/{S['ps_tests']}</b><span>Playwright tests passed on v1.0, the build with planted defects</span></div>
   <div class="stat"><b>{S['ps_v11_passed']}/{S['ps_tests']}</b><span>passed on v1.1 after the fixes: every defect retested</span></div>
  </div>
  <div class="feat-row">
   <div class="feat-text"><h3>Three layers of checks</h3><p>Playwright for the API and the merchant console, a Postman collection run with Newman ({S['ps_requests']} requests, {S['ps_assertions']} assertions), and {S['ps_sql_checks']} SQL checks on the ledger. Each layer caught defects the others missed: Postman could not see the double charge on a timeout, SQL could not see one merchant reading another's payment.</p>
    <div class="btns"><a class="btn primary" href="fintech-qa.html">Read the case study</a><a class="btn" href="assets/docs/Payment-QA-Report.pdf" target="_blank" rel="noopener">QA report (PDF)</a></div><p class="small" style="margin:12px 0 0"><a href="playwright.html">See the Playwright tests →</a> · <a href="sql-testing.html">SQL checks →</a></p></div>
   <div class="feat-shot">{tile("paysim/report-v1.0-tc06.png", "Playwright report: PAY-TC-06 failed, one debit written on a timeout (simulated system, real run)", "PAY-TC-06 failure")}</div>
  </div>
</div></section>

<section id="case-studies" class="band"><div class="wrap">
  {head("Case studies", "How I <em>investigate</em>", f"{num(len(C.CASES))} problems, each told the same way: requirement, approach, findings, impact, recommendation, retest.")}
  <div class="grid g3">{cases}</div>
</div></section>

<section id="automation"><div class="wrap">
  {head("Automation highlights", "Automation <em>in practice</em>")}
  <div class="grid g3">
    <div class="slide"><h3>Playwright framework</h3><p>Page objects, fixtures, API + UI tests, traces and HTML reports, run in GitHub Actions.</p><a href="playwright.html">See the framework →</a></div>
    <div class="slide"><h3>Playwright on live sites</h3><p>{N} UI cases scripted in JavaScript; each check saves a screenshot and a JSON result.</p><a href="automation.html#playwright">See the scripts →</a></div>
    <div class="slide"><h3>API and SQL</h3><p>{len(API)} live API checks that isolated BevSupply's outage to the database layer, plus Postman and SQL checks on the payment simulator.</p><a href="api-testing.html">API testing →</a></div>
  </div>
</div></section>

<section id="docs" class="band"><div class="wrap">
  {head("QA documentation", "Documents a team <em>can use</em>")}
  <div class="grid g3">{''.join(f'<a class="slide doc-teaser" href="docs.html"><h3>{t}</h3><p>{d}</p><span class="label block">{f}</span></a>' for t, d, f in docs)}</div>
  <div class="btns center"><a class="btn primary" href="{SAMPLE_BUG}" download>Download Sample Bug Report</a><a class="btn" href="docs.html">All QA documents</a></div>
</div></section>

<section class="contact" id="contact"><div class="wrap">
  <p class="eyebrow">Contact</p>
  <h2>What’s <em>next?</em></h2>
  <p class="lead">Based in Ethiopia (UTC+3). Available for international remote work: one-time QA testing projects, short-term freelance contracts and ongoing freelance QA assignments.</p>
  <ol class="steps">
    <li>{ic("send")}<b>1 · Send the task</b><small>App link, scope and deadline</small></li>
    <li>{ic("search")}<b>2 · I test</b><small>Test cases, exploratory checks, evidence</small></li>
    <li>{ic("doc")}<b>3 · You get the report</b><small>Clear bug reports and a summary</small></li>
    <li>{ic("redo")}<b>4 · Retest</b><small>Fixes verified, regression checked</small></li>
  </ol>
  <p class="small">{esc(TIMELINE_NOTE)}</p>
  <div class="btns"><a class="btn wine" href="contact.html#hire">Hire Me for QA Testing</a><a class="btn primary" href="{esc(MAILTO)}">E-mail me</a><a class="btn" href="services.html">QA services</a><a class="btn" href="{CV}" download>Download CV</a></div>
  <p class="small contact-links"><a href="{C.LINKEDIN}" target="_blank" rel="noopener">LinkedIn ↗</a> · <a href="{C.GITHUB}" target="_blank" rel="noopener">GitHub ↗</a> · <a href="assets/docs/Riham-Awol-QA-Profile.pdf" target="_blank" rel="noopener">One-page profile (PDF)</a></p>
</div></section>"""
    page("index.html", "Riham Awol — " + TITLE,
         "Riham Awol, Junior QA Engineer in Ethiopia, available for international remote work: manual, SaaS, API, exploratory, responsive and regression testing, with recorded results.",
         body, "index.html")

ICON = {
 "send": '<path d="M4 12 20 4l-4 16-4-7-8-1z"/>', "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5"/>',
 "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M9 12h6M9 16h6M14 3v4h4"/>', "redo": '<path d="M19 12a7 7 0 1 1-2.1-5"/><path d="M19 4v5h-5"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>', "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5"/>',
 "in": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
}
def ic(n): return f'<span class="circle" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[n]}</svg></span>'

ICON.update({
 "read": '<path d="M3 5.5C5.5 4 8.5 4 12 6c3.5-2 6.5-2 9-.5V19c-2.5-1.5-5.5-1.5-9 .5-3.5-2-6.5-2-9-.5z"/><path d="M12 6v13.5"/>',
 "pdf": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 13h1.5a1.5 1.5 0 0 1 0 3H9v-3zm0 3v2"/>',
 "xlsx": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9.5h16M4 15h16M10 4v16"/>',
 "csv": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 11h6M9 14.5h6M9 18h4"/>',
 "postman": '<circle cx="12" cy="12" r="8.5"/><path d="m8.5 15.5 7-7M11 8.5h4.5V13"/>',
 "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
 "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
})
FMT_ICON = {"Read online": "read", "PDF": "pdf", "Excel": "xlsx", "Excel (cases)": "xlsx", "CSV": "csv", "Postman": "postman"}
def svg(n): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'
def fmt_btn(name, href, primary=False):
    """Round icon button with a visible caption; the full action is in aria-label and title."""
    kind = "Open" if href.endswith((".html", ".pdf")) else "Download"
    what = {"Read online": "read online", "Excel (cases)": "Excel test cases", "Postman": "Postman collection"}.get(name, name)
    lbl = f"{kind} {what}" if name != "Read online" else "Read online"
    attr = 'target="_blank" rel="noopener"' if href.endswith(".pdf") else ("" if href.endswith(".html") else "download")
    return (f'<a class="icon-btn{" primary" if primary else ""}" href="{href}" {attr} aria-label="{lbl}" title="{lbl}">'
            f'<span class="ib">{svg(FMT_ICON.get(name, "download"))}</span><span class="ib-cap">{esc(name.replace(" (cases)", ""))}</span></a>')

def social(pre):
    return (f'<div class="social"><a href="{esc(MAILTO)}" aria-label="E-mail" title="E-mail">{svg("mail")}</a>'
            f'<a href="{C.LINKEDIN}" target="_blank" rel="noopener" aria-label="LinkedIn" title="LinkedIn">{svg("in")}</a>'
            f'<a href="{C.GITHUB}" target="_blank" rel="noopener" aria-label="GitHub" title="GitHub">{svg("code")}</a>'
            f'<a href="{pre}{CV}" download aria-label="Download CV" title="Download CV">{svg("download")}</a></div>')

def footer(pre):
    col = lambda title, links: f'<div class="fcol"><h3>{title}</h3><ul>' + "".join(f'<li><a href="{h if h.startswith(("http", "mailto")) else pre + h}"{" target=_blank rel=noopener" if h.startswith("http") else ""}{" download" if h.endswith(".pdf") else ""}>{t}</a></li>' for t, h in links) + '</ul></div>'
    return f"""<footer class="site-footer">
 <div class="wrap fgrid">
  <div class="fbrand"><h3 class="fname"><img class="logo-mark" src="{pre}assets/img/favicon-192.png" alt="" width="40" height="40">Riham Awol</h3>
   <p>{TITLE}. Based in Ethiopia (UTC+3), available for international remote work.</p>
   <a class="btn sm primary" href="{pre}contact.html#hire">Hire me for QA testing</a></div>
  {col("Testing work", [("All testing work", "work.html"), ("Projects", "projects.html"), ("Sample bug report (PDF)", SAMPLE_BUG), ("Payment QA (simulated)", "fintech-qa.html"), ("Test cases", "test-cases.html"), ("Bug reports", "defects.html"), ("API testing", "api-testing.html"), ("Playwright framework", "playwright.html"), ("SQL testing", "sql-testing.html")])}
  {col("More", [("Dashboard", "dashboard.html"), ("QA in practice", "qa-practice.html"), ("Case studies", "case-studies.html"), ("Live-site automation", "automation.html"), ("QA documents", "docs.html"), ("Services", "services.html"), ("Skills", "skills.html"), ("Approach", "approach.html")])}
  {col("Get in touch", [("Hire me", "contact.html#hire"), ("E-mail", MAILTO), ("LinkedIn", C.LINKEDIN), ("GitHub", C.GITHUB), ("Download CV", CV)])}
 </div>
 <div class="fstrip"><div class="wrap">
  <div><b>Open to remote QA work</b><span>International remote QA roles, one-time testing projects and short-term freelance contracts.</span></div>
  <div><b>E-mail</b><a href="{esc(MAILTO)}">{C.EMAIL}</a></div>
  <div><b>Connect</b>{social(pre)}</div>
 </div>
 <div class="wrap fcopy">© 2026 Riham Awol · Results and screenshots come from recorded test runs, dated with each record. Work on the simulated payment system is labelled as simulated.</div></div>
</footer>"""

def contact():
    body = page_head("Contact", "Contact me", "A QA testing project, a QA role or a question about my work? E-mail me directly or use the form, and I will reply by e-mail.",
                     f'<div class="btns"><a class="btn wine" href="#hire">Hire Me for QA Testing</a><a class="btn primary" href="{esc(MAILTO)}">E-mail me directly</a></div>') + f"""
<section class="contact-page"><div class="wrap cp-grid">
 <div class="slide cp-form">
  <h2 class="cp-h">Send me a message</h2>
  <p class="muted">Tell me about the role, project or test task. Fields marked * are required.</p>
  <form id="contact-form" novalidate data-to="{C.EMAIL}">
   <div class="frow">
    <label>First name *<input name="first" autocomplete="given-name" required placeholder="Your first name"></label>
    <label>Last name<input name="last" autocomplete="family-name" placeholder="Your last name"></label>
   </div>
   <div class="frow">
    <label>E-mail *<input name="email" type="email" autocomplete="email" required placeholder="you@company.com"></label>
    <label>Company<input name="company" autocomplete="organization" placeholder="Company or team (optional)"></label>
   </div>
   <label>Subject *<select name="subject" required>
     <option value="">Choose a topic</option><option>{HIRE_SUBJECT}</option><option>QA role</option><option>Contract or freelance testing</option>
     <option>Test task</option><option>Question about my portfolio</option><option>Other</option></select></label>
   <label>Message *<textarea name="message" rows="6" required minlength="10" placeholder="Your message"></textarea></label>
   <p class="form-error" role="alert" hidden></p>
   <div class="form-foot"><p class="small muted">Your message is sent from your own e-mail account. Nothing is stored on this site.</p>
    <button class="btn primary" type="submit">{svg("send")} Send message</button></div>
  </form>
  <div class="send-panel" id="send-panel" hidden tabindex="-1">
   <h3>Your message is ready. Choose how to send it:</h3>
   <div class="send-opts">
    <a class="btn primary" id="send-gmail" target="_blank" rel="noopener">Send with Gmail</a>
    <a class="btn" id="send-outlook" target="_blank" rel="noopener">Send with Outlook</a>
    <a class="btn" id="send-app">Open my e-mail app</a>
    <button class="btn" type="button" id="send-copy">Copy message</button>
   </div>
   <p class="small muted" id="send-status" role="status">Or e-mail it yourself to <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>.</p>
   <button class="linkish" type="button" id="send-edit">← Edit the message</button>
  </div>
 </div>
 <aside class="cp-card">
  <h2>Hi! I’m happy to help with your <em>testing</em>.</h2>
  <ul class="cp-items">
   <li><span class="ib">{svg("mail")}</span><div><b>E-mail</b><a href="{esc(MAILTO)}">{C.EMAIL}</a></div></li>
   <li><span class="ib">{svg("in")}</span><div><b>LinkedIn</b><a href="{C.LINKEDIN}" target="_blank" rel="noopener">linkedin.com/in/riham-awol</a></div></li>
   <li><span class="ib">{svg("code")}</span><div><b>GitHub</b><a href="{C.GITHUB}" target="_blank" rel="noopener">github.com/Riham-Awol</a></div></li>
   <li><span class="ib">{svg("pin")}</span><div><b>Location</b><span>Ethiopia (UTC+3)</span></div></li>
   <li><span class="ib">{svg("globe")}</span><div><b>Availability</b><span>Available for international remote work</span></div></li>
  </ul>
  <div class="cp-connect"><b>Connect with me</b>{social("")}</div>
 </aside>
</div></section>
<section class="band hire" id="hire"><div class="wrap">
 {head("Freelance QA testing", "Hire me for <em>QA testing</em>", "Send the application link and what you need tested. The e-mail button opens a ready-made project inquiry in your e-mail app; fill in the details and send.")}
 <div class="grid g2 hire-grid">
  <div class="slide"><h3>Send a project inquiry</h3>
   <p>The draft has the subject <b>“{esc(HIRE_SUBJECT)}”</b> and asks for the application URL, testing requirements, expected deadline and available test environment.</p>
   <div class="btns"><a class="btn wine" href="{esc(MAILTO)}">E-mail a project inquiry</a><a class="btn" href="{esc(GMAIL)}" target="_blank" rel="noopener">Open the draft in Gmail</a></div>
   <p class="small muted">Or write to <a href="{esc(MAILTO)}">{C.EMAIL}</a>. Please do not send passwords by e-mail; we agree a secure way to share test accounts.</p>
   <h3>See what you would receive</h3>
   <p class="small"><a href="{SAMPLE_BUG}" download>Sample bug report (PDF)</a> · <a href="docs.html">QA documents</a> · <a href="services.html#more-services">What each service includes</a></p>
   <p class="small"><a href="{C.LINKEDIN}" target="_blank" rel="noopener">LinkedIn ↗</a> · <a href="{C.GITHUB}" target="_blank" rel="noopener">GitHub ↗</a></p></div>
  <div class="slide"><h3>Availability</h3><ul class="check">{''.join(f"<li>{esc(x)}</li>" for x in AVAIL)}</ul>
   <p class="small">{esc(TIMELINE_NOTE)}</p></div>
 </div>
</div></section>"""
    sent = page_head("Contact", "Thank <em>you</em>", "Your message was prepared and handed to your e-mail. If you pressed Send there, it is on its way to me and I will reply by e-mail to the address you used.",
        f'<p class="sent-count" role="status">Returning to the contact page in <b id="sent-sec">8</b> seconds.</p>'
        f'<div class="btns"><a class="btn primary" href="contact.html">Back to the contact page now</a><a class="btn" href="index.html">Home</a></div>'
        f'<p class="small muted ph-note">Did not send? Try again from the contact page, or write to <a href="{esc(MAILTO)}">{C.EMAIL}</a>.</p>'
        '<noscript><meta http-equiv="refresh" content="8;url=contact.html"></noscript>')
    page("message-sent.html", "Message sent — Riham Awol, Junior QA Engineer", "Confirmation after sending a message to Riham Awol from the contact page.", sent, "contact.html", scripts=("main.js", "sent.js"))
    page("contact.html", "Contact — Riham Awol, Junior QA Engineer", "Hire Riham Awol, Junior QA Engineer based in Ethiopia, for freelance QA testing: one-time projects, short-term contracts or ongoing assignments, remote.", body, "contact.html", scripts=("main.js", "contact.js"))

# ======================================================================== dashboard
def dashboard():
    opts = lambda vals: "".join(f"<option>{esc(v)}</option>" for v in vals)
    body = page_head("Test management dashboard", "QA dashboard", "Every figure is calculated in your browser from the recorded test cases and defects. Use the filters; a metric that the records cannot support shows as unavailable.") + f"""
<section class="dash"><div class="wrap">
  <form class="filterbar" id="dash-filters" aria-label="Dashboard filters">
    <label>Project<select name="project"><option value="">All projects</option>{opts(APPS)}</select></label>
    <label>Testing type<select name="type"><option value="">All types</option>{opts(M.TYPE_GROUPS)}</select></label>
    <label>Execution status<select name="status"><option value="">All</option><option>Passed</option><option>Failed</option><option>Blocked</option><option>Not executed</option></select></label>
    <label>Date<select name="date"><option value="">All dates</option><option value="2026-12-15">15 Dec 2026</option></select></label>
    <label>Bug severity<select name="severity"><option value="">All</option>{opts(["Critical", "Major", "Medium", "Minor"])}</select></label>
    <label>Bug priority<select name="priority"><option value="">All</option>{opts(["P0", "P1", "P2", "P3"])}</select></label>
    <label>Defect status<select name="bstatus"><option value="">All</option>{opts(M.LIFECYCLE + M.SIDE_STATES)}</select></label>
    <button type="reset" class="btn sm">Reset</button>
  </form>
  <p class="filter-note" id="dash-note" aria-live="polite"></p>
  <div class="kpis" id="kpis"></div>
  <div class="chart-grid">
    <figure class="panel" id="ch-exec"><figcaption>Test execution summary</figcaption><div class="chart"></div></figure>
    <figure class="panel" id="ch-proj"><figcaption>Pass / fail by project</figcaption><div class="chart"></div></figure>
    <figure class="panel" id="ch-sev"><figcaption>Defects by severity</figcaption><div class="chart"></div></figure>
    <figure class="panel" id="ch-status"><figcaption>Defect status (lifecycle)</figcaption><div class="chart"></div></figure>
    <figure class="panel" id="ch-cmp"><figcaption>Project comparison</figcaption><div class="chart"></div></figure>
    <figure class="panel" id="ch-rbac"><figcaption>Role-based access checks (TaskFlow, follow-up session)</figcaption><div class="chart"></div></figure>
  </div>
  <section class="panel project-report" aria-labelledby="pr-title">
    <div class="pr-head"><h2 id="pr-title" class="h3">Project report</h2>
      <label>Select project<select id="pr-select">{opts([p['name'] for p in C.PROJECTS])}</select></label></div>
    <div id="pr-body"></div>
  </section>
  <section class="panel"><h2 class="h3">Results documented in project repositories</h2>
    <p class="small muted">Not part of the 15 Dec run and not counted above. Copied from each repository's own test report or CI log.</p>
    <div class="table-wrap"><table><thead><tr><th>Project</th><th>Date</th><th>Suite</th><th>Result</th><th>Source</th></tr></thead><tbody>
    {''.join(f"<tr{' class=muted-row' if d.get('superseded') else ''}><td>{d['project']}</td><td>{d['date']}</td><td>{esc(d['suite'])}</td><td>{d['passed']}{'/' + str(d['total']) if d['total'] else ' passed'}</td><td>{esc(d['source'])}</td></tr>" for d in M.DOCUMENTED)}
    </tbody></table></div>
    <p class="small muted">Rows marked “earlier phase snapshot” are the same PaySure integration suite at an earlier phase. They are shown for history and must not be added to the latest result.</p></section>
  <section class="panel" id="timeline"><h2 class="h3">Testing timeline</h2>
    <p class="small muted">Each run is listed on its own. Results from different runs, projects or phases are never added into one total.</p>
    <div class="table-wrap"><table><thead><tr><th>Date</th><th>Run</th><th>Result</th><th>Who ran it</th></tr></thead><tbody>
    {''.join(f"<tr><td class=nw>{t['date']}</td><td>{esc(t['what'])}</td><td>{esc(t['result'])}</td><td>{esc(t['by'])}</td></tr>" for t in TIMELINE)}
    </tbody></table></div></section>
  <section class="panel" id="failed-vs-defects"><h2 class="h3">Failed test cases are not the same as defects</h2>
    <p class="small muted">{F} UI cases failed in the main cycle, caused by {len({t['bug'] for t in TCS if t['status'] == 'Failed'})} distinct defects. Some defects failed more than one case; others were found outside the test cases.</p>
    <div class="table-wrap"><table><thead><tr><th>Defect</th><th>Failed UI cases</th><th>Failed API checks</th><th>Found by</th></tr></thead><tbody>
    {''.join(f"<tr><td><a href='defects.html#{b['id']}'>{b['id']}</a> {sev(b['severity'])}</td><td>{', '.join(t['id'] for t in TCS if t['bug'] == b['id'] and t['status'] == 'Failed') or '—'}</td><td>{', '.join(a['id'] for a in API if a.get('bug') == b['id'] and a['status'] == 'Failed') or '—'}</td><td>{esc(b['found'])}</td></tr>" for b in BUGS)}
    </tbody></table></div></section>
  <section class="panel" id="audit"><h2 class="h3">Data audit: where each number comes from</h2>
    <p class="small muted">Checked on 15 Dec 2026 before publishing. Every figure on this site is recalculated from these sources when the site is built.</p>
    <div class="table-wrap"><table><thead><tr><th>Figure</th><th>Shown on</th><th>Source</th><th>Status</th></tr></thead><tbody>
    {''.join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in AUDIT)}
    </tbody></table></div></section>
</div></section>"""
    page("dashboard.html", "QA dashboard — Riham Awol", "Test execution and defect dashboard calculated from real test records.", body, "dashboard.html", ("main.js", "app.js"), data=True)

# ======================================================================== test cases
CATEGORIES = [
 ("Login & authentication", ["T-02", "T-03", "E-09", "E-10", "B-02", "B-03", "C-06"]), ("Registration", ["T-06", "T-08", "E-11"]),
 ("Password reset", ["T-05"]), ("Form validation", ["T-09", "T-10", "T-11", "T-14", "T-15"]), ("Search", ["E-02", "C-02"]),
 ("Filtering & sorting", ["E-03"]), ("Shopping cart", ["E-05", "E-06", "E-07", "E-15", "E-18"]), ("Checkout", ["E-08"]),
 ("Payment / price validation", ["E-14", "E-16", "E-17", "API-07"]), ("API requests", [a["id"] for a in API]),
 ("Role-based access", ["T-04", "B-04", "C-05"]), ("Data validation", ["T-12", "E-06", "E-17"]), ("File uploads", []),
 ("Responsive behaviour", ["T-07", "E-13", "B-05", "C-07", "H-05"]), ("Boundary conditions", ["E-14", "E-15", "T-10", "T-11", "T-14", "T-15"]),
 ("Negative scenarios", ["T-03", "E-10", "E-12", "E-16", "H-03"]), ("Session management", ["T-18", "T-19"]), ("Multi-tenant access", ["T-13"]),
]
def test_cases():
    cat_rows = "".join(f"<tr><td>{c}</td><td>{', '.join(ids) if ids else '—'}</td><td>{'<span class="label pass">Covered</span>' if ids else '<span class=\"label block\">Not covered in the 15 Dec run</span>'}</td></tr>" for c, ids in CATEGORIES)
    gallery = []
    for t in TCS:
        if t["evidence"]:
            gallery.append(f'<figure class="shot" data-cat="{t["project"]}">{tile(t["evidence"], t["id"] + " · " + t["project"] + " — " + t["scenario"])}<figcaption>{t["id"]} · {esc(t["scenario"])} {label(t["status"])}</figcaption></figure>')
    body = page_head("Test case library", "Test cases", f"{N} executed test cases from the 15 Dec 2026 run on five live apps, each traced to a requirement. Search, filter, sort, open a case for full detail, or export.") + f"""
<section class="lib"><div class="wrap">
  <form class="filterbar" id="tc-filters" role="search" aria-label="Search and filter test cases">
    <label class="grow">Search<input type="search" name="q" placeholder="ID or keyword, e.g. T-13 or coupon"></label>
    <label>Project<select name="project"><option value="">All</option>{''.join(f'<option>{a}</option>' for a in APPS)}</select></label>
    <label>Type<select name="type"><option value="">All</option>{''.join(f'<option>{t}</option>' for t in M.TYPE_GROUPS)}</select></label>
    <label>Priority<select name="priority"><option value="">All</option><option>High</option><option>Medium</option><option>Low</option></select></label>
    <label>Status<select name="status"><option value="">All</option><option>Passed</option><option>Failed</option></select></label>
    <label>Sort<select name="sort"><option value="id">ID</option><option value="project">Project</option><option value="priority">Priority</option><option value="status">Status (failed first)</option></select></label>
    <button type="reset" class="btn sm">Reset</button>
  </form>
  <div class="lib-bar"><p id="tc-count" aria-live="polite"></p>
    <div class="exports"><button class="btn sm" id="tc-csv">Export filtered view (CSV)</button>
    <a class="btn sm" href="assets/docs/test-cases.xlsx" download>Excel</a><a class="btn sm" href="assets/docs/Test-Execution-Report.pdf" target="_blank" rel="noopener">PDF report</a></div></div>
  <div class="tc-list" id="tc-list"></div>
  <noscript><p>The interactive library needs JavaScript. Download <a href="assets/docs/test-cases.csv">test-cases.csv</a> instead.</p></noscript>
  <h2 class="subhead">Coverage by category</h2>
  <p class="small muted">Where a category has no recorded case, it is shown as not covered rather than filled with examples.</p>
  <div class="table-wrap"><table><thead><tr><th>Category</th><th>Cases</th><th>Coverage</th></tr></thead><tbody>{cat_rows}</tbody></table></div>
  <p class="small muted">PaySure's receipt-upload E2E suite (24/24, 2 Dec 2026) covers file uploads, but it is documented in that repository and not part of this run.</p>
  <h2 class="subhead" id="evidence">Evidence gallery</h2>
  <div class="filters" role="group" aria-label="Filter screenshots by project"><button data-filter="all" aria-pressed="true">All</button>{''.join(f'<button data-filter="{a}" aria-pressed="false">{a}</button>' for a in APPS)}</div>
  <div class="gallery">{''.join(gallery)}</div>
</div></section>"""
    page("test-cases.html", "Test case library — Riham Awol", "Searchable library of executed test cases with requirements, steps, results and evidence.", body, "test-cases.html", ("main.js", "app.js"), data=True)

# ======================================================================== defects
def defects():
    life = "".join(f"<li{' class=on' if s == 'New' else ''}><b>{s}</b><span data-state='{s}'></span></li>" for s in M.LIFECYCLE)
    body = page_head("Defect management", "Defect reports", f"{len(BUGS)} defects found on 15 Dec 2026: {len(MAIN_BUGS)} in the main test cycle and {len(FU_BUGS)} in the same-day follow-up session ({', '.join(b['id'] for b in FU_BUGS)}). All are New: reported, with no fix deployed yet, so none has a retest result.",
                     f'<div class="btns"><a class="btn primary" href="{SAMPLE_BUG}" download>Download Sample Bug Report</a><a class="btn" href="docs/Sample-Bug-Report.html">Read it online</a></div><p class="small muted ph-note">One of these defects (BUG-02) written up in full: steps, evidence, severity, priority and retest status (PDF, 3 pages).</p>') + f"""
<section class="lib"><div class="wrap">
  <div class="panel"><h2 class="h3">Defect lifecycle</h2>
    <ol class="lifecycle" id="lifecycle">{life}</ol>
    <p class="small muted">Side states: {', '.join(M.SIDE_STATES)}. Counts come from the records; no status is changed without a retest.</p></div>
  <div class="grid g2 defs">
    <div class="panel"><h3>Severity: how badly users are hurt</h3><dl class="kv">
      <dt>Critical</dt><dd>The application fails as a whole, data is seriously lost, or security is seriously broken. Example: BUG-01, nobody can sign in to BevSupply.</dd>
      <dt>Major</dt><dd>Important functionality is broken and many users are affected. Example: BUG-08, developers cannot open their expenses page.</dd>
      <dt>Medium</dt><dd>A feature is partly broken or a workaround exists. Example: BUG-03, CI is red but the app works.</dd>
      <dt>Minor</dt><dd>A small visual or usability problem with limited impact. Example: BUG-09, a misleading message on very long names.</dd></dl></div>
    <div class="panel"><h3>Priority: how soon to fix</h3><dl class="kv"><dt>P0</dt><dd>Immediate: stop and fix</dd><dt>P1</dt><dd>High: fix in this release</dd><dt>P2</dt><dd>Medium: schedule soon</dd><dt>P3</dt><dd>Low: when convenient</dd></dl>
    <p class="small"><b>Severity and priority are separate.</b> Severity describes the damage to users; priority is the business decision on fix order. BUG-03 is only Medium (users are not affected) but P1, because a red pipeline hides every future failure.</p>
    <p class="small muted">Original reports used a P1–P4 scale and a High/Low severity wording; values were mapped one-to-one onto P0–P3 and Critical/Major/Medium/Minor.</p></div>
  </div>
  <form class="filterbar" id="bug-filters" aria-label="Filter defects">
    <label>Project<select name="project"><option value="">All</option>{''.join(f'<option>{a}</option>' for a in sorted(set(b["project"] for b in BUGS)))}</select></label>
    <label>Severity<select name="severity"><option value="">All</option>{''.join(f'<option>{s}</option>' for s in ["Critical", "Major", "Medium", "Minor"])}</select></label>
    <label>Priority<select name="priority"><option value="">All</option>{''.join(f'<option>{s}</option>' for s in ["P0", "P1", "P2", "P3"])}</select></label>
    <label>Status<select name="status"><option value="">All</option>{''.join(f'<option>{s}</option>' for s in M.LIFECYCLE + M.SIDE_STATES)}</select></label>
    <label>Date<select name="date"><option value="">All</option><option value="2026-12-15">15 Dec 2026</option></select></label>
    <button type="reset" class="btn sm">Reset</button>
  </form>
  <div class="lib-bar"><p id="bug-count" aria-live="polite"></p><div class="exports"><button class="btn sm" id="bug-csv">Export (CSV)</button><a class="btn sm" href="assets/docs/defects.xlsx" download>Excel</a></div></div>
  <div id="bug-list"></div>
</div></section>"""
    page("defects.html", "Defect reports — Riham Awol", f"{len(BUGS)} defects with severity, priority, user impact, reproduction steps, evidence, suggested resolution and retest status.", body, "defects.html", ("main.js", "app.js"), data=True)

# ======================================================================== case studies
def case_studies():
    parts = []
    heads = [("background", "Background"), ("requirement", "Requirement"), ("objective", "Testing objective"), ("approach", "Test approach"),
             ("scenarios", "Test scenarios"), ("findings", "Findings"), ("defect", "Defect details"), ("evidence", "Evidence"),
             ("impact", "Impact"), ("recommendation", "Recommendation"), ("retest", "Retesting strategy"), ("lessons", "Lessons learned")]
    for c in C.CASES:
        b = next((x for x in BUGS if x["id"] == c["bug"]), None)
        rows = []
        for k, h in heads:
            if k == "scenarios": v = "<ul>" + "".join(f"<li>{esc(s)}</li>" for s in c["scenarios"]) + "</ul>"
            elif k == "defect":
                v = (f"<a href='defects.html#{b['id']}'>{b['id']}</a> · {sev(b['severity'])} · {b['priority']} · status {b['status']} · reproducibility: {esc(b['repro'])}<br><b>{b['cause_label']}:</b> {esc(b['cause'])}") if b else "No defect: all checks passed."
            elif k == "evidence":
                shots = b["shots"] if b else [("taskflow/T-13-other-tenant.jpg", "T-13: another organization's dashboard returns not found"), ("taskflow/T-18-after-logout.jpg", "T-18: dashboard after sign-out")]
                v = ("<div class='ev-row'>" + "".join(tile(p, cap, cap.split(":")[0][:28]) for p, cap in shots) + "</div>") if shots else ""
                if b and b.get("log"): v += f"<p>{ext(b['log'], 'GitHub Actions run log')}</p>"
                if c["id"] == "api-500": v += "<p>API responses: <a href='automation.html#api'>API-02, -03, -04, -08 returned 500</a>.</p>"
            else: v = esc(c[k])
            rows.append(f"<div class='cs-row'><h3>{h}</h3><div>{v}</div></div>")
        parts.append(f"<article class='slide cs' id='{c['id']}'><div class='slide-top'><span class='dots'>•••</span><span>{c['project']} · independent project</span></div><h2 class='cs-title'>{esc(c['title'])}</h2>{''.join(rows)}</article>")
    nav = "".join(f"<a href='#{c['id']}'>{esc(c['title'].split(':')[0])}: {esc(c['title'].split(':')[1].strip())}</a>" for c in C.CASES)
    body = page_head("QA case studies", "Case studies", "Each one follows the same 12-part structure and uses evidence from the real run. All five come from web applications I developed and tested independently, not from client work. Where a cause is not confirmed, it is labelled suspected.") + f"""
<section><div class="wrap"><nav class="toc" aria-label="Case studies">{nav}</nav>{''.join(parts)}</div></section>"""
    page("case-studies.html", "QA case studies — Riham Awol", "Five QA case studies: pricing boundary defect, API outage, intermittent hydration error, multi-tenant access control, CI pipeline failure.", body, "case-studies.html")

# ======================================================================== automation & API
def read(rel, a=None, b=None):
    lines = open(os.path.join(ROOT, rel), encoding="utf-8").read().splitlines()
    return "\n".join(lines[a:b])
def automation():
    tree = """qa-runs/2026-12-15/
├── README.md                     how to re-run, what is covered
├── scripts/
│   ├── 01-smoke-and-functional.js   TaskFlow + BevSupply smoke and functional
│   ├── 02-taskflow-register.js      creates the test account (once)
│   ├── 03-taskflow-projects.js      project form: validation, boundaries, XSS
│   ├── 04-taskflow-tasks.js         task form, Kanban and Table views
│   ├── 05-taskflow-signout.js       sign-out and session-cookie replay
│   ├── 06-bevsupply-pricing.js      tier boundaries 47/48, cart, coupons
│   ├── 07-screen-size-matrix.js     6 sizes × key pages
│   ├── 08-api-checks.py             11 API requests
│   └── 09-brandai-cinevault-hersolution-smoke.js
└── results/                      results.json, results-other-apps.json, api.json, matrix.json"""
    pricing = esc(read("qa-runs/2026-12-15/scripts/06-bevsupply-pricing.js", 0, 40))
    signout = esc(read("qa-runs/2026-12-15/scripts/05-taskflow-signout.js", 0, 40))
    apipy = esc(read("qa-runs/2026-12-15/scripts/08-api-checks.py", 4, 17))
    api_rows = "".join(f"<tr><td>{a['id']}</td><td>{a['project']}</td><td><code>{a['method']} {esc(a['path'])}</code></td><td>{esc(a['check'])}</td><td>{a['expected']}</td><td>{a['actual']}</td><td>{label(a['status'])}</td></tr>" for a in API)
    methods = [("GET", "Tested", "API-01, -02, -03, -06, -09, -10, -11"), ("POST", "Tested", "API-04, -05, -07, -08"), ("PUT / PATCH / DELETE", "Not tested", "No safe target on production"),
               ("Status codes", "Tested", "200, 400, 401, 500 observed"), ("Auth (no token)", "Tested", "API-06, -07, -10, -11 → 401"), ("Validation / missing fields", "Tested", "API-05 → 400 with field details"),
               ("JSON body", "Checked", "success flag and message read in each response"), ("Schema validation", "Not done", "Learning: JSON Schema with Ajv"), ("Response time", "Not measured", "Unavailable in the records")]
    body = page_head("Live-site automation", "Automation", "Scripts run against my live applications on 15 Dec 2026, CI runs I reviewed, and the API checks. The structured framework is on the <a href=playwright.html>Playwright framework</a> page. Work still in progress is labelled.") + f"""
<section id="playwright"><div class="wrap">
  {head("A · Playwright", "Playwright <em>on live sites</em>", "JavaScript scripts that drive production sites, assert results, save a screenshot per check and write JSON results.")}
  <div class="grid g2">
    <div class="slide"><h3>Architecture</h3><pre class="tree">{esc(tree)}</pre>
      <p class="small">Each script records <code>{{id, app, title, steps, expected, actual, status, shot}}</code>. Sign-in state is saved once (<code>storageState</code>) and reused, which works like a fixture. Credentials come from environment variables, never the code.</p>
      <p>{ext(RUNS, 'Open the scripts on GitHub')}</p></div>
    <div class="slide"><h3>What it covers</h3><ul>
      <li>Positive and negative flows, boundary values (47/48 units, dates, negative numbers)</li>
      <li>Security checks: cross-organization URL, cookie replay after sign-out, HTML in names</li>
      <li>Screenshots as evidence on every check, including failures</li>
      <li>Six screen sizes; phones emulated in Chromium</li></ul>
      <h3>Honest limits</h3><ul>
      <li>Scripts are exploratory-session scripts, not yet a Page Object framework</li>
      <li>Chromium only: Firefox and WebKit not run</li>
      <li>No video or trace files were kept for this run</li></ul></div>
  </div>
  <details class="code"><summary>Real code: BevSupply tier boundary (06-bevsupply-pricing.js)</summary><pre>{pricing}</pre></details>
  <details class="code"><summary>Real code: TaskFlow session replay after sign-out (05-taskflow-signout.js)</summary><pre>{signout}</pre></details>
  <div class="grid g2" style="margin-top:20px">
    <div class="slide"><h3>Yora Beauty suite</h3><p>61 Playwright tests in 25 spec files (booking, billing, roles, accessibility, responsive). <span class="label block">No published run yet</span></p></div>
    <div class="slide"><h3>Page Object Model</h3><p>Used in the <a href="playwright.html">Playwright framework</a> for the payment simulator. These earlier live-site scripts keep selectors inline; moving them into page objects is the next step.</p></div>
  </div>
</div></section>

<section id="selenium" class="band"><div class="wrap">
  {head("B · Selenium", "Selenium, Java <em>& Cucumber</em>")}
  <div class="grid g2">
    <div class="slide"><h3>Status</h3><table class="mini"><tbody>
      <tr><td>Selenium WebDriver (Python)</td><td><span class="label pass">Working knowledge</span></td></tr>
      <tr><td>Java + Selenium + Maven</td><td><span class="label block">In progress</span></td></tr>
      <tr><td>Cucumber, Gherkin, step definitions, hooks</td><td><span class="label block">In progress</span></td></tr>
      <tr><td>Page Object Model</td><td><span class="label block">In progress</span></td></tr>
      <tr><td>Published repository and run report</td><td><span class="label fail">Not yet</span></td></tr></tbody></table>
      <p class="small muted">The learning project (practice site) is not on GitHub yet, so no results are shown. This section will link to it with a run report once it is published.</p></div>
    <div class="slide"><h3>Structure I am building</h3><pre class="tree">{esc('''src/test/java/
├── pages/        LoginPage, InventoryPage, CartPage   (Page Object Model)
├── steps/        LoginSteps, CartSteps                (step definitions)
├── hooks/        Hooks: driver setup, screenshot on failure
└── runners/      TestRunner (Cucumber + JUnit)
src/test/resources/features/
└── login.feature, cart.feature                       (Gherkin)''')}</pre>
      <p class="small muted">Shown as a plan. Nothing here is claimed as executed.</p></div>
  </div>
</div></section>

<section id="ci"><div class="wrap">
  {head("C · CI/CD", "Pipelines I <em>reviewed</em>", "Real GitHub Actions runs, including the red ones. No result here is made green.")}
  <div class="table-wrap"><table><thead><tr><th>Repository / run</th><th>Date</th><th>Tests</th><th>Pipeline</th><th>Finding</th></tr></thead><tbody>
    <tr><td>{ext("https://github.com/Riham-Awol/BrandAI/actions/runs/49236481626", "BrandAI #49236481626")}</td><td>2026-12-14</td><td>Unit 193/193 · Integration 150/150 · E2E 47 passed</td><td>{label("Failed")}</td><td>Docker step: missing <code>public/</code> (BUG-06)</td></tr>
    <tr><td>{ext(D.TF_CI_RUN, "TaskFlow #49236596441")}</td><td>2026-12-14</td><td>161/165 (4 failed)</td><td>{label("Failed")}</td><td>30-byte test key; E2E and Docker skipped (BUG-03)</td></tr>
    <tr><td>{ext(GH + "/actions", "QAPortfolio: Pages deploy")}</td><td>2026-12</td><td>—</td><td>{label("Passed")}</td><td>Publishes this site on every push to main</td></tr>
  </tbody></table></div>
  <p class="small muted">The live-site Playwright scripts are not in CI: they run against production with a real test account, so they are run by hand and reviewed. Adding them to CI needs a staging environment and stored secrets.</p>
</div></section>

<section id="api" class="band"><div class="wrap">
  {head("API testing", "API tests <em>with results</em>", f"{len(API)} requests against two live back ends on 15 Dec 2026: {API_P} passed. The four failures are all BUG-01.")}
  <div class="grid g2">
    <div class="slide"><h3>How the failures isolated the cause</h3><p>Requests rejected <i>before</i> the database (400 validation, 401 missing token) answered correctly. Every request that needed the database returned 500, and <code>/api/health</code> said OK because it doesn't check the database. That points at the API's database access (suspected, not confirmed).</p></div>
    <div class="slide"><h3>Coverage</h3><table class="mini"><tbody>{''.join(f"<tr><td>{m}</td><td>{label(s) if s in ('Tested','Checked') else '<span class=\"label block\">' + s + '</span>'}</td><td class='small'>{d}</td></tr>" for m, s, d in methods)}</tbody></table></div>
  </div>
  <div class="table-wrap"><table><thead><tr><th>ID</th><th>App</th><th>Request</th><th>Check</th><th>Expected</th><th>Actual</th><th>Result</th></tr></thead><tbody>{api_rows}</tbody></table></div>
  <details class="code"><summary>Real code: request definitions (08-api-checks.py)</summary><pre>{apipy}</pre></details>
  <div class="btns"><a class="btn" href="assets/docs/API-Test-Report.pdf" target="_blank" rel="noopener">API test report (PDF)</a><a class="btn" href="assets/docs/qa-api-checks.postman_collection.json" download>Postman collection</a><a class="btn" href="assets/docs/api-tests.csv" download>CSV</a></div>
  <p class="small muted">The Postman collection was generated from the same 11 requests so they can be re-run in Postman. The results above come from the Python run.</p>
</div></section>"""
    page("automation.html", "Live-site automation and CI — Riham Awol", "Playwright scripts run on live sites, Selenium learning status, CI/CD runs and API test results.", body, "automation.html")

# ======================================================================== docs
DOCS = [
 ("Test-Plan", "Test plan", "Scope, strategy, environments, entry/exit criteria, risks, defect process and sign-off for the 15 Dec cycle.", [("PDF", "assets/docs/Test-Plan.pdf")]),
 ("RTM", "Requirements traceability matrix", f"{len(M.REQS)} derived requirements linked to test cases, execution status and defects.", [("PDF", "assets/docs/RTM.pdf"), ("Excel", "assets/docs/rtm.xlsx"), ("CSV", "assets/docs/rtm.csv")]),
 ("Test-Execution-Report", "Test execution report", "Totals, pass rate, defects found, limitations and the final assessment.", [("PDF", "assets/docs/Test-Execution-Report.pdf"), ("Excel (cases)", "assets/docs/test-cases.xlsx"), ("CSV", "assets/docs/test-cases.csv")]),
 ("Regression-Checklist", "Regression testing checklist", "Reusable checklists for authentication, users, dashboard, forms, search, payments, inventory, API and permissions.", [("PDF", "assets/docs/Regression-Checklist.pdf")]),
 ("API-Test-Report", "API test report", "Endpoints, methods, payloads, expected vs actual, auth and negative checks.", [("PDF", "assets/docs/API-Test-Report.pdf"), ("Postman", "assets/docs/qa-api-checks.postman_collection.json"), ("CSV", "assets/docs/api-tests.csv")]),
 ("Automation-Report", "Automation testing report", "Frameworks, scripts, execution summary, CI runs, failures and known limits.", [("PDF", "assets/docs/Automation-Report.pdf")]),
 ("Bug-Report", "Bug report", "Two real defect reports in full: environment, steps, expected vs actual, severity, impact, evidence, suggested fix and retest status.", [("PDF", "assets/docs/Bug-Report.pdf"), ("Excel", "assets/docs/defects.xlsx"), ("CSV", "assets/docs/defects.csv")]),
 ("Exploratory-Session-Report", "Exploratory session report", "TaskFlow “Create project” session: charter, notes, issues, evidence and recommendations.", [("PDF", "assets/docs/Exploratory-Session-Report.pdf"), ("CSV", "assets/docs/exploratory-session-taskflow.csv")]),
 ("RBAC-Test-Report", "Role-based access report", "TaskFlow permission matrix, expected vs observed for 6 roles, role change and session checks.", [("PDF", "assets/docs/RBAC-Test-Report.pdf"), ("Excel", "assets/docs/rbac-matrix.xlsx"), ("CSV", "assets/docs/rbac-matrix.csv")]),
 ("Accessibility-Checklist", "Accessibility checklist", "Results on six pages plus a reusable WCAG 2.2 AA checklist. Not a compliance audit.", [("PDF", "assets/docs/Accessibility-Checklist.pdf"), ("CSV", "assets/docs/accessibility-checklist.csv")]),
 ("Payment-QA-Report", "Payment QA report (simulated)", "Final report for the PaySim case study: scope, 12 scenarios on both builds, 5 defects, regression checklist. Simulated system, real runs.", [("PDF", "assets/docs/Payment-QA-Report.pdf"), ("Excel (cases)", "assets/docs/payment-test-cases.xlsx"), ("CSV", "assets/docs/payment-defects.csv"), ("Postman", "assets/docs/PaySim.postman_collection.json")]),
 ("QA-Templates", "QA templates", "Blank bug report, test case, exploratory session and environment record forms.", [("PDF", "assets/docs/QA-Templates.pdf"), ("Excel", "assets/docs/qa-templates.xlsx")]),
 ("Sample-Bug-Report", "Sample bug report", "Sample QA work report built from a real defect (BUG-02, BevSupply bulk pricing): all 19 report fields, with the screenshot evidence.", [("PDF", SAMPLE_BUG)]),
]
DOCS.insert(len(DOCS) - 1, DOCS.pop())  # sample bug report before the templates (templates stay last)
DOC_KIND = {"QA-Templates": ("Template", "block"), "Payment-QA-Report": ("Simulated system", "block"), "Sample-Bug-Report": ("Real defect", "pass")}

def sample_bug_report():
    """Standalone sample bug report, built only from recorded data: the BUG-02 record, test cases E-14 and E-18 in the raw
    results of the 15 Dec 2026 run, and the BevSupply pricing case study. Writes docs/Sample-Bug-Report.html (read online,
    and the source that tools/make_pdfs.js prints to assets/docs/sample-bug-report.pdf)."""
    b = next(x for x in BUGS if x["id"] == "BUG-02")
    cs = next(c for c in C.CASES if c["id"] == "pricing")
    raw = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "qa-runs/2026-12-15/results/results.json"), encoding="utf-8")) if isinstance(r, dict) and "id" in r}
    e14, e18 = raw["E-14"], raw["E-18"]
    # the boundary table repeats recorded values only; fail the build if the records ever change
    assert "47 → $23.50" in e14["actual"] and "48 → $24.00" in e14["actual"] and "$24.00" in e18["actual"], "BUG-02 source records changed"
    assert b["status"] == "New" and b["retest"].startswith("Not retested"), "BUG-02 status changed: update the retest section"
    who = "Riham Awol · Junior QA Engineer"
    kv = lambda rows: "<table class='kv'><tbody>" + "".join(f"<tr><th scope='row'>{k}</th><td>{v}</td></tr>" for k, v in rows) + "</tbody></table>"
    sec = lambda n, t, body, cls="": f"<section class='sec {cls}'><h2><span class='n'>{n:02d}</span>{t}</h2>{body}</section>"
    pre = [x.strip() for x in b["pre"].split(". ") if x.strip()]
    pre = [x if x.endswith(".") else x + "." for x in pre]
    shot1, shot2 = b["shots"]
    def crop(src, box, alt):
        x0, y0, x1, y1 = box
        W = 1366
        w = x1 - x0
        return (f"<div class='crop' style='aspect-ratio:{w}/{y1 - y0}'><img src='../assets/evidence/{src}' alt='{esc(alt)}' "
                f"style='width:{100 * W / w:.3f}%;margin-left:{-100 * x0 / w:.3f}%;margin-top:{-100 * y0 / w:.3f}%'></div>")
    body = f"""
<header class="cover">
 <div class="brandrow"><span class="who">{who}</span><span class="tag">Sample portfolio work report</span></div>
 <p class="kicker">Bug report</p>
 <h1>{esc(b['title'])}</h1>
 <div class="chips"><span class="chip id">{b['id']}</span><span class="chip sev">Severity: {b['severity']}</span><span class="chip pri">Priority: {b['priority']} · High</span>
  <span class="chip st">Status: open, not fixed</span><span class="chip rep">Reproducibility: always</span></div>
</header>
<p class="notice"><b>Independently developed and tested project.</b> BevSupply is a B2B wholesale e-commerce application I built myself.
I tested it on its live production site in my main test cycle on 15 December 2026 to demonstrate my QA skills. It is not client work,
and the report contains no credentials, personal data or confidential employer information.</p>
{sec(1, "Report details", kv([
    ("Report title", "Sample bug report: BUG-02, BevSupply bulk-tier pricing"),
    ("Project / application", "BevSupply, B2B wholesale e-commerce (my own application) · module: " + esc(b["module"])),
    ("Bug ID", b["id"]),
    ("Bug title", esc(b["title"])),
    ("Date reported", "15 December 2026"),
    ("Reported by", who),
    ("Requirement", esc(cs["requirement"])),
    ("Found during", esc(b["found"])),
]))}
{sec(2, "Test environment", kv([
    ("Testing environment", "Production (live site; no staging environment was available) · <span class='url'>https://e-commerce-frontend-eta-lac.vercel.app</span>"),
    ("Browser and device", esc(b["device"]) + " viewport · headless Chromium driven by Playwright 1.63; every result and screenshot reviewed by hand"),
    ("Operating system", "Linux"),
    ("Test account", "None: signed out (the cart works without an account)"),
]))}
{sec(3, "Preconditions", "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in pre) + "</ul>")}
{sec(4, "Steps to reproduce", "<ol class='steps'>" + "".join(f"<li>{x}</li>" for x in b["steps"]) + "</ol>")}
{sec(5, "Expected result and actual result", f"""<div class="ea"><div class="exp"><h3>Expected result</h3><p>{esc(b['expected'])}</p></div>
<div class="act"><h3>Actual result</h3><p>{esc(b['actual'])}</p></div></div>
<table class="grid"><thead><tr><th>Quantity</th><th>Tier price that should apply</th><th>Expected subtotal</th><th>Actual subtotal</th><th>Result</th></tr></thead><tbody>
<tr><td>47 units</td><td>$0.50 (6+ tier)</td><td>$23.50</td><td>$23.50 on the product page</td><td><span class="ok">As expected</span></td></tr>
<tr><td>48 units</td><td>$0.48 (48+ tier)</td><td>$23.04</td><td>$24.00 on the product page and in the cart</td><td><span class="bad">$0.96 too high</span></td></tr>
</tbody></table>
<p class="src">Values recorded in test cases E-14 (product page) and E-18 (cart) of the 15 Dec 2026 run.</p>""", "keep")}
{sec(6, "Severity, priority and impact", kv([
    ("Severity", f"<span class='pill sev'>{b['severity']}</span> {esc(b['why'].split(': ', 1)[-1][:1].upper() + b['why'].split(': ', 1)[-1][1:])}"),
    ("Priority", f"<span class='pill pri'>{b['priority']} · High</span> Fix order, set separately from severity."),
    ("User impact", esc(b["impact"]) + " " + esc(cs["impact"].split(". ")[0]) + "."),
    ("Reproducibility", esc(b["repro"]) + "."),
]), "keep")}
{sec(7, "Screenshots and evidence", f"""<p class="lede">Captured by the test script during the run and reviewed by hand. The enlarged details are crops of the same screenshots; nothing has been edited.</p>
<div class="figs">
 <figure><img src="../assets/evidence/{shot1[0]}" alt="{esc(shot1[1])}"><figcaption><b>Figure 1 · test case E-14</b> {esc(shot1[1])}.</figcaption>
  {crop(shot1[0], (695, 400, 1300, 672), "Detail: bulk pricing tiers, quantity 48 and subtotal $24.00")}<figcaption><b>Figure 1a</b> Detail of Figure 1: the 48+ tier says $0.48, the subtotal is $24.00.</figcaption></figure>
 <figure><img src="../assets/evidence/{shot2[0]}" alt="{esc(shot2[1])}"><figcaption><b>Figure 2 · test case E-18</b> {esc(shot2[1])}.</figcaption>
  {crop(shot2[0], (920, 362, 1285, 505), "Detail: order summary, subtotal for 48 items $24.00")}<figcaption><b>Figure 2a</b> Detail of Figure 2: order summary, subtotal (48 items) $24.00.</figcaption></figure>
</div>
<p class="src">Online defect record: riham-awol.github.io/QAPortfolio/defects.html#BUG-02 · Case study: riham-awol.github.io/QAPortfolio/case-studies.html#pricing ·
Test scripts and raw results: github.com/Riham-Awol/QAPortfolio/tree/main/qa-runs/2026-12-15</p>""", "evidence")}
{sec(8, "Investigation notes", f"""<ul>
<li><b>Boundary analysis:</b> {esc(cs['findings'])}</li>
<li><b>{esc(b['cause_label'])}:</b> {esc(b['cause'])}</li>
<li><b>Scope:</b> The product page and the cart show the same wrong subtotal, so the error is not limited to one screen. The 240+ tier is not applied either.</li>
</ul>""", "keep")}
{sec(9, "Suggested resolution", f"<p>{esc(b['fix'])}</p>", "keep")}
{sec(10, "Retest status", kv([
    ("Retest status", f"<span class='pill open'>Not retested</span> Status: {b['status']} (open). {esc(b['status_note'])}, so the defect has not been fixed or verified."),
    ("Planned retest", esc(cs["retest"].replace("After the fix: ", "After a fix is deployed: "))),
]), "keep")}
<p class="endnote">Sample portfolio work report by {who}. Built from a real defect recorded in my test cycle of 15 December 2026 on BevSupply, an application I developed and tested independently. Not client work.</p>"""
    css = """
@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Space+Mono:wght@400;700&display=swap');
:root{--navy:#232f4b;--wine:#8b1e2f;--ink:#1b2236;--ink2:#3d4660;--muted:#6a7189;--line:#dde2ec;--paper:#f6f7fa;--pink:#f3dfe3;--sage:#e2ece0;--blue:#e1e8f3}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:13.5px/1.55 Archivo,Arial,sans-serif;color:var(--ink);background:var(--paper)}
.docnav{position:sticky;top:0;z-index:2;display:flex;justify-content:space-between;gap:12px;padding:10px 20px;background:var(--navy)}
.docnav a{color:#fff;font-weight:700;text-decoration:none;font-size:13px;text-transform:uppercase;letter-spacing:.06em}
.sheet{max-width:860px;margin:24px auto;background:#fff;border:1px solid var(--line);box-shadow:0 14px 30px -20px rgba(27,34,54,.35);padding:0 0 28px}
.cover{background:var(--navy);color:#fff;padding:22px 30px 20px;border-bottom:5px solid var(--wine)}
.brandrow{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font:700 10.5px/1.2 'Space Mono',monospace;letter-spacing:.14em;text-transform:uppercase}
.brandrow .who{color:#f3b8c2}.brandrow .tag{border:1px solid rgba(255,255,255,.45);padding:3px 8px;border-radius:3px}
.kicker{margin:16px 0 2px;font-family:Archivo;font-weight:900;font-stretch:62%;text-transform:uppercase;font-size:40px;line-height:1;letter-spacing:.01em}
.cover h1{margin:6px 0 14px;font-size:21px;line-height:1.3;font-weight:700;max-width:640px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font:700 10.5px/1 'Space Mono',monospace;letter-spacing:.06em;text-transform:uppercase;padding:6px 9px;border-radius:3px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.35)}
.chip.id{background:#fff;color:var(--navy);border-color:#fff}.chip.sev{background:var(--wine);border-color:var(--wine)}
.notice{margin:18px 30px 4px;padding:11px 14px;border-left:4px solid var(--wine);background:var(--pink);font-size:12.5px;color:var(--ink2);border-radius:0 4px 4px 0}
.notice b{color:var(--wine)}
.sec{padding:0 30px;margin-top:18px}
.sec h2{display:flex;align-items:baseline;gap:10px;margin:0 0 9px;padding-bottom:5px;border-bottom:1.5px solid var(--navy);font-family:Archivo;font-weight:800;font-stretch:75%;text-transform:uppercase;letter-spacing:.03em;font-size:17px;color:var(--navy)}
.sec h2 .n{font:700 11px 'Space Mono',monospace;color:var(--wine);letter-spacing:.08em}
table{border-collapse:collapse;width:100%;font-size:12.5px}
.kv th{width:27%;text-align:left;vertical-align:top;background:var(--paper);color:var(--navy);font-weight:700;padding:7px 10px;border:1px solid var(--line)}
.kv td{padding:7px 10px;border:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}
.url{font-family:'Space Mono',monospace;font-size:11px}
.grid{margin-top:10px}.grid th{background:var(--navy);color:#fff;text-align:left;padding:6px 8px;font-size:11.5px}.grid td{padding:6px 8px;border:1px solid var(--line);vertical-align:top}
.ok{color:#1f7a45;font-weight:700}.bad{color:#b42318;font-weight:700}
ul,ol{margin:0;padding-left:20px}li{margin:3px 0}
ol.steps{list-style:none;padding:0;counter-reset:s}
ol.steps li{counter-increment:s;position:relative;padding:6px 10px 6px 40px;border:1px solid var(--line);border-radius:4px;margin:0 0 6px}
ol.steps li::before{content:counter(s);position:absolute;left:9px;top:5px;width:22px;height:22px;border-radius:50%;background:var(--navy);color:#fff;font:700 11px/22px 'Space Mono',monospace;text-align:center}
.ea{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ea>div{padding:10px 12px;border-radius:4px;border:1px solid var(--line)}
.ea .exp{background:var(--sage);border-left:4px solid #1f7a45}.ea .act{background:var(--pink);border-left:4px solid var(--wine)}
.ea h3{margin:0 0 4px;font:700 10.5px 'Space Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--navy)}
.ea p{margin:0;font-size:12.5px}
.src{margin:7px 0 0;font-size:11px;color:var(--muted)}
.pill{display:inline-block;margin-right:6px;font:700 10px/1 'Space Mono',monospace;letter-spacing:.06em;text-transform:uppercase;padding:4px 7px;border-radius:3px;color:#fff;background:var(--navy)}
.pill.sev{background:var(--wine)}.pill.open{background:#8a5a00}
.figs{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px}
figure{margin:0}
figure img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:3px}
figcaption{font-size:11px;color:var(--ink2);margin:5px 0 10px;line-height:1.4}figcaption b{color:var(--navy)}
.crop{position:relative;overflow:hidden;border:2px solid var(--wine);border-radius:3px;background:#fff}
.crop img{display:block;max-width:none;height:auto;border:0;border-radius:0}
.endnote{margin:22px 30px 0;padding-top:10px;border-top:1px solid var(--line);font-size:11px;color:var(--muted)}
@media (max-width:640px){.sheet{margin:0;border:0}.cover,.sec{padding-left:16px;padding-right:16px}.notice,.endnote{margin-left:16px;margin-right:16px}.ea,.figs{grid-template-columns:1fr}.kv th{width:38%}.kicker{font-size:34px}.grid{display:block;overflow-x:auto}}
.lede{margin:0 0 4px;font-size:12px}
@media screen{.pill{font-size:11px}}
@media print{body{background:#fff;font-size:12px}.sec{margin-top:14px}.cover{padding:18px 26px 16px}.sec,.notice,.endnote{padding-left:26px;padding-right:26px}.notice{margin-left:26px;margin-right:26px;padding-left:12px;padding-right:12px}.endnote{margin-left:0;margin-right:0}figcaption{margin:4px 0 7px}.endnote{display:none}.docnav{display:none}.sheet{margin:0;border:0;box-shadow:none;max-width:none;padding:0}
 .sec.keep,.ea,table,tr,figure,.notice{break-inside:avoid}.sec.evidence{break-before:page}.sec h2{break-after:avoid}}
"""
    html_doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sample Bug Report: BUG-02, BevSupply — Riham Awol</title><meta name="description" content="Sample QA bug report by Riham Awol, Junior QA Engineer: a real defect (BUG-02) from an independently developed and tested project, with steps, evidence, severity, priority and retest status.">
<link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml"><link rel="icon" href="../assets/img/favicon-32.png" sizes="32x32" type="image/png"><style>{css}</style></head><body>
<nav class="docnav" aria-label="Document"><a href="../docs.html">← QA documents</a><a href="../{SAMPLE_BUG}" download>Download PDF</a></nav>
<main class="sheet">{body}</main></body></html>"""
    write("docs/Sample-Bug-Report.html", html_doc)

def docs_page():
    cards = "".join(f"""<article class="slide doc"><div class="slide-top"><span class="label {DOC_KIND.get(k, ('Real data', 'pass'))[1]}">{DOC_KIND.get(k, ('Real data', 'pass'))[0]}</span><span>DOC {i:02d}</span></div><h3 class="deck-h">{t}</h3><p>{d}</p>
<div class="icon-links">{fmt_btn("Read online", f"docs/{k}.html", primary=True)}{''.join(fmt_btn(f, h) for f, h in fs)}</div></article>""" for i, (k, t, d, fs) in enumerate(DOCS, 1))
    body = page_head("QA documentation center", "QA documents", "Reports and work samples from the 15 Dec 2026 main cycle and follow-up session, plus blank templates. Reports marked “Real data” contain only recorded results; the template contains none. Requirements are derived from each app's UI and README because no formal specification exists.",
                     f'<div class="btns"><a class="btn primary" href="{SAMPLE_BUG}" download>Download Sample Bug Report</a></div>') + f"""
<section><div class="wrap"><div class="grid g3">{cards}</div>
<h2 class="subhead">Also available</h2><ul class="plain">
<li><a href="{SAMPLE_BUG}" download>Sample bug report (PDF)</a>: BUG-02 on BevSupply, all 19 report fields with screenshot evidence (3 pages)</li>
<li><a href="assets/docs/QA-Work-Sample-Report.pdf" target="_blank" rel="noopener">QA work sample report (PDF, 4 pages)</a>: TaskFlow and BevSupply summary</li>
<li><a href="assets/docs/defects.xlsx" download>Defect log (Excel)</a> · <a href="assets/docs/defects.csv" download>CSV</a></li>
<li><a href="{CV}" download>CV (PDF)</a> · <a href="assets/docs/Riham-Awol-QA-Profile.pdf" target="_blank" rel="noopener">One-page QA profile (PDF)</a></li></ul></div></section>"""
    page("docs.html", "QA documentation — Riham Awol", "Test plan, RTM, execution report, regression checklist, API and automation reports with PDF, Excel and CSV downloads.", body, "docs.html")

# ======================================================================== skills
def skills():
    legend = "".join(f"<span class='lvl-chip {k}'>{v}</span>" for k, v in C.LEVELS.items())
    cols = "".join(f"<div class='slide skillset'><h3>{cat}</h3><ul>{''.join(f'<li><span>{esc(n)}</span><span class=\"lvl-chip {l}\">{C.LEVELS[l]}</span></li>' for n, l in items)}</ul></div>" for cat, items in C.SKILLS.items())
    body = page_head("Skills matrix", "QA skills", "Grouped by area and rated honestly. <b>Practical experience</b> means used in the recorded work; <b>working knowledge</b> means used, but not yet shown here; <b>currently learning</b> means in progress.") + f"""
<section><div class="wrap"><p class="legend">{legend}</p><div class="skills-grid">{cols}</div></div></section>"""
    page("skills.html", "QA skills — Riham Awol", "QA skills by proficiency: fundamentals, manual testing, test design, defects, automation, API and tools.", body, "skills.html")

# ======================================================================== approach (analysis, communication, detail, knowledge)
def approach():
    rb = C.REQUIREMENT_BREAKDOWN
    analysis = "".join(f"<div class='slide'><h3>{esc(t)}</h3><p>{esc(d)}</p></div>" for t, d in C.ANALYSIS)
    comms = "".join(f"<div class='slide msg'><h3>{esc(t)}</h3><pre class='mail'>{esc(m)}</pre></div>" for t, m in C.COMMS)
    detail = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in C.DETAIL)
    know = "".join(f"<details class='kn'><summary>{esc(t)}</summary><p>{esc(d)}</p><p class='ex'><b>Example:</b> {esc(e)}</p></details>" for t, d, e in C.KNOWLEDGE)
    body = page_head("How I work", "Approach", "How I think about a testing problem, how I communicate the result, and the details I check.") + f"""
<section id="analysis"><div class="wrap">
  {head("Analytical thinking", "One requirement, <em>many tests</em>")}
  <div class="grid g2">
    <div class="slide"><h3>Requirement</h3><p class="quote">{esc(rb['req'])}</p><h3>Questions before testing</h3><ul>{''.join(f'<li>{esc(q)}</li>' for q in rb['questions'])}</ul></div>
    <div class="slide"><h3>Test conditions</h3><table class="mini"><thead><tr><th>Kind</th><th>Input</th><th>Expected</th></tr></thead><tbody>{''.join(f'<tr><td>{a}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for a, b, c in rb['rows'])}</tbody></table>
    <p class="small">Running the boundary rows found <a href="defects.html#BUG-02">BUG-02</a>.</p></div>
  </div>
  <div class="grid g3" style="margin-top:20px">{analysis}</div>
</div></section>
<section id="communication" class="band"><div class="wrap">
  {head("Communication & collaboration", "Clear, short, <em>actionable</em>")}
  <p class="small muted">{esc(C.COMMS_NOTE)}</p>
  <div class="grid g2">{comms}</div>
</div></section>
<section id="detail"><div class="wrap">
  {head("Attention to detail", "Checks that <em>matter</em>")}
  <div class="table-wrap"><table><thead><tr><th>Check</th><th>Real example</th><th>Why it matters</th></tr></thead><tbody>{detail}</tbody></table></div>
</div></section>
<section id="knowledge" class="band"><div class="wrap">
  {head("Knowledge center", "QA concepts, <em>applied</em>", "Short explanations, each tied to an example from the projects on this site.")}
  <div class="kn-list">{know}</div>
</div></section>"""
    page("approach.html", "QA approach — Riham Awol", "Analytical thinking, communication examples, attention to detail and a QA knowledge center with practical examples.", body, "approach.html")

# ======================================================================== project pages
def project_pages():
    AXP = {a["app"]: a for a in json.load(open(os.path.join(ROOT, "qa-runs/2026-12-15/results/accessibility.json"), encoding="utf-8")) if "axe" in a}
    ENVF = [("Application URL", "url"), ("Test date", "date"), ("Environment type", "type"), ("Browser and version", "browser"), ("Operating system", "os"),
            ("Screen resolution", "res"), ("Device type", "device"), ("User role", "role"), ("Test account type", "account"), ("Network", "net"), ("Dependencies and limitations", "limits")]
    TITLES = ["Overview", "Purpose", "Objectives", "Scope", "Environment", "Methodology", "Test cases", "Results", "Bugs found", "Severity & impact", "Evidence", "Limitations", "Lessons learned"]
    for p, m in zip(C.PROJECTS, PM):
        X = C.PROJECT_EXTRA[p["name"]]
        tcs = [t for t in TCS if t["project"] == p["name"]]
        bugs = [b for b in BUGS if b["project"] == p["name"]]
        doc = [d for d in M.DOCUMENTED if d["project"] == p["name"]]
        types = sorted({tag for t in tcs for tag in t["tags"]})
        ev = [(t["evidence"], f"{t['id']} — {t['scenario']} ({t['status']})", t["id"]) for t in tcs if t["evidence"]]
        if p["name"] == "Yora Beauty": ev = [("live/yora-desktop.png", "Yora Beauty — desktop", "Desktop"), ("live/yora-tablet.png", "Yora Beauty — tablet", "Tablet"), ("live/yora-mobile.png", "Yora Beauty — phone", "Phone"), ("a11y/A11Y-Yora-signin-focused.jpg", "Yora Beauty — “Sign in” link focused by keyboard: no visible focus ring", "Focus")]
        for b in bugs:
            for sp, cap in b["shots"]:
                if sp not in [e[0] for e in ev]: ev.append((sp, f"{b['id']} — {cap}", b["id"]))
        rows = "".join(f"<tr><td><a href='../test-cases.html#{t['id']}'>{t['id']}</a></td><td>{esc(t['scenario'])}</td><td>{esc(t['type'])}</td><td>{label(t['status'])}{(' ' + t['bug']) if t['bug'] else ''}</td></tr>" for t in tcs)
        results = (f"<p><b>{m['passed']}/{m['executed']}</b> UI cases passed in the main cycle on 15 Dec 2026 ({round(100 * m['passed'] / m['executed'])}%), {m['failed']} failed.</p>" if tcs else "<p>No UI test cases from the 15 Dec main cycle.</p>")
        if doc: results += "<p class='small'>Documented in the repository or CI (not executed by me in this cycle; each run listed separately, never added together):</p><ul>" + "".join(f"<li>{esc(d['suite'])}: {d['passed']}{'/' + str(d['total']) if d['total'] else ' passed'} ({d['date']}, {esc(d['source'])})</li>" for d in doc) + "</ul>"
        if p["name"] == "TaskFlow":
            results += (f"<p><b>Follow-up session (same day):</b> {RB_OK} of {len(RBAC)} role-based access checks matched the expected access; the difference is BUG-08. "
                        "A 12-probe exploratory session on “Create project” found BUG-09 and two items that need further investigation. "
                        "<a href='../qa-practice.html#rbac'>Permission matrix</a> · <a href='../qa-practice.html#exploratory'>Session report</a></p>")
        if p["name"] == "Yora Beauty":
            results += "<p><span class='label block'>Not executed</span> The 61-test Playwright suite (25 spec files) is written but has not been run with a published report, so there is no pass rate.</p>"
        if p["name"] in AXP:
            a = AXP[p["name"]]; k = a["keyboardSummary"]
            results += (f"<p><b>Basic accessibility (15 Dec, {esc(a['page'])} page):</b> axe violations: {', '.join(v['id'] + ' (' + str(v['nodes']) + ')' for v in a['axe']['violations']) or 'none'}; "
                        f"visible keyboard focus on {k['withVisibleFocus']} of {k['stopsReached']} Tab stops; {'skipped heading levels' if a['headingCheck']['skippedLevels'] else 'heading order fine'}. "
                        "Automated rules and a keyboard script only, not a WCAG audit. <a href='../qa-practice.html#accessibility'>Details</a></p>")
        if p["name"] in ("BevSupply", "CineVault"):
            results += {"BevSupply": "<p><b>DevTools:</b> the sign-in request <code>POST /api/auth/login</code> returns 500 (BUG-01, still reproducing on 15 Dec); one product image returns 404 (BUG-04). <a href='../qa-practice.html#devtools'>Details</a></p>",
                        "CineVault": "<p><b>DevTools:</b> poster requests to archive.org failed in the test browser because the test network blocks that host: classified as an environment blocker, not an app defect. <a href='../qa-practice.html#tri-archive'>Investigation</a></p>"}[p["name"]]
        results += "<h3>Key findings</h3>" + "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in p["findings"]) + "</ul>"
        sev_rows = "".join(f"<tr><td><a href='../defects.html#{b['id']}'>{b['id']}</a></td><td>{sev(b['severity'])} {b['priority']}</td><td>{esc(b['impact'])}</td><td>{esc(b['why'])}</td></tr>" for b in bugs)
        sec = lambda n, t, c: f"<section class='pp-sec' id='s{n}'><h2 class='h3'><span>{n:02d}</span>{t}</h2>{c}</section>"
        lst = lambda xs: "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in xs) + "</ul>"
        envt = "<div class='table-wrap'><table class='mini env'><tbody>" + "".join(f"<tr><th scope='row'>{a}</th><td>{esc(X['env'][k])}</td></tr>" for a, k in ENVF) + "</tbody></table></div>"
        if p["name"] == "PaySure":
            ev = [("paysure/paysure-dashboard-desktop.jpg", "PaySure — signed-in merchant dashboard, desktop (local run of the repository with a fictional test business; no real data)", "Desktop"),
                  ("paysure/paysure-landing-desktop.jpg", "PaySure — landing page, desktop (local run)", "Landing"),
                  ("paysure/paysure-mobile-dashboard.jpg", "PaySure — dashboard on a Pixel 7 viewport (local run, fictional test business)", "Phone")] + ev
        tc_link = f"<a href='../test-cases.html?project={_q(p['name'])}'>Open these test cases in the library →</a>" if tcs else ""
        body = f"""<section class="page-head"><div class="wrap"><a class="back-link" href="../projects.html">← All projects</a><p class="eyebrow"><a href="../projects.html">Projects</a> / {p['name']}</p><h1 class="ph">{p['name']}</h1>
<p class="lead">{esc(p['kind'])} · {esc(p['stack'])}</p>
<p class="indep"><b>Independent project</b> {esc(INDEPENDENT.split(": ", 1)[1])}</p>
<div class="btns">{ext(p['live'], 'Open live site') if p['live'] else ''}{(' ' + ext(p['repo'], 'GitHub repository')) if p['repo'] else ''}</div>
<div class="pp-cover"><img src="../assets/evidence/{COVER[p['name']]}"{dims("assets/evidence/" + COVER[p['name']])} alt="{esc(p['name'])} — desktop screenshot"></div></div></section>
<section class="pp"><div class="wrap pp-grid">
<aside class="pp-side"><div class="panel"><b>At a glance</b><dl class="kv">
<dt>Focus</dt><dd>{esc(X['focus'])}</dd>
<dt>Cases (15 Dec)</dt><dd>{m['executed'] or '—'}</dd><dt>Passed</dt><dd>{m['passed'] if m['executed'] else '—'}</dd><dt>Failed</dt><dd>{m['failed'] if m['executed'] else '—'}</dd>
<dt>Defects</dt><dd>{', '.join(f"<a href='../defects.html#{b['id']}'>{b['id']}</a>" for b in bugs) or 'None'}</dd><dt>Requirements</dt><dd>{len(m['reqs'])}</dd></dl></div>
<nav class="panel toc-side" aria-label="Sections">{''.join(f'<a href="#s{i}">{t}</a>' for i, t in enumerate(TITLES, 1))}</nav></aside>
<div class="pp-main">
{sec(1, "Project overview", f"<p>{esc(p['overview'])}</p><p class='small'>URL: {ext(p['live'], p['live']) if p['live'] else 'not publicly hosted'}{(' · Repository: ' + ext(p['repo'], p['repo'].replace('https://github.com/', ''))) if p['repo'] else ''}</p>")}
{sec(2, "Testing purpose", f"<p>{esc(X['purpose'])}</p><p class='small'><b>Emphasis:</b> {esc(X['focus'])}.</p>")}
{sec(3, "Testing objectives", lst(p['objectives']))}
{sec(4, "Scope", f"<p><b>In scope:</b> {esc(p['scope'])}</p><p><b>Out of scope:</b> {esc(p['out'])}</p>")}
{sec(5, "Test environment", envt + "<p class='small muted'>Passwords and tokens are never recorded; only the type of account.</p>")}
{sec(6, "Testing methodology", f"<p>{esc(p['method'])}</p>" + ('<ul class="tags">' + ''.join(f'<li>{t}</li>' for t in types) + '</ul>' if types else '') + f"<p class='small'><b>Automation:</b> {esc(p['automation'])}</p><p class='small'><b>Manual vs automated:</b> the 15 Dec cases were executed by Playwright scripts and every result was reviewed by hand; exploratory checks and the investigation of failures were manual.</p>")}
{sec(7, "Test cases", f"<p class='small'>{tc_link}</p><div class='table-wrap'><table><thead><tr><th>ID</th><th>Scenario</th><th>Type</th><th>Result</th></tr></thead><tbody>{rows}</tbody></table></div>" if rows else '<p>No UI test cases recorded in the 15 Dec main cycle.</p>')}
{sec(8, "Execution results", results)}
{sec(9, "Bugs found", ''.join(f"<p><a href='../defects.html#{b['id']}'>{b['id']}</a> {sev(b['severity'])} {b['priority']}: {esc(b['title'])} <small class='muted'>({esc(b['cycle_label'])})</small></p>" for b in bugs) or '<p>No defects reported for this project.</p>')}
{sec(10, "Severity and impact", f"<div class='table-wrap'><table><thead><tr><th>Bug</th><th>Severity / priority</th><th>User impact</th><th>Why this severity</th></tr></thead><tbody>{sev_rows}</tbody></table></div>" if sev_rows else '<p>No defects, so no severity assessment.</p>')}
{sec(11, "Evidence", ("<p class='small muted'>Screenshots from the 15 Dec 2026 runs, each reviewed by hand. Click to enlarge.</p><div class='ev-grid'>" + ''.join(tile(a, c, s, '../') for a, c, s in ev) + "</div>") if ev else '<p>No screenshots for this project; the evidence is the repository test reports listed above.</p>')}
{sec(12, "Limitations", lst(X['limitations'] + p['challenges']))}
{sec(13, "Lessons learned", f"<p>{esc(p['lessons'])}</p><h3>Recommendations</h3>" + lst(p['recs']))}
<p class="pp-end"><a class="back-link" href="../projects.html">← All projects</a></p>
</div></div></section>"""
        page(f"projects/{p['slug']}.html", f"{p['name']} — QA project report — Riham Awol", f"QA project report for {p['name']}: purpose, scope, environment, method, results, defects, evidence and limitations.", body, "projects.html")
    projects_list()

def projects_list():
    cards = []
    for p, m in zip(C.PROJECTS, PM):
        if m["executed"]:
            res = f"<span class='label {'pass' if not m['failed'] else 'fail'}'>{m['passed']}/{m['executed']} UI cases passed · 15 Dec</span>"
        elif p["name"] == "PaySure":
            res = "<span class='label block'>Documented phase reports · 2 Dec</span>"
        else:
            res = "<span class='label block'>Suite written · no published run</span>"
        bugs = [b for b in BUGS if b["project"] == p["name"]]
        cards.append(f"""<article class="slide plist"><a class="cover" href="projects/{p['slug']}.html"><img src="assets/evidence/{COVER[p['name']]}"{dims("assets/evidence/" + COVER[p['name']])} alt="{esc(p['name'])} desktop screenshot" loading="lazy"></a>
<div class="plist-body"><span class="kind">{esc(p['kind'])}</span><h2 class="deck-h"><a href="projects/{p['slug']}.html">{p['name']}</a></h2><p>{esc(p['overview'])}</p>
<p class="small">{res} {' '.join(f"<a class='bug-chip' href='defects.html#{b['id']}'>{b['id']}</a>" for b in bugs)}</p>
<div class="links"><a class="btn sm primary" href="projects/{p['slug']}.html">Project report →</a>{(' ' + ext(p['live'], 'Live')) if p['live'] else ''}{(' ' + ext(p['repo'], 'Repo')) if p['repo'] else ''}</div></div></article>""")
    cards.append(f"""<article class="slide plist"><a class="cover" href="fintech-qa.html"><img src="assets/evidence/paysim/report-v1.0-tc06.png"{dims("assets/evidence/paysim/report-v1.0-tc06.png")} alt="Playwright report for the payment simulator" loading="lazy"></a>
<div class="plist-body"><span class="kind">Case study · simulated system</span><h2 class="deck-h"><a href="fintech-qa.html">PaySim payment QA</a></h2><p>A payment API I built for practice, with planted defects, tested with Playwright, Postman/Newman and SQL. No real gateway and no real data; the runs and their results are real.</p>
<p class="small"><span class='label fail'>{S['ps_v10_passed']}/{S['ps_tests']} on v1.0</span> <span class='label pass'>{S['ps_v11_passed']}/{S['ps_tests']} on v1.1</span></p>
<div class="links"><a class="btn sm primary" href="fintech-qa.html">Case study →</a></div></div></article>""")
    def more_qa(a):
        q = a.get("qa")
        if not q:
            return ""
        rows = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in q["rows"])
        bugs = "".join(f"<li><b>{esc(i)}</b> <span class='label {'fail' if sev in ('Critical', 'High') else 'block'}'>{esc(sev)}</span> {esc(t)}</li>" for i, sev, t in q["defects"])
        ev = "<div class='ev-grid client-ev'>" + "".join(tile(f, cap, cap.split(":")[0].split(" (")[0], "") for f, cap in q["shots"]) + "</div>"
        return (f"<p class='small muted'>{esc(q['scope'])}. Run on 16 Dec 2026; no defect fixed or retested yet.</p>"
                f"<table class='mini client-res'><tbody>{rows}</tbody></table>"
                f"<p class='small'><b>Defects reported</b></p><ul class='tight small more-bugs'>{bugs}</ul>{ev}")
    more_cards = [f"""<article class="slide plist more-app" id="{a['slug']}"><a class="cover" href="{a['repo']}" target="_blank" rel="noopener"><img src="assets/evidence/{a['cover']}"{dims("assets/evidence/" + a['cover'])} alt="{esc(a['name'])}: screenshot of the repository code running locally" loading="lazy"></a>
<div class="plist-body"><span class="kind">Independent project · {esc(a['kind'])}</span><h2 class="deck-h">{esc(a['name'])}</h2><p>{esc(a['overview'])}</p>
<ul class="tight">{''.join(f'<li>{esc(f)}</li>' for f in a['features'])}</ul>
<ul class="tags">{''.join(f'<li>{esc(t)}</li>' for t in a['tech'])}</ul>
<p class="small"><span class="label {a['status'][0]}">{esc(a['status'][1])}</span>{f' <a href="{GH}/blob/main/{a["evidence"]}" target="_blank" rel="noopener">{"Test report →" if a.get("qa") else "Test output →"}</a>' if a['evidence'] else ''}</p>{more_qa(a)}
<div class="links">{ext(a['repo'], 'Repository')}{(' ' + ext(a['live'], 'Live site')) if a['live'] else ''}</div></div></article>""" for a in C.MORE_APPS]
    def client_card(c):
        img = f'<img src="assets/evidence/{c["cover"]}"{dims("assets/evidence/" + c["cover"])} alt="{esc(c["cover_alt"])}" loading="lazy">' if c["cover"] else ""
        cover = (f'<a class="cover" href="{c["live"]}" target="_blank" rel="noopener">{img}</a>' if c["live"] else f'<div class="cover">{img}</div>') if img else ""
        rows = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in c["results"])
        ev = ("<div class='ev-grid client-ev'>" + "".join(tile(f, cap, cap.split(":")[0], "") for f, cap in c["evidence"]) + "</div>") if c["evidence"] else ""
        bugs = ("<p class='small'><b>Defects reported</b></p><ul class='tight small more-bugs'>" + "".join(f"<li><b>{esc(i)}</b> <span class='label {'fail' if sev in ('Critical', 'High') else 'block'}'>{esc(sev)}</span> {esc(x)}</li>" for i, sev, x in c["defects"]) + "</ul>") if c.get("defects") else ""
        return f"""<article class="slide plist client-card" id="{c['slug']}">{cover}
<div class="plist-body"><span class="kind">Freelance client project · paid · {esc(c['kind'])}</span><h2 class="deck-h">{esc(c['name'])}</h2>
<p class="small muted">{esc(c['when'])}</p><p>{esc(c['overview'])}</p>
<table class="mini client-res"><tbody>{rows}</tbody></table>
{bugs}<ul class="tight small">{''.join(f'<li>{esc(n)}</li>' for n in c['notes'])}</ul>{ev}
<div class="links"><a href="{GH}/blob/main/{c.get('report', 'qa-runs/2026-12-16-client-projects/README.md')}" target="_blank" rel="noopener">{'Test report' if c.get('report') else 'Results summary'} ↗</a>{(' ' + ext(c['live'], 'Live site')) if c['live'] else ''}</div></div></article>"""
    body = page_head("QA projects", "Projects <em>tested</em>", f"{num(len(C.PROJECTS))} web applications I developed and tested independently to demonstrate my QA skills, plus one simulated payment case study. None of them is client work; paid client projects are listed separately below. Open any project for its full QA report.") + f"""
<section><div class="wrap"><div class="plist-grid">{''.join(cards)}</div>
<p class="more-link"><a href="test-cases.html">All test cases →</a> · <a href="defects.html">All bug reports →</a> · <a href="work.html">All testing work →</a> · <a href="#client-work">Paid client projects ↓</a></p></div></section>
<section id="client-work" class="band"><div class="wrap">
 {head("Freelance client projects", "Paid <em>client</em> work", "Four paid freelance projects. For 5C Mentorship and the matrimonial platform the results come from each project's own test records; those repositories are private, so a summary is published instead. Ancharo and AFUR Import PLC were tested on their live sites and on a local copy with test data on 16 Dec 2026. No client data, member data or credentials are shown. These numbers are kept separate from the test cycles above and are not added to the totals on this site.")}
 <div class="plist-grid client-grid">{''.join(client_card(c) for c in C.CLIENT_WORK)}</div>
</div></section>
<section id="more-apps"><div class="wrap">
 {head("Independent projects", "More applications <em>I built</em>", "Independent projects: applications I built myself, not client work. I tested the agro-processing ERP on 16 Dec 2026, on its live site and on a local copy with test data, and ran Xer Store's own test suite. These results are kept separate from the 15 Dec test cycle above and are not added to the totals on this site.")}
 <div class="plist-grid">{''.join(more_cards)}</div>
</div></section>"""
    page("projects.html", "QA projects — Riham Awol", "QA projects tested by Riham Awol: TaskFlow, BevSupply, BrandAI, CineVault, Her Solution, PaySure and Yora Beauty, plus a simulated payment case study.", body, "projects.html")

# ======================================================================== exports
def exports():
    os.makedirs(os.path.join(ROOT, "assets/docs"), exist_ok=True)
    tc_cols = [("Test Case ID", "id"), ("Project", "project"), ("Test Scenario", "scenario"), ("Requirement", "req"), ("Module", "module"), ("Testing Type", "type"),
               ("Preconditions", "pre"), ("Test Steps", "steps"), ("Test Data", "data"), ("Expected Result", "expected"), ("Actual Result", "actual"),
               ("Status", "status"), ("Priority", "priority"), ("Execution Date", "date"), ("Related Bug", "bug"), ("Evidence", "evidence")]
    bug_cols = [("Bug ID", "id"), ("Title", "title"), ("Project", "project"), ("Module", "module"), ("Severity", "severity"), ("Priority", "priority"),
                ("Status", "status"), ("Date Reported", "date"), ("Reproducibility", "repro"), ("Environment", "env"), ("Browser / Device", "device"),
                ("Preconditions", "pre"), ("Steps", "steps"), ("Expected", "expected"), ("Actual", "actual"), ("User Impact", "impact"), ("Why This Severity", "why"),
                ("Cause", "cause"), ("Cause status", "cause_label"), ("Suggested Resolution", "fix"), ("Found In", "cycle_label"), ("Found By", "found"),
                ("Related Test Cases", "related"), ("Retest Status", "retest"), ("Evidence", "shots"), ("Log", "log")]
    import re
    def flat(v):
        if isinstance(v, list): v = " | ".join(x[0] if isinstance(x, (list, tuple)) else str(x) for x in v)
        return re.sub(r"<[^>]+>", "", str(v or "")).replace("&amp;", "&")
    rtm = [dict(id=r[0], project=r[1], module=r[2], desc=r[3], tcs=", ".join(r[4]), status=rtm_status(r), bugs=", ".join(r[5]), coverage=rtm_cov(r), note=r[6]) for r in M.REQS]
    rtm_cols = [("Requirement ID", "id"), ("Project", "project"), ("Module", "module"), ("Requirement", "desc"), ("Test Case IDs", "tcs"),
                ("Execution Status", "status"), ("Related Bugs", "bugs"), ("Coverage", "coverage"), ("Note", "note")]
    api_cols = [("ID", "id"), ("Project", "project"), ("Method", "method"), ("Endpoint", "path"), ("Check", "check"), ("Expected", "expected"),
                ("Actual", "actual"), ("Response body (truncated)", "body"), ("Result", "status"), ("Date", "date"), ("Related bug", "bug")]
    sets = {"test-cases": (TCS, tc_cols), "defects": (BUGS, bug_cols), "rtm": (rtm, rtm_cols), "api-tests": (API, api_cols)}
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    for name, (rows, cols) in sets.items():
        with open(os.path.join(ROOT, f"assets/docs/{name}.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow([c for c, _ in cols]); [w.writerow([flat(r[k]) for _, k in cols]) for r in rows]
        if name in ("test-cases", "defects", "rtm"):
            wb = Workbook(); ws = wb.active; ws.title = name.replace("-", " ").title()
            ws.append([c for c, _ in cols])
            for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="232F4B"); c.alignment = Alignment(wrap_text=True, vertical="top")
            for r in rows: ws.append([flat(r[k]) for _, k in cols])
            for i, (c, _) in enumerate(cols, 1):
                ws.column_dimensions[ws.cell(1, i).column_letter].width = 14 if len(c) < 14 else 28
            for row in ws.iter_rows(min_row=2):
                for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
            info = wb.create_sheet("About")
            for line in [f"Riham Awol — QA portfolio export ({name})", "Source: qa-runs/2026-12-15/results (live production run, 15 Dec 2026)",
                         "Requirements are derived from each application's UI and README (no formal specification).", GH]:
                info.append([line])
            wb.save(os.path.join(ROOT, f"assets/docs/{name}.xlsx"))
    # Postman collection from the same API checks
    import importlib.util
    items = []
    base = {"BevSupply": D.BS_API, "TaskFlow": D.TF_URL}
    bodies = {"API-04": {"email": "qa.nobody@example.com", "password": "WrongPass123!"}, "API-05": {"email": "not-an-email"}, "API-07": {}, "API-08": {"code": "FAKECODE", "subtotal": 3}}
    for a in API:
        exp = a["expected"]
        test = (f"pm.test('{a['id']} {a['check']}', () => pm.expect(pm.response.code).to.be.within(400, 499));" if exp == "4xx"
                else f"pm.test('{a['id']} {a['check']}', () => pm.response.to.have.status({exp}));")
        req = {"method": a["method"], "header": [{"key": "Content-Type", "value": "application/json"}], "url": base[a["project"]] + a["path"]}
        if a["method"] == "POST": req["body"] = {"mode": "raw", "raw": json.dumps(bodies.get(a["id"], {}))}
        items.append({"name": f"{a['id']} · {a['project']} · {a['check']}", "request": req, "event": [{"listen": "test", "script": {"exec": [test]}}]})
    coll = {"info": {"name": "QA portfolio — API checks (15 Dec 2026)", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
                     "description": "Generated from qa-runs/2026-12-15/scripts/08-api-checks.py. Results in the portfolio come from the Python run."}, "item": items}
    write("assets/docs/qa-api-checks.postman_collection.json", json.dumps(coll, indent=1))
    return rtm

def rtm_status(r):
    st = []
    for t in r[4]:
        rec = next((x for x in TCS if x["id"] == t), None) or next((x for x in API if x["id"] == t), None)
        st.append(rec["status"])
    if not r[4]: return "Reviewed via CI log" if r[5] else "Not executed"
    return "Failed" if "Failed" in st else "Passed"
def rtm_cov(r):
    if r[4]: return "Covered"
    if r[5]: return "Covered (CI log review)"
    return "Not covered"

import docs_gen
if __name__ == "__main__":
    ST.write(ROOT); write_data(); home(); dashboard(); test_cases(); defects(); case_studies(); automation(); docs_page(); sample_bug_report(); skills(); approach(); contact(); project_pages()
    ctx = practice.build(sys.modules[__name__], ROOT)
    rtm = exports()
    docs_gen.build(ROOT, TCS, BUGS, API, rtm, PM, write)
    practice.docs(sys.modules[__name__], ROOT, ctx, docs_gen.shell, write)
    import fintech
    fintech.build(sys.modules[__name__], ROOT); fintech.report_doc(sys.modules[__name__], docs_gen.shell, write)
    print("pages built:", N, "cases,", len(BUGS), "bugs,", len(API), "api")
