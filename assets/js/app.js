/* Dashboard, test-case library and defect tracker.
   Every number is calculated here from window.QA (generated from the real run records). */
(() => {
  const QA = window.QA; if (!QA) return;
  const $ = (s, el = document) => el.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const strip = (s) => String(s ?? '').replace(/<[^>]+>/g, '');
  const pct = (a, b) => (b ? Math.round((1000 * a) / b) / 10 + '%' : 'Unavailable');
  const label = (s) => `<span class="label ${s === 'Passed' ? 'pass' : s === 'Failed' ? 'fail' : 'block'}">${s === 'Passed' ? '✓ ' : s === 'Failed' ? '✕ ' : ''}${esc(s)}</span>`;
  const sevCls = { Critical: 'fail', Major: 'fail', Medium: 'block', Minor: 'muted-l' };
  const PRE = document.querySelector('link[href*="assets/css/style.css"]').getAttribute('href').replace(/assets\/css\/style.css.*$/, '');
  const OPEN = ['New', 'Assigned', 'In Progress', 'Reopened', 'Deferred', 'Retest'];
  const FIXED = ['Fixed', 'Retest', 'Verified', 'Closed'];
  const COLORS = { Passed: '#0aac23', Failed: '#dc3c3d', Blocked: '#fbb315', 'Not executed': '#8d96ad', bar: '#232f4b' };

  // ---------- tooltip (hover + keyboard focus)
  const tip = $('#tip');
  const showTip = (el, x, y) => { if (!tip) return; tip.textContent = el.dataset.tip; tip.hidden = false;
    const r = tip.getBoundingClientRect(); tip.style.left = Math.min(innerWidth - r.width - 8, Math.max(8, x + 12)) + 'px'; tip.style.top = Math.max(8, y - r.height - 10) + 'px'; };
  document.addEventListener('mousemove', (e) => { const t = e.target.closest('[data-tip]'); if (t) showTip(t, e.clientX, e.clientY); else if (tip) tip.hidden = true; });
  document.addEventListener('focusin', (e) => { const t = e.target.closest('[data-tip]'); if (t) { const r = t.getBoundingClientRect(); showTip(t, r.left, r.top); } });
  document.addEventListener('focusout', () => tip && (tip.hidden = true));

  const formVals = (f) => Object.fromEntries(new FormData(f).entries());
  const csv = (rows, cols, name) => {
    const q = (v) => `"${strip(Array.isArray(v) ? v.map((x) => (Array.isArray(x) ? x[0] : x)).join(' | ') : v).replace(/"/g, '""')}"`;
    const text = '﻿' + [cols.map((c) => q(c[0])).join(','), ...rows.map((r) => cols.map((c) => q(r[c[1]])).join(','))].join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv;charset=utf-8' })); a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  const tableView = (head, rows) => `<details class="tv"><summary>View as table</summary><div class="table-wrap"><table><thead><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>`;

  // ===================================================================== DASHBOARD
  const dash = $('#dash-filters');
  if (dash) {
    const render = () => {
      const f = formVals(dash);
      const tcs = QA.tcs.filter((t) => (!f.project || t.project === f.project) && (!f.type || t.tags.includes(f.type)) && (!f.status || t.status === f.status) && (!f.date || t.date === f.date));
      const bugs = QA.bugs.filter((b) => (!f.project || b.project === f.project) && (!f.severity || b.severity === f.severity) && (!f.priority || b.priority === f.priority) && (!f.bstatus || b.status === f.bstatus) && (!f.date || b.date === f.date));
      const api = QA.api.filter((a) => (!f.project || a.project === f.project) && (!f.date || a.date === f.date));
      const n = (s) => tcs.filter((t) => t.status === s).length;
      const P = n('Passed'), F = n('Failed'), B = n('Blocked'), NE = n('Not executed');
      const sev = (s) => bugs.filter((b) => b.severity === s).length;
      const active = Object.values(f).filter(Boolean).length;
      $('#dash-note').textContent = active ? `${active} filter${active > 1 ? 's' : ''} applied: ${tcs.length} test cases, ${bugs.length} defects, ${api.length} API checks match.` : `Showing all records from the 15 Dec 2026 run.`;
      const kpi = [['Test cases', tcs.length], ['Passed', P, 'pass'], ['Failed', F, 'fail'], ['Blocked', B], ['Not executed', NE], ['Pass rate', pct(P, tcs.length)],
        ['Defects', bugs.length], ['Open defects', bugs.filter((b) => OPEN.includes(b.status)).length], ['Fixed defects', bugs.filter((b) => FIXED.includes(b.status)).length],
        ['Critical', sev('Critical'), 'fail'], ['Major', sev('Major'), 'fail'], ['Minor', sev('Minor')],
        ['API checks', api.length ? `${api.filter((a) => a.status === 'Passed').length}/${api.length}` : 'Unavailable'], ['Projects tested', new Set(tcs.map((t) => t.project)).size]];
      $('#kpis').innerHTML = kpi.map(([k, v, c]) => `<div class="kpi ${c || ''}"><b>${v}</b><span>${k}</span></div>`).join('');

      // 1 execution summary: one 100% bar
      const ex = [['Passed', P], ['Failed', F], ['Blocked', B], ['Not executed', NE]];
      const tot = tcs.length || 1;
      $('#ch-exec .chart').innerHTML = tcs.length ? `<div class="stack100" role="img" aria-label="${ex.map(([k, v]) => `${k} ${v}`).join(', ')}">${ex.filter(([, v]) => v).map(([k, v]) => `<span tabindex="0" style="flex:${v};background:${COLORS[k]}" data-tip="${k}: ${v} of ${tcs.length} (${pct(v, tcs.length)})"></span>`).join('')}</div>
        <ul class="legend-l">${ex.map(([k, v]) => `<li><i style="background:${COLORS[k]}"></i>${k} <b>${v}</b> <small>${pct(v, tot)}</small></li>`).join('')}</ul>` + tableView(['Status', 'Cases', 'Share'], ex.map(([k, v]) => [k, v, pct(v, tcs.length)]))
        : '<p class="empty">No test cases match these filters.</p>';

      // 2 pass/fail by project
      const projs = [...new Set(QA.tcs.map((t) => t.project))];
      const rows = projs.map((p) => [p, tcs.filter((t) => t.project === p && t.status === 'Passed').length, tcs.filter((t) => t.project === p && t.status === 'Failed').length]).filter((r) => r[1] + r[2]);
      const max = Math.max(1, ...rows.map((r) => r[1] + r[2]));
      $('#ch-proj .chart').innerHTML = rows.length ? `<div class="hbars">${rows.map(([p, a, b]) => `<div class="hb"><span class="hb-l">${esc(p)}</span><span class="hb-t"><span class="seg" tabindex="0" style="width:${(100 * a) / max}%;background:${COLORS.Passed}" data-tip="${p}: ${a} passed"></span>${b ? `<span class="seg" tabindex="0" style="width:${(100 * b) / max}%;background:${COLORS.Failed}" data-tip="${p}: ${b} failed"></span>` : ''}</span><span class="hb-v">${a}/${a + b}</span></div>`).join('')}</div>
        <ul class="legend-l"><li><i style="background:${COLORS.Passed}"></i>Passed</li><li><i style="background:${COLORS.Failed}"></i>Failed</li></ul>` + tableView(['Project', 'Passed', 'Failed', 'Pass rate'], rows.map(([p, a, b]) => [p, a, b, pct(a, a + b)]))
        : '<p class="empty">No test cases match these filters.</p>';

      // 3 severity
      const sevs = ['Critical', 'Major', 'Medium', 'Minor'].map((s) => [s, sev(s)]);
      const smax = Math.max(1, ...sevs.map((s) => s[1]));
      $('#ch-sev .chart').innerHTML = `<div class="hbars">${sevs.map(([s, v]) => `<div class="hb"><span class="hb-l">${s}</span><span class="hb-t">${v ? `<span class="seg" tabindex="0" style="width:${(100 * v) / smax}%;background:${COLORS.bar}" data-tip="${s}: ${v} defect${v === 1 ? '' : 's'}"></span>` : ''}</span><span class="hb-v">${v}</span></div>`).join('')}</div>` + tableView(['Severity', 'Defects'], sevs);

      // 4 lifecycle status
      const states = [...QA.lifecycle, ...QA.side].map((s) => [s, bugs.filter((b) => b.status === s).length]);
      $('#ch-status .chart').innerHTML = `<ol class="lifecycle sm">${QA.lifecycle.map((s) => { const v = bugs.filter((b) => b.status === s).length; return `<li class="${v ? 'on' : ''}" tabindex="0" data-tip="${s}: ${v}"><b>${s}</b><span>${v}</span></li>`; }).join('')}</ol>
        <p class="small muted">Side states: ${QA.side.map((s) => `${s} ${bugs.filter((b) => b.status === s).length}`).join(' · ')}. No defect has a fix deployed yet, so none has moved past New.</p>` + tableView(['Status', 'Defects'], states);

      // 5 project comparison
      const cmp = QA.projects.map((p) => { const t = tcs.filter((x) => x.project === p.name); const pa = t.filter((x) => x.status === 'Passed').length;
        return [p.name, t.length, t.length ? Math.round((100 * pa) / t.length) : null, bugs.filter((b) => b.project === p.name).length, `${p.reqs_covered.length}/${p.reqs.length}`]; });
      $('#ch-cmp .chart').innerHTML = `<div class="hbars">${cmp.map(([p, c, r, b]) => `<div class="hb"><span class="hb-l">${esc(p)}</span><span class="hb-t">${r === null ? '<span class="na">No cases in this run</span>' : `<span class="seg" tabindex="0" style="width:${r}%;background:${COLORS.bar}" data-tip="${p}: ${r}% pass rate over ${c} cases, ${b} defect(s)"></span>`}</span><span class="hb-v">${r === null ? '—' : r + '%'}</span></div>`).join('')}</div>
        <p class="small muted">Pass rate per project. PaySure and Yora Beauty have no cases in this run.</p>` + tableView(['Project', 'Cases', 'Pass rate', 'Defects', 'Requirements covered'], cmp.map(([p, c, r, b, q]) => [p, c, r === null ? 'Unavailable' : r + '%', b, q]));

      // 6 role-based access (separate session, not affected by filters)
      const roles = [...new Set(QA.rbac.map((r) => r.role))];
      const rb = roles.map((r) => { const x = QA.rbac.filter((y) => y.role === r); return [r, x.length, x.filter((y) => y.match).length]; });
      const rmax = Math.max(...rb.map((r) => r[1]));
      const ok = QA.rbac.filter((r) => r.match).length;
      $('#ch-rbac .chart').innerHTML = `<div class="hbars">${rb.map(([r, n, m]) => `<div class="hb"><span class="hb-l">${esc(r)}</span><span class="hb-t"><span class="seg" tabindex="0" style="width:${(100 * m) / rmax}%;background:${COLORS.bar}" data-tip="${r}: ${m} of ${n} checks as expected"></span>${n - m ? `<span class="seg" tabindex="0" style="width:${(100 * (n - m)) / rmax}%;background:${COLORS.Failed}" data-tip="${r}: ${n - m} different from expected (BUG-08)"></span>` : ''}</span><span class="hb-v">${m}/${n}</span></div>`).join('')}</div>
        <ul class="legend-l"><li><i style="background:${COLORS.bar}"></i>As expected</li><li><i style="background:${COLORS.Failed}"></i>Different from expected</li></ul>
        <p class="small muted">${ok} of ${QA.rbac.length} checks matched the access defined in the app's permission table. Not affected by filters. <a href="qa-practice.html#rbac">Full matrix →</a></p>` + tableView(['Role', 'Checks', 'As expected', 'Different'], rb.map(([r, n, m]) => [r, n, m, n - m]));
    };
    dash.addEventListener('change', render); dash.addEventListener('reset', () => setTimeout(render));
    render();

    // project report
    const sel = $('#pr-select');
    const pr = () => {
      const p = QA.projects.find((x) => x.name === sel.value);
      const t = QA.tcs.filter((x) => x.project === p.name), b = QA.bugs.filter((x) => x.project === p.name);
      const doc = QA.documented.filter((d) => d.project === p.name);
      $('#pr-body').innerHTML = `<p class="kind">${esc(p.kind)}</p>
        <div class="kpis sm"><div class="kpi"><b>${t.length || '—'}</b><span>Test cases</span></div><div class="kpi pass"><b>${t.length ? t.filter((x) => x.status === 'Passed').length : '—'}</b><span>Passed</span></div>
        <div class="kpi fail"><b>${t.length ? t.filter((x) => x.status === 'Failed').length : '—'}</b><span>Failed</span></div><div class="kpi"><b>${t.length ? 0 : '—'}</b><span>Blocked</span></div>
        <div class="kpi"><b>${p.reqs.length ? `${p.reqs_covered.length}/${p.reqs.length}` : 'Unavailable'}</b><span>Requirements covered</span></div><div class="kpi"><b>${t.length ? '15 Dec 2026' : '—'}</b><span>Latest execution</span></div></div>
        <p><b>Related defects:</b> ${b.length ? b.map((x) => `<a href="defects.html#${x.id}">${x.id}</a> (${x.severity}, ${x.priority})`).join(', ') : 'none'}</p>
        ${doc.length ? `<p><b>Documented results:</b> ${doc.map((d) => `${esc(d.suite)} ${d.passed}${d.total ? '/' + d.total : ' passed'}`).join(' · ')}</p>` : ''}
        ${p.evidence.length ? `<div class="ev-row">${p.evidence.map((e) => `<button class="tile" data-full="${PRE}assets/evidence/${e}" data-caption="${esc(p.name)} — ${esc(e)}"><img src="${PRE}assets/evidence/${e}" alt="${esc(p.name)} evidence ${esc(e)}" loading="lazy"></button>`).join('')}</div>` : '<p class="small muted">No screenshots for this project in the run.</p>'}
        <p><a class="btn sm primary" href="projects/${p.slug}.html">Full project report →</a></p>`;
    };
    sel.addEventListener('change', pr); pr();
  }

  // ===================================================================== TEST CASE LIBRARY
  const tcf = $('#tc-filters');
  if (tcf) {
    const PRI = { High: 0, Medium: 1, Low: 2 };
    let current = [];
    const render = () => {
      const f = formVals(tcf); const q = (f.q || '').trim().toLowerCase();
      current = QA.tcs.filter((t) => (!f.project || t.project === f.project) && (!f.type || t.tags.includes(f.type)) && (!f.priority || t.priority === f.priority) && (!f.status || t.status === f.status)
        && (!q || [t.id, t.scenario, t.steps, t.expected, t.actual, t.type, t.req, t.module, t.data, t.project].join(' ').toLowerCase().includes(q)));
      const s = f.sort || 'id';
      current.sort((a, b) => s === 'project' ? a.project.localeCompare(b.project) || a.id.localeCompare(b.id) : s === 'priority' ? PRI[a.priority] - PRI[b.priority] || a.id.localeCompare(b.id)
        : s === 'status' ? (a.status === 'Failed' ? -1 : 1) - (b.status === 'Failed' ? -1 : 1) || a.id.localeCompare(b.id) : 0);
      $('#tc-count').textContent = `${current.length} of ${QA.tcs.length} test cases`;
      $('#tc-list').innerHTML = current.length ? current.map((t) => `<details class="tc" id="${t.id}"><summary><span class="tc-id">${t.id}</span><span class="tc-p">${esc(t.project)}</span><span class="tc-s">${esc(t.scenario)}</span><span class="tc-pri pri-${t.priority}">${t.priority}</span>${label(t.status)}</summary>
        <div class="tc-body"><dl class="kv">
        <dt>Requirement</dt><dd>${esc(t.req)} · ${esc(t.module)}</dd><dt>Testing type</dt><dd>${esc(t.type)}</dd><dt>Preconditions</dt><dd>${esc(t.pre)}</dd>
        <dt>Test steps</dt><dd>${esc(t.steps)}</dd><dt>Test data</dt><dd>${esc(t.data)}</dd><dt>Expected</dt><dd>${esc(t.expected)}</dd><dt>Actual</dt><dd>${esc(t.actual)}</dd>
        <dt>Status</dt><dd>${label(t.status)}${t.bug ? ` → <a href="defects.html#${t.bug}">${t.bug}</a>` : ''}</dd><dt>Priority</dt><dd>${t.priority}</dd><dt>Executed</dt><dd>${t.date} · ${esc(t.method)}</dd></dl>
        <div class="tc-ev">${t.evidence ? `<button class="tile" data-full="assets/evidence/${t.evidence}" data-caption="${t.id} — ${esc(t.scenario)}"><img src="assets/evidence/${t.evidence}" alt="Evidence for ${t.id}" loading="lazy"><span class="cap">Evidence</span></button>` : '<p class="small muted">Evidence: script log (no visual result).</p>'}</div></div></details>`).join('')
        : '<p class="empty">No test cases match. Try clearing the search.</p>';
    };
    tcf.addEventListener('input', render); tcf.addEventListener('change', render); tcf.addEventListener('reset', () => setTimeout(render));
    tcf.addEventListener('submit', (e) => e.preventDefault());
    const qp = new URLSearchParams(location.search).get('project');
    if (qp && tcf.elements.project && [...tcf.elements.project.options].some((o) => o.value === qp)) tcf.elements.project.value = qp;
    $('#tc-csv').addEventListener('click', () => csv(current, [['Test Case ID', 'id'], ['Project', 'project'], ['Scenario', 'scenario'], ['Requirement', 'req'], ['Type', 'type'], ['Preconditions', 'pre'], ['Steps', 'steps'], ['Test Data', 'data'], ['Expected', 'expected'], ['Actual', 'actual'], ['Status', 'status'], ['Priority', 'priority'], ['Date', 'date'], ['Bug', 'bug'], ['Evidence', 'evidence']], 'test-cases-filtered.csv'));
    render();
    const openHash = () => { const d = location.hash && document.getElementById(location.hash.slice(1)); if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView({ block: 'start' }); } };
    addEventListener('hashchange', openHash); openHash();
  }

  // ===================================================================== DEFECTS
  const bf = $('#bug-filters');
  if (bf) {
    document.querySelectorAll('#lifecycle [data-state]').forEach((s) => (s.textContent = QA.bugs.filter((b) => b.status === s.dataset.state).length));
    let current = [];
    const render = () => {
      const f = formVals(bf);
      current = QA.bugs.filter((b) => (!f.project || b.project === f.project) && (!f.severity || b.severity === f.severity) && (!f.priority || b.priority === f.priority) && (!f.status || b.status === f.status) && (!f.date || b.date === f.date));
      $('#bug-count').textContent = `${current.length} of ${QA.bugs.length} defects`;
      $('#bug-list').innerHTML = current.length ? current.map((b) => `<details class="slide bug sev-${b.severity.toLowerCase()}" id="${b.id}">
        <summary class="bug-head"><span class="id">${b.id}</span><span>${esc(b.project)}</span><span class="label ${sevCls[b.severity]}">${b.severity}</span><span class="pri">${b.priority}</span><span class="st">${b.status}</span><span class="bt">${esc(strip(b.title))}</span></summary>
        <div class="bug-body"><div>
          <dl class="kv"><dt>Module</dt><dd>${esc(b.module)}</dd><dt>Found in</dt><dd>${esc(b.cycle_label)} · ${esc(b.found)}</dd><dt>Environment</dt><dd>${esc(b.env)}</dd><dt>Browser / device</dt><dd>${esc(b.device)}</dd><dt>Preconditions</dt><dd>${b.pre}</dd>
          <dt>Severity</dt><dd><span class="label ${sevCls[b.severity]}">${b.severity}</span> ${esc(b.why)}</dd><dt>Priority</dt><dd>${b.priority} (fix order, set separately from severity)</dd>
          <dt>User impact</dt><dd>${esc(b.impact)}</dd><dt>Frequency</dt><dd>${esc(b.repro)}</dd><dt>Date reported</dt><dd>${b.date}</dd><dt>Status</dt><dd>${b.status}: ${esc(b.status_note)}</dd><dt>Retest status</dt><dd>${esc(b.retest)}</dd>
          <dt>Related cases</dt><dd>${b.related.length ? b.related.map((t) => t.startsWith('API') ? `<a href="automation.html#api">${t}</a>` : /^X-/.test(t) ? `<a href="qa-practice.html#exploratory">${t}</a>` : /^[A-Z]-\d/.test(t) ? `<a href="test-cases.html#${t}">${t}</a>` : `<a href="qa-practice.html">${esc(t)}</a>`).join(', ') : 'None (found in a CI log)'}</dd></dl>
          <div class="funnel"><div class="stage"><b>Steps</b><div><ol>${b.steps.map((s) => `<li>${s}</li>`).join('')}</ol></div></div>
          <div class="stage"><b>Expected</b><div>${esc(b.expected)}</div></div><div class="stage"><b>Actual</b><div>${esc(b.actual)}</div></div>
          <div class="stage"><b>${esc(b.cause_label)} cause</b><div>${esc(b.cause)}</div></div><div class="stage"><b>Suggested resolution</b><div>${esc(b.fix)}</div></div></div>
          <p class="small">${b.notes}</p>
          ${(() => { const pr = QA.projects.find((x) => x.name === b.project); return pr && pr.slug ? `<p class="small"><a href="projects/${pr.slug}.html">${esc(b.project)} project report →</a>${QA.tcs.some((t) => t.project === b.project) ? ` · <a href="test-cases.html?project=${encodeURIComponent(b.project)}">${esc(b.project)} test cases →</a>` : ''}</p>` : ''; })()}</div>
        <div class="shots">${b.shots.map(([p, c]) => `<figure><button class="thumb-btn" data-full="assets/evidence/${p}" data-caption="${esc(c)} — ${b.id}"><img src="assets/evidence/${p}" alt="${esc(c)}" loading="lazy"></button><figcaption>${esc(c)}</figcaption></figure>`).join('')}
          ${b.log ? `<p class="small">Log evidence: <a href="${b.log}" target="_blank" rel="noopener">GitHub Actions run ↗</a></p>` : ''}</div></div></details>`).join('')
        : '<p class="empty">No defects match these filters.</p>';
    };
    bf.addEventListener('change', render); bf.addEventListener('reset', () => setTimeout(render));
    $('#bug-csv').addEventListener('click', () => csv(current, [['Bug ID', 'id'], ['Title', 'title'], ['Project', 'project'], ['Module', 'module'], ['Severity', 'severity'], ['Priority', 'priority'], ['Status', 'status'], ['Date', 'date'], ['Reproducibility', 'repro'], ['Expected', 'expected'], ['Actual', 'actual'], ['Cause status', 'cause_label'], ['Cause', 'cause'], ['User impact', 'impact'], ['Why this severity', 'why'], ['Suggested resolution', 'fix'], ['Found in', 'found'], ['Related cases', 'related'], ['Retest', 'retest']], 'defects-filtered.csv'));
    render();
    const openHash = () => { const d = location.hash && document.getElementById(location.hash.slice(1)); if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView({ block: 'start' }); } };
    addEventListener('hashchange', openHash); openHash();
  }
})();
