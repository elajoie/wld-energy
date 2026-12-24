(function () {
  // Menu
  var nav = document.getElementById('nav'), burger = document.querySelector('.burger');
  burger.addEventListener('click', function () {
    burger.setAttribute('aria-expanded', nav.classList.toggle('open'));
  });
  function closeAll(except) {
    nav.querySelectorAll('li.open').forEach(function (li) {
      if (li !== except) { li.classList.remove('open'); li.querySelector('.sub').setAttribute('aria-expanded', 'false'); }
    });
  }
  nav.querySelectorAll('.sub').forEach(function (b) {
    b.addEventListener('click', function () {
      var li = b.parentNode; closeAll(li);
      b.setAttribute('aria-expanded', li.classList.toggle('open'));
    });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(); });
  document.addEventListener('click', function (e) { if (!nav.contains(e.target)) closeAll(); });

  // Dated notice, e.g. company holidays
  var n = document.querySelector('.notice');
  if (n) {
    var d = new Date(), t = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    n.hidden = !(t >= n.dataset.from && t <= n.dataset.until);
  }

  // Forms: post to an endpoint if configured, otherwise prepare an e-mail
  document.querySelectorAll('form.form').forEach(function (f) {
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var status = f.querySelector('.status');
      if (f.dataset.mode === 'post') {
        status.textContent = 'Wird gesendet …';
        fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } }).then(function (r) {
          if (!r.ok) throw new Error(r.status);
          f.reset(); status.textContent = 'Vielen Dank, Ihre Nachricht ist angekommen.';
        }).catch(function () { status.textContent = 'Das hat nicht geklappt. Bitte rufen Sie uns an oder schreiben Sie an ' + f.dataset.email + '.'; });
        return;
      }
      var vals = {}, lines = [];
      new FormData(f).forEach(function (v, k) { if (String(v).trim()) vals[k] = vals[k] ? vals[k] + ', ' + v : v; });
      Object.keys(vals).forEach(function (k) { lines.push(k + ': ' + vals[k]); });
      location.href = 'mailto:' + f.dataset.email + '?subject=' + encodeURIComponent(f.dataset.subject + ' über die Website') + '&body=' + encodeURIComponent(lines.join('\r\n'));
      status.textContent = 'Ihr E-Mail-Programm wird geöffnet. Bitte senden Sie die Nachricht dort ab.';
    });
  });
})();
