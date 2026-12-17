// Mobile nav
const toggle = document.querySelector('.nav-toggle');
const nav = document.getElementById('nav');
toggle?.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  toggle.setAttribute('aria-expanded', String(open));
});
nav?.addEventListener('click', (e) => {
  if (e.target.closest('a')) { nav.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); }
});

// "QA work" drop-down: opens on hover and keyboard focus (CSS), and on click / tap
const drop = document.querySelector('.nav-drop');
const dropBtn = drop?.querySelector('.nav-drop-btn');
const setDrop = (open) => { drop.classList.toggle('open', open); dropBtn.setAttribute('aria-expanded', String(open)); };
dropBtn?.addEventListener('click', (e) => { e.stopPropagation(); setDrop(!drop.classList.contains('open')); });
drop?.addEventListener('mouseenter', () => dropBtn.setAttribute('aria-expanded', 'true'));
drop?.addEventListener('mouseleave', () => { if (!drop.classList.contains('open')) dropBtn.setAttribute('aria-expanded', 'false'); });
document.addEventListener('click', (e) => { if (drop && !drop.contains(e.target)) setDrop(false); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && drop?.classList.contains('open')) { setDrop(false); dropBtn.focus(); } });

// Highlight the current section in the nav
const links = [...document.querySelectorAll('.nav a[href*="#"]')].filter((a) => a.pathname === location.pathname);
const io = new IntersectionObserver((entries) => {
  entries.forEach((en) => {
    if (en.isIntersecting && links.length) links.forEach((a) => a.classList.toggle('active', a.hash === '#' + en.target.id));
  });
}, { rootMargin: '-45% 0px -50% 0px' });
document.querySelectorAll('main section[id]').forEach((s) => io.observe(s));

// Lightbox: any element with data-full opens the full-size image
const lb = document.getElementById('lightbox');
const lbImg = lb.querySelector('img');
const lbCap = lb.querySelector('figcaption');
const lbClose = lb.querySelector('.close');
let lastFocus = null;
function openLightbox(src, caption) {
  lastFocus = document.activeElement;
  lbImg.src = src; lbImg.alt = caption; lbCap.textContent = caption;
  lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false');
  lbClose.focus();
}
function closeLightbox() {
  lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); lbImg.src = '';
  lastFocus?.focus();
}
document.addEventListener('click', (e) => {
  const t = e.target.closest('[data-full]');
  if (t) { e.preventDefault(); openLightbox(t.dataset.full, t.dataset.caption || t.querySelector('img')?.alt || ''); }
});
lbClose.addEventListener('click', closeLightbox);
lb.addEventListener('click', (e) => { if (e.target === lb) closeLightbox(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && lb.classList.contains('open')) closeLightbox(); });

// Filters: evidence gallery (data-filter) and test-case table (data-tc)
document.querySelectorAll('.filters').forEach((group) => {
  const btns = group.querySelectorAll('button');
  btns.forEach((b) => b.addEventListener('click', () => {
    btns.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    if (b.dataset.filter) {
      const f = b.dataset.filter;
      document.querySelectorAll('.gallery .shot').forEach((s) => {
        s.hidden = !(f === 'all' || s.dataset.cat === f || s.dataset.cat.split(' ').includes(f));
      });
    } else if (b.dataset.tc) {
      const f = b.dataset.tc;
      document.querySelectorAll('.tc-table tbody tr').forEach((r) => {
        r.hidden = !(f === 'all' || r.dataset.app === f);
      });
    }
  }));
});

/* Hero fit: scale the hero content (CSS var --k) so it fills one screen without spilling below it */
(function () {
  var hero = document.querySelector('.hero'), frame = hero && hero.querySelector('.hero-frame');
  if (!frame) return;
  var inner = frame.querySelector('.hero-grid'), quick = frame.querySelector('.quick');
  function fits() {
    var need = inner.offsetHeight + (quick ? quick.offsetHeight + parseFloat(getComputedStyle(quick).marginTop) : 0);
    var cs = getComputedStyle(frame);
    var room = frame.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    return need <= room && frame.scrollWidth <= frame.clientWidth + 1;
  }
  function fit() {
    if (!matchMedia('(min-width:901px)').matches) { hero.style.removeProperty('--k'); return; }
    var lo = 0.6, hi = 2.4;
    for (var i = 0; i < 14; i++) { var mid = (lo + hi) / 2; hero.style.setProperty('--k', mid); if (fits()) lo = mid; else hi = mid; }
    hero.style.setProperty('--k', lo);
  }
  var t; addEventListener('resize', function () { clearTimeout(t); t = setTimeout(fit, 80); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  fit();
})();
