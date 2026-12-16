/* "Message sent" page: count down, then go back to the contact page (the form there starts empty). */
(function () {
  var el = document.getElementById('sent-sec'); if (!el) return;
  var n = parseInt(el.textContent, 10) || 8;
  try { sessionStorage.removeItem('qa-contact-pending'); } catch (e) {}
  var t = setInterval(function () { n -= 1; el.textContent = Math.max(n, 0); if (n <= 0) { clearInterval(t); location.replace('contact.html'); } }, 1000);
})();
