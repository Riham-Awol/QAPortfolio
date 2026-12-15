/* Contact form: validates the fields, then opens the visitor's e-mail app with the message filled in.
   No backend: nothing is sent to or stored by this site. */
(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var err = form.querySelector('.form-error');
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
    var body = f.message.value + '\n\n— ' + name + (f.company.value ? ', ' + f.company.value : '') + '\n' + f.email.value;
    location.href = 'mailto:' + form.dataset.to + '?subject=' + encodeURIComponent(f.subject.value + ' — from ' + name) + '&body=' + encodeURIComponent(body);
  });
})();
