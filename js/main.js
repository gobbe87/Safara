/* Safarà Cocktail Bar — script unico, nessuna dipendenza */
(function () {
  'use strict';

  var WHATSAPP = '393356435890';
  var INSTAGRAM = 'https://www.instagram.com/safara_cocktail_bar/';
  var MAP_QUERY = 'Safarà Cafè, Strada Nuova 30/C, 27100 Pavia'; // nome della scheda Google del locale
  // Orari: [apertura, chiusura] in minuti dalla mezzanotte del giorno di apertura.
  // Indice 0 = domenica. La chiusura oltre 1440 cade nel giorno successivo.
  var HOURS = [
    [1080, 1500], // dom 18:00 — 01:00
    [1080, 1500], // lun
    [1080, 1500], // mar
    [1080, 1500], // mer
    [1080, 1500], // gio
    [1080, 1620], // ven 18:00 — 03:00
    [1080, 1620]  // sab
  ];

  var doc = document;
  var EN = doc.documentElement.lang === 'en';
  // Testi usati dallo script, in italiano e in inglese (pagina /en/)
  var T = EN ? {
    openUntil: 'Open now · until ', closedUntil: 'Closed now · opens at ',
    navOpen: 'Open the navigation menu', navClose: 'Close the navigation menu',
    errName: 'Please enter your name.', errDay: 'Please choose a date.', errPast: 'The date you chose has already passed.',
    errTime: 'Please choose a time.', errGuests: 'Please tell us how many you are.',
    dateLocale: 'en-GB', at: ' at ',
    msgHello: 'Hi Safarà! I’d like to book.', msgName: 'Name', msgWhen: 'When', msgGuests: 'Guests', msgOccasion: 'Occasion', msgNotes: 'Notes',
    shareTitle: 'Safarà Cocktail Bar — Pavia', shareText: 'See you at Safarà? Strada Nuova 30/C, Pavia.',
    copied: 'Link copied!', copyPrompt: 'Copy the link:',
    igLink: 'See @safara_cocktail_bar on Instagram', igError: 'The posts could not be loaded: open the profile on Instagram',
    mapTitle: 'Map: Safarà Cocktail Bar, Strada Nuova 30/C, Pavia'
  } : {
    openUntil: 'Aperto ora · fino alle ', closedUntil: 'Chiuso ora · apriamo alle ',
    navOpen: 'Apri il menu di navigazione', navClose: 'Chiudi il menu di navigazione',
    errName: 'Scrivi il tuo nome.', errDay: 'Scegli il giorno.', errPast: 'Il giorno scelto è già passato.',
    errTime: 'Scegli l’ora.', errGuests: 'Indica in quanti siete.',
    dateLocale: 'it-IT', at: ' alle ',
    msgHello: 'Ciao Safarà! Vorrei prenotare.', msgName: 'Nome', msgWhen: 'Quando', msgGuests: 'Persone', msgOccasion: 'Occasione', msgNotes: 'Note',
    shareTitle: 'Safarà Cocktail Bar — Pavia', shareText: 'Ci vediamo al Safarà? Strada Nuova 30/C, Pavia.',
    copied: 'Link copiato!', copyPrompt: 'Copia il link:',
    igLink: 'Vedi il profilo @safara_cocktail_bar su Instagram', igError: 'Non riesco a caricare i post: apri il profilo su Instagram',
    mapTitle: 'Mappa: Safarà Cocktail Bar, Strada Nuova 30/C, Pavia'
  };
  var $ = function (s, root) { return (root || doc).querySelector(s); };
  var $$ = function (s, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(s)); };
  doc.documentElement.classList.add('js');

  /* ----- ora corrente a Pavia, a prescindere dal fuso del visitatore ----- */
  function romeNow() {
    try {
      var parts = new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Europe/Rome', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false
      }).formatToParts(new Date());
      var o = {};
      parts.forEach(function (p) { o[p.type] = p.value; });
      var day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(o.weekday);
      return { day: day, min: (parseInt(o.hour, 10) % 24) * 60 + parseInt(o.minute, 10) };
    } catch (e) {
      var d = new Date();
      return { day: d.getDay(), min: d.getHours() * 60 + d.getMinutes() };
    }
  }

  function fmt(min) {
    min = min % 1440;
    var h = Math.floor(min / 60), m = min % 60;
    return (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m;
  }

  function updateStatus() {
    var now = romeNow();
    var el = $('#status'), txt = $('#status-txt');
    if (!el || now.day < 0) return;
    var yesterday = (now.day + 6) % 7;
    var state, label, serviceDay;

    if (now.min + 1440 < HOURS[yesterday][1]) {          // dopo mezzanotte, ancora aperti da ieri
      state = 'open'; serviceDay = yesterday;
      label = T.openUntil + fmt(HOURS[yesterday][1]);
    } else if (now.min >= HOURS[now.day][0]) {           // serata in corso
      state = 'open'; serviceDay = now.day;
      label = T.openUntil + fmt(HOURS[now.day][1]);
    } else {                                             // prima dell'apertura
      state = 'closed'; serviceDay = now.day;
      label = T.closedUntil + fmt(HOURS[now.day][0]);
    }
    el.dataset.state = state;
    txt.textContent = label;
    $$('#hours tr').forEach(function (tr) {
      tr.classList.toggle('today', Number(tr.dataset.day) === serviceDay);
    });
  }
  updateStatus();
  setInterval(updateStatus, 60000);

  /* ----- avviso in cima alla pagina ----- */
  var notice = $('#notice');
  if (notice) {
    var noticeText = notice.textContent.replace('×', '').trim();
    var until = notice.dataset.until;
    var today = new Date().toISOString().slice(0, 10);
    var dismissed = false;
    try { dismissed = sessionStorage.getItem('safara-notice') === noticeText; } catch (e) {}
    if (noticeText && (!until || today <= until) && !dismissed) notice.hidden = false;
    $('button', notice).addEventListener('click', function () {
      notice.hidden = true;
      try { sessionStorage.setItem('safara-notice', noticeText); } catch (e) {}
    });
  }

  /* ----- navigazione mobile ----- */
  var burger = $('.burger'), nav = $('#nav');
  function setNav(open) {
    nav.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? T.navClose : T.navOpen);
    doc.body.style.overflow = open ? 'hidden' : '';
  }
  burger.addEventListener('click', function () { setNav(!nav.classList.contains('open')); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) setNav(false); });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape') setNav(false); });
  window.matchMedia('(min-width: 941px)').addEventListener('change', function () { setNav(false); });

  /* ----- header, pulsante flottante, voce di menu attiva ----- */
  var top = $('.top'), fab = $('.fab');
  function onScroll() { top.classList.toggle('scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  if ('IntersectionObserver' in window) {
    var links = {};
    $$('#nav a[href^="#"]:not(.btn)').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        Object.keys(links).forEach(function (id) {
          if (id === en.target.id) links[id].setAttribute('aria-current', 'true');
          else links[id].removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(links).forEach(function (id) { var s = doc.getElementById(id); if (s) spy.observe(s); });

    var reveal = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); reveal.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.reveal').forEach(function (el) { reveal.observe(el); });

    // il pulsante WhatsApp flottante si nasconde quando il modulo è già a schermo
    new IntersectionObserver(function (entries) {
      fab.classList.toggle('hide', entries[0].isIntersecting);
    }).observe($('#prenota'));
  } else {
    $$('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  /* ----- schede del menu ----- */
  var tabs = $$('.tabs [role="tab"]');
  function selectTab(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      doc.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) { tab.focus(); }
    if (tab.scrollIntoView) tab.scrollIntoView({ block: 'nearest', inline: 'center' });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { selectTab(t); });
    t.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      selectTab(tabs[(i + d + tabs.length) % tabs.length], true);
    });
  });
  if (tabs.length) {
    tabs.forEach(function (t) {
      var on = t.getAttribute('aria-selected') === 'true';
      t.tabIndex = on ? 0 : -1;
      doc.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
  }

  /* ----- prenotazione via WhatsApp ----- */
  var form = $('#book');
  if (form) {
    var giorno = form.elements.giorno;
    var now = new Date();
    var iso = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
    giorno.min = iso;
    giorno.value = iso;

    // i pulsanti "Prenota l'aperitivo" / "Organizza la tua festa" preimpostano l'occasione
    $$('[data-occasione]').forEach(function (a) {
      a.addEventListener('click', function () { form.elements.occasione.value = a.dataset.occasione; });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var err = $('#book-err');
      var f = form.elements;
      var nome = f.nome.value.trim();
      var problem = '';
      if (!nome) problem = T.errName;
      else if (!f.giorno.value) problem = T.errDay;
      else if (f.giorno.value < giorno.min) problem = T.errPast;
      else if (!f.ora.value) problem = T.errTime;
      else if (!(Number(f.persone.value) >= 1)) problem = T.errGuests;
      if (problem) {
        err.textContent = problem;
        err.hidden = false;
        return;
      }
      err.hidden = true;

      var d = new Date(f.giorno.value + 'T12:00:00');
      var data = d.toLocaleDateString(T.dateLocale, { weekday: 'long', day: 'numeric', month: 'long' });
      var n = Number(f.persone.value);
      var msg = T.msgHello + '\n' +
        '• ' + T.msgName + ': ' + nome + '\n' +
        '• ' + T.msgWhen + ': ' + data + T.at + f.ora.value + '\n' +
        '• ' + T.msgGuests + ': ' + n + '\n' +
        '• ' + T.msgOccasion + ': ' + f.occasione.value;
      var note = f.note.value.trim();
      if (note) msg += '\n• ' + T.msgNotes + ': ' + note;
      window.open('https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(msg), '_blank', 'noopener');
    });
  }

  /* ----- condivisione ----- */
  var share = $('#share');
  if (share) {
    share.addEventListener('click', function () {
      var data = {
        title: T.shareTitle,
        text: T.shareText,
        url: (doc.querySelector('link[rel="canonical"]') || {}).href || location.href
      };
      if (navigator.share) {
        navigator.share(data).catch(function () {});
        return;
      }
      var done = function () {
        var old = share.lastChild.textContent;
        share.lastChild.textContent = T.copied;
        setTimeout(function () { share.lastChild.textContent = old; }, 2200);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(data.url).then(done, function () { window.prompt(T.copyPrompt, data.url); });
      } else {
        window.prompt(T.copyPrompt, data.url);
      }
    });
  }

  /* ----- Instagram: caricato solo dopo il clic (nessun cookie di terze parti prima) ----- */
  var ig = $('#ig'), igBtn = $('#ig-load');
  function loadInstagram() {
    var box = doc.createElement('div');
    box.className = 'ig-embed';
    var bq = doc.createElement('blockquote');
    bq.className = 'instagram-media';
    bq.setAttribute('data-instgrm-permalink', INSTAGRAM + '?utm_source=ig_embed');
    bq.setAttribute('data-instgrm-version', '14');
    var a = doc.createElement('a');
    a.href = INSTAGRAM;
    a.target = '_blank';
    a.rel = 'noopener';
    a.textContent = T.igLink;
    bq.appendChild(a);
    box.appendChild(bq);
    ig.replaceChildren(box);

    if (window.instgrm && window.instgrm.Embeds) {
      window.instgrm.Embeds.process();
      return;
    }
    var s = doc.createElement('script');
    s.async = true;
    s.src = 'https://www.instagram.com/embed.js';
    s.onerror = function () { a.textContent = T.igError; };
    doc.body.appendChild(s);
  }
  if (igBtn) {
    igBtn.addEventListener('click', function () {
      try { localStorage.setItem('safara-ig', '1'); } catch (e) {}
      loadInstagram();
    });
    // chi ha già acconsentito ritrova il feed quando arriva alla sezione
    var consent = false;
    try { consent = localStorage.getItem('safara-ig') === '1'; } catch (e) {}
    if (consent && 'IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { io.disconnect(); loadInstagram(); }
      }, { rootMargin: '300px' });
      io.observe(ig);
    }
  }

  /* ----- mappa: caricata solo dopo il clic ----- */
  var mapBtn = $('#map-load');
  if (mapBtn) {
    mapBtn.addEventListener('click', function () {
      var f = doc.createElement('iframe');
      f.title = T.mapTitle;
      f.loading = 'lazy';
      f.referrerPolicy = 'no-referrer-when-downgrade';
      f.src = 'https://www.google.com/maps?q=' + encodeURIComponent(MAP_QUERY) + '&z=17&output=embed';
      mapBtn.replaceWith(f);
    });
  }

  var year = $('#year');
  if (year) year.textContent = new Date().getFullYear();
})();
