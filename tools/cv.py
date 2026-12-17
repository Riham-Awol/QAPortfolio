"""ATS-friendly CV and one-page recruiter QA profile, generated from the same data as the site.

Writes job-applications/manual-qa-tester/01-cv/cv.html and profile.html; tools/make_pdfs.js renders them to
assets/docs/Riham-Awol-QA-CV.pdf (also copied next to cv.html) and assets/docs/Riham-Awol-QA-Profile.pdf.
Single column, standard headings, real text (no images or tables for content) so applicant tracking systems can parse it.
"""
import html, os
import content as C
from stats import STATS as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "job-applications/manual-qa-tester/01-cv")
SITE = "https://riham-awol.github.io/QAPortfolio/"
e = lambda s: html.escape(str(s))
NAME = "Riham Awol"
TITLE = "Junior QA Engineer | Manual Testing | SaaS Testing | API Testing | Exploratory Testing"
CONTACT = [C.EMAIL, "Addis Ababa, Ethiopia (UTC+3)", "LinkedIn: linkedin.com/in/riham-awol", "GitHub: github.com/Riham-Awol", "Portfolio: riham-awol.github.io/QAPortfolio"]
PREFS = "Based in Ethiopia and available for international remote work: QA roles, one-time testing projects, short-term freelance contracts and ongoing freelance QA assignments."

CSS = """@page{size:A4;margin:13mm 15mm}
body{font:10.2pt/1.42 Arial,Helvetica,sans-serif;color:#1d2433;margin:0}
h1{font-size:20pt;margin:0;color:#232f4b}
.title{font-size:11.5pt;color:#8b1e2f;font-weight:bold;margin:2px 0 4px}
.contact{font-size:9.3pt;color:#3d4657}
h2{font-size:10.5pt;text-transform:uppercase;letter-spacing:.06em;color:#232f4b;border-bottom:1.4px solid #8b1e2f;padding-bottom:2px;margin:12px 0 5px}
h3{font-size:10.3pt;margin:7px 0 1px}
.meta{font-size:9.2pt;color:#4f586a;margin:0 0 2px}
ul{margin:2px 0 4px;padding-left:16px}li{margin:1.3px 0}
p{margin:3px 0}
.sk p{margin:1.5px 0}
a{color:#232f4b;text-decoration:none}
"""

SKILLS = [
 ("Testing", "Manual, functional, regression, UI, exploratory and responsive testing; smoke and sanity checks; role-based access checks; basic accessibility"),
 ("Test design", "Test plans, scenarios and test cases; positive and negative cases; boundary value analysis; equivalence partitioning; requirements traceability"),
 ("Defects", "Bug reporting with steps, expected vs actual, severity, priority and evidence; reproduction and isolation; retesting"),
 ("API testing", "Postman and Newman; REST methods GET, POST, PUT, PATCH, DELETE; status codes, body assertions, authentication, invalid input, response times"),
 ("Automation", "Playwright (JavaScript): Page Object Model, fixtures, API and UI tests, HTML reports, traces; Python scripting; GitHub Actions CI"),
 ("SQL", "SELECT, filtering, sorting, JOIN, GROUP BY; duplicate, NULL and consistency checks (SQLite; PostgreSQL and MySQL as a developer)"),
 ("Tools", "Jira-style issue tracking, Git and GitHub, Chrome DevTools, VS Code"),
 ("Development", "JavaScript, React, Next.js, Node.js, HTML, CSS"),
]

def head(title):
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title><style>{CSS}</style></head><body>'

def top():
    return f'<h1>{NAME}</h1><div class="title">{TITLE}</div><div class="contact">{" · ".join(e(c) for c in CONTACT)}</div>'

