/* Contact form: validates the fields, then offers ways to send the message from the visitor's own
   e-mail (Gmail, Outlook, their e-mail app, or copy). No backend: nothing is stored by this site. */
(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var err = form.querySelector('.form-error'), panel = document.getElementById('send-panel');
  var to = form.dataset.to;
  // coming from a service or package button: preselect the topic and start the message
  var qs = new URLSearchParams(location.search), want = qs.get('service') || qs.get('package');
  var NAMES = { manual: 'manual QA testing', api: 'API testing', automation: 'Playwright automation testing' };
  if (want) {
    form.elements.subject.value = 'Freelance QA Testing Project Inquiry';
    if (!form.elements.message.value) form.elements.message.value = 'I am interested in ' + (NAMES[want] || 'the ' + want + ' package') + '.\n\nApplication:\nTesting requirements:\nExpected deadline:\nAvailable test environment:';
  }
  function fieldMsg(el) {
    if (el.validity.valueMissing) return el.closest('label').firstChild.textContent.replace('*', '').trim() + ' is required.';
    if (el.validity.typeMismatch) return 'Enter a valid e-mail address, for example name@company.com.';
    if (el.validity.tooShort) return 'The message needs at least ' + el.minLength + ' characters.';
    return '';
  }
  form.addEventListener('input', function (e) { if (e.target.checkValidity()) e.target.removeAttribute('aria-invalid'); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var msgs = [], first = null;
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name) return;
      if (el.value && el.type !== 'select-one') el.value = el.value.trim();
      if (!el.checkValidity()) { el.setAttribute('aria-invalid', 'true'); msgs.push(fieldMsg(el)); first = first || el; }
      else el.removeAttribute('aria-invalid');
    });
    if (msgs.length) { err.textContent = msgs.join(' '); err.hidden = false; first.focus(); return; }
    err.hidden = true;
    var f = form.elements, name = (f.first.value + ' ' + f.last.value).trim();
    var subject = f.subject.value + ' — from ' + name;
    var body = f.message.value + '\n\n— ' + name + (f.company.value ? ', ' + f.company.value : '') + '\n' + f.email.value;
    var S = encodeURIComponent(subject), Bd = encodeURIComponent(body), T = encodeURIComponent(to);
    document.getElementById('send-gmail').href = 'https://mail.google.com/mail/?view=cm&fs=1&to=' + T + '&su=' + S + '&body=' + Bd;
    document.getElementById('send-outlook').href = 'https://outlook.live.com/mail/0/deeplink/compose?to=' + T + '&subject=' + S + '&body=' + Bd;
    document.getElementById('send-app').href = 'mailto:' + to + '?subject=' + S + '&body=' + Bd;
    panel.dataset.text = 'To: ' + to + '\nSubject: ' + subject + '\n\n' + body;
    form.hidden = true; panel.hidden = false; panel.focus();
  });
  document.getElementById('send-copy').addEventListener('click', function () {
    var st = document.getElementById('send-status'), t = panel.dataset.text;
    function done() { st.textContent = 'Copied. Paste it into a new e-mail to ' + to + '.'; }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(done, fallback); else fallback();
    function fallback() { var ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (x) { st.textContent = 'Copy failed: select the text and copy it manually.'; } ta.remove(); }
  });
  document.getElementById('send-edit').addEventListener('click', function () { panel.hidden = true; form.hidden = false; form.elements.message.focus(); });
  // After the visitor opens a send option (Gmail, Outlook, their e-mail app) or copies the message, and then comes back
  // to this tab, clear the form and show the confirmation page, which returns to this page after a few seconds.
  // There is no backend, so the page cannot know whether the e-mail was really sent; the confirmation page says so.
  var pending = false, left = false;
  function arm() { pending = true; left = false; try { sessionStorage.setItem('qa-contact-pending', '1'); } catch (e) {} }
  ['send-gmail', 'send-outlook', 'send-app'].forEach(function (id) { document.getElementById(id).addEventListener('click', arm); });
  document.getElementById('send-copy').addEventListener('click', function () { setTimeout(function () { if (/Copied/.test(document.getElementById('send-status').textContent)) arm(); }, 50); });
  function away() { if (pending) left = true; }
  function back() {
    if (!pending || !left) return;
    pending = false; form.reset(); panel.hidden = true; form.hidden = false;
    location.href = 'message-sent.html';
  }
  window.addEventListener('blur', away);
  document.addEventListener('visibilitychange', function () { if (document.hidden) away(); else back(); });
  window.addEventListener('focus', function () { setTimeout(back, 300); });
  // coming back with the browser's Back button: start with an empty form
  window.addEventListener('pageshow', function (e) {
    var was = false; try { was = sessionStorage.getItem('qa-contact-pending') === '1'; sessionStorage.removeItem('qa-contact-pending'); } catch (x) {}
    if (e.persisted || was) { form.reset(); panel.hidden = true; form.hidden = false; err.hidden = true; }
  });
})();
