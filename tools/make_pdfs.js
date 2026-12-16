// Renders docs/*.html to assets/docs/*.pdf with page numbers. Run after build_site.py.
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const DOCS = ['Test-Plan', 'RTM', 'Test-Execution-Report', 'Regression-Checklist', 'API-Test-Report', 'Automation-Report', 'Bug-Report', 'Exploratory-Session-Report', 'RBAC-Test-Report', 'Accessibility-Checklist', 'QA-Templates', 'Payment-QA-Report'];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const d of DOCS) {
    await p.goto('file://' + path.join(ROOT, 'docs', d + '.html'), { waitUntil: 'load' });
    await p.pdf({ path: path.join(ROOT, 'assets/docs', d + '.pdf'), format: 'A4', printBackground: true,
      landscape: d === 'RTM' || d === 'RBAC-Test-Report', margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' }, displayHeaderFooter: true,
      headerTemplate: `<div style="font:8px Arial;color:#5d6578;width:100%;padding:0 14mm;display:flex;justify-content:space-between"><span>Riham Awol · QA</span><span>${d.replace(/-/g, ' ')}</span></div>`,
      footerTemplate: '<div style="font:8px Arial;color:#5d6578;width:100%;text-align:center">Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>' });
    console.log('pdf', d);
  }
  // Standalone sample bug report (BUG-02): its own design, a footer on every page naming it a sample portfolio work report
  await p.goto('file://' + path.join(ROOT, 'docs', 'Sample-Bug-Report.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(ROOT, 'assets/docs', 'sample-bug-report.pdf'), format: 'A4', printBackground: true,
    margin: { top: '12mm', bottom: '17mm', left: '12mm', right: '12mm' }, displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="font:8px Arial,sans-serif;color:#6a7189;width:100%;margin:0 12mm;padding-top:5px;border-top:0.5px solid #dde2ec;display:flex;justify-content:space-between">'
      + '<span>Sample portfolio work report · BUG-02 · Independently developed and tested project, not client work</span>'
      + '<span>Riham Awol · Junior QA Engineer · riham-awol.github.io/QAPortfolio · Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>' });
  console.log('pdf sample-bug-report');
  // CV and one-page profile (plain, ATS-friendly; no header/footer so parsers see only the content)
  const fs = require('fs');
  const CVDIR = path.join(ROOT, 'job-applications/manual-qa-tester/01-cv');
  for (const [src, out] of [['cv.html', 'Riham-Awol-QA-CV.pdf'], ['profile.html', 'Riham-Awol-QA-Profile.pdf']]) {
    await p.goto('file://' + path.join(CVDIR, src), { waitUntil: 'load' });
    await p.pdf({ path: path.join(ROOT, 'assets/docs', out), format: 'A4', printBackground: true, preferCSSPageSize: true });
    if (out.includes('CV')) fs.copyFileSync(path.join(ROOT, 'assets/docs', out), path.join(CVDIR, out));
    console.log('pdf', out);
  }
  await b.close();
})();