def cv():
    eth, cycle, tofi, free, c5, mat, anc, afur, wetech = C.EXPERIENCE
    b = head(f"{NAME} — Junior QA Engineer CV") + top()
    b += f"""<h2>Summary</h2><p>Junior QA engineer who tests web applications and SaaS products independently: I plan the checks, design test cases, reproduce and isolate defects, and write clear bug reports with evidence, severity and priority.
I also run API checks and exploratory sessions, and automate repeated checks with Playwright. Currently doing QA work at EthSwitch.
My portfolio demonstrates practical QA experience through independently developed and tested web applications and paid freelance client projects, alongside my professional experience.
A frontend development background (Tofi Technologies) helps me understand where UI and API defects come from. {PREFS}</p>
<h2>Skills</h2><div class="sk">{''.join(f'<p><b>{k}:</b> {e(v)}</p>' for k, v in SKILLS)}</div>
<h2>Professional Experience</h2>
<h3>QA Engineer — EthSwitch</h3><p class="meta">October 2026 – present · Addis Ababa, Ethiopia</p>
<ul><li>Testing on the Shared Digital Lending project. Details of internal systems and data are confidential.</li></ul>
<h3>Software Engineering Intern — WeTech PLC (Das Homes Call Center project)</h3><p class="meta">2026</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in wetech['qa'] + wetech['dev'])}</ul>
<h3>Frontend Developer — Tofi Technologies</h3><p class="meta">September 2024 – February 2025</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in tofi['dev'])}<li>Took part in code reviews</li></ul>
<h2>Freelance Client Projects</h2>
<p class="meta">Paid client work. Results: {SITE}projects.html#client-work</p>
<h3>QA Tester — 5C Mentorship (mentorship marketplace)</h3><p class="meta">April – December 2026 (test runs 2–13 Oct) · Playwright, Selenium, Postman/Newman, k6, OWASP ZAP, GitHub Actions</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in c5['qa'][:3])}</ul>
<h3>QA Tester — Matrimonial platform (bilingual, multi-site)</h3><p class="meta">August – December 2026 (CI run 27 Nov) · Playwright, Selenium, Postman/Newman, k6, OWASP ZAP</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in mat['qa'][:2])}</ul>
<h3>Developer and QA Tester — Ancharo (bilingual fundraising website)</h3><p class="meta">November – December 2026 (tested 16 Dec) · HTML, CSS, JavaScript, Supabase, Playwright</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in anc['qa'][:1])}</ul>
<h3>Developer and QA Tester — AFUR Import PLC (shop management system)</h3><p class="meta">July – December 2026 (tested 16 Dec) · React, Node.js / Express, MongoDB, Playwright</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in afur['qa'][:1])}</ul>
<h2>Independent QA Projects</h2>
<p class="meta">Web applications I developed and tested independently to demonstrate my QA skills; not client work.</p>
<h3>QA Tester — Independent test cycle on five of my own live web applications</h3><p class="meta">December 2026 · Playwright, Python, Chrome DevTools · {SITE}work.html</p>
<ul>{''.join(f'<li>{e(q)}</li>' for q in cycle['qa'][:3])}</ul>
<h3>Payment Transaction QA case study (simulated system)</h3><p class="meta">{SITE}fintech-qa.html · PaySim is a fictional payment API I built for practice; no real payment system or data</p>
<ul><li>Designed {S['ps_scenarios']} payment scenarios (approval, decline, duplicate, reversal, timeout, retry, access, reconciliation) and automated them in Playwright ({S['ps_tests']} API and UI tests, Page Object Model, fixtures, CI) and wrote a {S['ps_requests']}-request Postman collection ({S['ps_assertions']} assertions) and {S['ps_sql_checks']} SQL checks</li>
<li>Found the {S['ps_defects']} planted defects (double charge on timeout, cross-merchant data exposure, wrong settlement total, amount rounding, idempotency race) and verified the fixes: {S['ps_v11_passed']}/{S['ps_tests']} tests pass on the fixed build</li></ul>
<h3>TaskFlow — multi-company project management (my own application)</h3><p class="meta">Next.js, PostgreSQL · {SITE}projects/taskflow.html</p>
<ul><li>Role-based access: {S['rbac_checks']} checks across 6 roles, {S['rbac_matched']} as expected; reported an error page shown to Developers on Finance (BUG-08); an exploratory session found a misleading “Required” error (BUG-09)</li></ul>
<h3>BevSupply — B2B e-commerce store (my own application)</h3><p class="meta">Next.js, Express, MySQL · {SITE}projects/bevsupply.html</p>
<ul><li>Reported a critical sign-in outage (every database-backed API call returned 500) and isolated it to the database layer; boundary testing (47 vs 48 units) showed bulk-tier prices were never charged</li></ul>
<h2>Education</h2>
<h3>BSc Computer Science — HiLCoE School of Computer Science &amp; Technology, Addis Ababa</h3><p class="meta">Graduated 16 March 2026</p>
</body></html>"""
    return b

def profile():
    b = head(f"{NAME} — One-page QA profile").replace("10.2pt/1.42", "10pt/1.4") + top()
    b += f"""<h2>Profile</h2><p>Junior QA engineer doing manual, SaaS, API, exploratory and regression testing of web applications, with Playwright automation and SQL data checks. QA at EthSwitch since October 2026; previously Frontend Developer at Tofi Technologies (Sep 2024 – Feb 2025). BSc Computer Science, HiLCoE (2026). {PREFS}</p>
<h2>Core skills</h2><div class="sk">{''.join(f'<p><b>{k}:</b> {e(v)}</p>' for k, v in SKILLS[:6])}</div>
<h2>Work you can check</h2>
<ul>
<li><b>My own live applications, independently developed and tested (15 Dec 2026):</b> {S['ui_cases']} UI test cases on {S['live_apps']} live apps ({S['ui_passed']} passed, {S['ui_failed']} failed), {S['api_checks']} API checks, {S['rbac_checks']} role-based access checks; {S['defects']} defects reported with evidence</li>
<li><b>Paid client projects:</b> 5C Mentorship (282 defects logged, 281 closed after retest; final regression 38/38) and a bilingual matrimonial platform (CI run of 27 Nov 2026: 74 Playwright tests, Newman 24/24, unit 15/15)</li>
<li><b>Payment QA case study (simulated system):</b> {S['ps_scenarios']} scenarios, {S['ps_tests']} Playwright tests, {S['ps_assertions']} Postman assertions, {S['ps_sql_checks']} SQL checks; {S['ps_defects']} planted defects found and retested</li>
<li><b>Playwright framework:</b> Page Object Model, fixtures, API + UI tests, traces, HTML reports, GitHub Actions CI</li>
<li><b>Documents:</b> test plan, RTM, execution report, regression checklist, API report, bug reports, exploratory session report</li></ul>
<h2>Example finding</h2><p><b>PAY-BUG-01 (Critical, simulated):</b> a payment that timed out still debited the payer, and a retry charged a second time. The API response looked correct; the ledger check in the Playwright test and the SQL check showed two debits.</p>
<h2>How I work</h2><ul><li>Risk first: money, sign-in and data access before cosmetics</li><li>Every result dated and linked to its evidence; what was not tested is stated</li><li>Short written updates; blockers raised the same day</li></ul>
<h2>Links</h2><p>Testing work: {SITE}work.html<br>Payment case study: {SITE}fintech-qa.html<br>GitHub: {C.GITHUB} · LinkedIn: {C.LINKEDIN}</p>
</body></html>"""
    return b

if __name__ == "__main__":
    open(os.path.join(OUT, "cv.html"), "w", encoding="utf-8").write(cv())
    open(os.path.join(OUT, "profile.html"), "w", encoding="utf-8").write(profile())
    print("cv + profile html written")
