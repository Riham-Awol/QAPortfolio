// Renders docs/*.html to assets/docs/*.pdf with page numbers. Run after build_site.py.
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const DOCS = ['Test-Plan', 'RTM', 'Test-Execution-Report', 'Regression-Checklist', 'API-Test-Report', 'Automation-Report', 'Bug-Report', 'Exploratory-Session-Report', 'RBAC-Test-Report', 'Accessibility-Checklist', 'QA-Templates'];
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
  await b.close();
})();
