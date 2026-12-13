/* ==========================================================================
   AHMED & LEQAA · app.js
   Renders everything from js/data.js and wires up all the interactions.
   You shouldn’t need to edit this file – change js/data.js instead.
   ========================================================================== */
(function () {
  'use strict';

  var S = window.SITE;
  var FX = window.FX || { setScene() {}, burst() {}, rain() {}, release() {} };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var body = document.body;

  var HEART = '<svg class="h" aria-hidden="true"><use href="#i-heart"/></svg>';
  var fmt = function (s) { return String(s).replace(/♥/g, HEART); };                    // html allowed
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var txt = function (s) { return fmt(esc(s)); };                                      // plain text + hearts
  var get = function (o, path) { return path.split('.').reduce(function (a, k) { return a == null ? a : a[k]; }, o); };
  var pad = function (n) { return n < 10 ? '0' + n : '' + n; };
  var wordSpans = function (text) {
    return String(text).split(/\s+/).map(function (w, i) { return '<span class="wd" style="--i:' + i + '">' + fmt(esc(w)) + '</span>'; }).join(' ');
  };
  var center = function (el) { var r = el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; };

  var PH = S.photos || [];
  var PBY = {}; PH.forEach(function (p) { PBY[p.id] = p; });

  /* ======================================================================
     1. BIND TEXT + PHOTOS FROM data.js
     ====================================================================== */
  function bindText() {
    $$('[data-t]').forEach(function (el) {
      var v = get(S, el.dataset.t);
      if (v != null && v !== '') el.innerHTML = fmt(v);
    });
    $('#heroCta').setAttribute('href', S.hero.ctaHref || '#story');
    document.title = S.names.him + ' & ' + S.names.her + ' · ' + S.names.himAr + ' و' + S.names.herAr;
    $('#gateNames').setAttribute('aria-label', S.names.him + ' and ' + S.names.her);

    var hm = $('#heroMsg');
    hm.innerHTML = S.hero.message.map(function (m, i, a) {
      return (i === a.length - 1 && a.length > 1) ? '<p class="hero__quote">' + fmt(m) + '</p>' : '<p>' + fmt(m) + '</p>';
    }).join('');

    $$('[data-photo]').forEach(function (img) {
      var p = PBY[get(S, img.dataset.photo)];
      if (!p) { img.closest('figure').hidden = true; return; }
      img.src = img.dataset.size === 'full' ? p.src : (p.thumb || p.src);
      img.width = p.w; img.height = p.h;
      img.style.objectPosition = p.focus || '50% 50%';
    });

    // split the hero title into words for a gentle staggered entrance
    $$('[data-split]').forEach(function (el) {
      var i = 0;
      (function walk(node) {
        Array.prototype.slice.call(node.childNodes).forEach(function (c) {
          if (c.nodeType === 3) {
            var frag = document.createDocumentFragment();
            c.textContent.split(/(\s+)/).forEach(function (part) {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
              var s = document.createElement('span'); s.className = 'w'; s.style.setProperty('--i', i++); s.textContent = part; frag.appendChild(s);
            });
            node.replaceChild(frag, c);
          } else if (c.nodeType === 1) walk(c);
        });
      })(el);
      el.removeAttribute('data-in');
    });
  }

  /* ======================================================================
     2. MUSIC
     ====================================================================== */
  var audio = $('#song');
  var music = (function () {
    var canSetVolume = (function () { try { var a = new Audio(); a.volume = .5; return a.volume === .5; } catch (e) { return false; } })();
    var saved = parseFloat((function () { try { return localStorage.getItem('al-vol'); } catch (e) { return null; } })());
    var target = isNaN(saved) ? (S.song.volume == null ? .6 : S.song.volume) : clamp(saved, 0, 1);
    var fadeId = 0, failed = false, userPaused = false;

    function setEl(v) { if (canSetVolume) audio.volume = clamp(v, 0, 1); }
    function fadeTo(v, ms) {
      cancelAnimationFrame(fadeId);
      if (!canSetVolume) return;
      var from = audio.volume, t0 = performance.now(); ms = ms || 2600;
      (function step(now) {
        var k = clamp((now - t0) / ms, 0, 1);
        setEl(from + (v - from) * (1 - Math.pow(1 - k, 2)));
        if (k < 1) fadeId = requestAnimationFrame(step);
      })(t0);
    }
    function play(fade) {
      if (failed) return Promise.resolve(false);
      if (fade && canSetVolume) setEl(0);
      var p;
      try { p = audio.play(); } catch (e) { return Promise.resolve(false); }
      return Promise.resolve(p).then(function () { userPaused = false; if (fade) fadeTo(target); else setEl(target); return true; })
        .catch(function (err) { if (err && err.name !== 'NotAllowedError') failed = true; setEl(target); return false; });
    }
    return {
      canSetVolume: canSetVolume,
      get target() { return target; },
      get failed() { return failed; },
      get userPaused() { return userPaused; },
      markFailed: function () { failed = true; },
      play: play,
      pause: function () { userPaused = true; audio.pause(); },
      toggle: function () { return audio.paused ? play(true) : (music.pause(), Promise.resolve(false)); },
      setVolume: function (v) { target = clamp(v, 0, 1); cancelAnimationFrame(fadeId); setEl(target); try { localStorage.setItem('al-vol', target); } catch (e) { } },
      initEl: function () { setEl(target); },
    };
  })();

  function initPlayer() {
    var player = $('#player'), playBtn = $('#playBtn'), vol = $('#volume'), muteBtn = $('#muteBtn'), pop = $('#playerPop'), volBtn = $('#volBtn'), hint = $('#playerHint');
    vol.value = Math.round(music.target * 100);
    if (!music.canSetVolume) vol.hidden = true;

    function sync() {
      var playing = !audio.paused;
      player.classList.toggle('is-playing', playing);
      $('#playUse').setAttribute('href', playing ? '#i-pause' : '#i-play');
      playBtn.setAttribute('aria-label', playing ? 'Pause our song' : 'Play our song');
      var muted = audio.muted || (music.canSetVolume && audio.volume === 0);
      var icon = muted ? '#i-mute' : '#i-vol';
      $('#volUse').setAttribute('href', icon); $('#muteUse').setAttribute('href', icon);
      muteBtn.setAttribute('aria-label', muted ? 'Unmute' : 'Mute');
      if (playing) player.classList.remove('show-hint');
    }
    ['play', 'pause', 'volumechange', 'playing', 'ended'].forEach(function (ev) { audio.addEventListener(ev, sync); });
    audio.addEventListener('error', function () {
      music.markFailed(); player.classList.add('is-failed'); playBtn.disabled = true; playBtn.setAttribute('aria-label', 'Music unavailable');
    });

    playBtn.addEventListener('click', function () { player.classList.remove('show-hint'); music.toggle(); });
    volBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = pop.hidden; pop.hidden = !open; volBtn.setAttribute('aria-expanded', String(open));
    });
    document.addEventListener('click', function (e) { if (!pop.hidden && !e.target.closest('#player')) { pop.hidden = true; volBtn.setAttribute('aria-expanded', 'false'); } });
    vol.addEventListener('input', function () { audio.muted = false; music.setVolume(vol.value / 100); sync(); });
    muteBtn.addEventListener('click', function () { audio.muted = !audio.muted; sync(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !pop.hidden) { pop.hidden = true; volBtn.setAttribute('aria-expanded', 'false'); volBtn.focus(); } });

    if ('mediaSession' in navigator) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({ title: S.song.title, artist: S.song.artist, album: S.names.him + ' & ' + S.names.her });
        navigator.mediaSession.setActionHandler('play', function () { music.play(true); });
        navigator.mediaSession.setActionHandler('pause', function () { music.pause(); });
      } catch (e) { }
    }
    sync();
    return { showHint: function () { if (audio.paused && !music.failed) { player.classList.add('show-hint'); setTimeout(function () { player.classList.remove('show-hint'); }, 10000); } } };
  }

  /* ======================================================================
     3. OPENING SCREEN
     ====================================================================== */
  var entered = false;
  var playerApi;
  function initGate() {
    var gate = $('#gate'), stage = $('#gateStage'), loading = $('#gateLoading');
    var bPlay = $('#gatePlay'), bEnter = $('#gateEnter'), bQuiet = $('#gateQuiet');
    var blockedInert = $$('main, #nav, #player');
    blockedInert.forEach(function (el) { el.inert = true; });

    function showButtons(autoplayed) {
      bEnter.hidden = !autoplayed; bPlay.hidden = autoplayed; bQuiet.hidden = autoplayed;
    }
    audio.addEventListener('playing', function () { if (!entered && gate.classList.contains('is-ready')) showButtons(true); });

    function enter(withMusic) {
      if (entered) return; entered = true;
      if (withMusic && audio.paused) music.play(true);
      gate.classList.add('is-leaving');
      var c = { x: innerWidth / 2, y: innerHeight * .62 };
      FX.burst(c.x, c.y, 16); FX.release(3, c.x, c.y);
      setTimeout(function () { body.classList.add('entered'); }, reduce ? 0 : 350);
      setTimeout(function () {
        gate.hidden = true; body.classList.remove('is-locked');
        blockedInert.forEach(function (el) { el.inert = false; });
        window.scrollTo(0, 0);
        FX.setScene(1, 'day');
        $('#main').focus({ preventScroll: true });
        playerApi.showHint();
      }, reduce ? 200 : 1300);
    }
    bPlay.addEventListener('click', function () { enter(true); });
    bEnter.addEventListener('click', function () { enter(false); });
    bQuiet.addEventListener('click', function () { enter(false); });

    function imgReady(img) {
      return new Promise(function (res) {
        if (img.complete && img.naturalWidth) return res();
        img.addEventListener('load', res, { once: true }); img.addEventListener('error', res, { once: true });
      });
    }

    return function run() {
      FX.setScene(1.15, 'day');
      var fonts = document.fonts && document.fonts.ready ? Promise.race([document.fonts.ready, sleep(3000)]) : Promise.resolve();
      var imgs = Promise.race([Promise.all($$('[data-photo]').map(imgReady)), sleep(4000)]);
      return Promise.all([sleep(reduce ? 250 : 1700), fonts, imgs]).then(function () {
        body.classList.remove('is-loading');
        loading.hidden = true; stage.hidden = false; gate.classList.add('is-ready');
        // Try to start the song right away. Browsers usually refuse until the first tap.
        var attempt = music.play(true);
        var timeout = sleep(1800).then(function () { return false; });
        return Promise.race([attempt, timeout]);
      }).then(function (ok) {
        showButtons(!!ok && !audio.paused);
        if (music.failed) { showButtons(true); }
        // give the names a moment to appear before the button fades in
        setTimeout(function () { (bEnter.hidden ? bPlay : bEnter).focus({ preventScroll: true }); }, reduce ? 0 : 3200);
      });
    };
  }

  /* ======================================================================
     4. TIMELINE
     ====================================================================== */
  function renderTimeline() {
    var ol = $('#timeline');
    S.timeline.forEach(function (it, i) {
      var li = document.createElement('li'); li.className = 'tl-item ' + (i % 2 ? 'is-right' : 'is-left');
      var p = it.photo && PBY[it.photo];
      li.innerHTML =
        '<span class="tl-node" aria-hidden="true"><svg class="h"><use href="#i-heart"/></svg></span>' +
        '<div class="tl-card" data-reveal>' +
        (it.date ? '<span class="tl-date"' + (it.placeholder ? ' data-placeholder' : '') + '>' + txt(it.date) + '</span>' : '') +
        '<h3>' + txt(it.title) + '</h3><p>' + fmt(it.text) + '</p>' +
        (p ? '<figure class="tl-photo"><img src="' + esc(p.thumb || p.src) + '" alt="' + esc(p.caption || '') + '" width="' + p.w + '" height="' + p.h + '" loading="lazy" decoding="async" style="object-position:' + esc(p.focus || '50% 50%') + '"></figure>' : '') +
        '</div>';
      ol.appendChild(li);
    });
  }

  /* ======================================================================
     5. GALLERY + LIGHTBOX
     ====================================================================== */
  var tiles = [], mosaicCols = 0;
  function renderMosaic(force) {
    var el = $('#mosaic'); if (!PH.length) { $('#memories').hidden = true; return; }
    if (!tiles.length) {
      PH.forEach(function (p, i) {
        var fig = document.createElement('figure');
        var shape = p.shape || 'round';
        fig.className = 'tile tile--' + shape; fig.setAttribute('data-reveal', '');
        fig.style.setProperty('--r', (p.ratio || (p.w / p.h)).toFixed(4));
        fig.style.setProperty('--focus', p.focus || '50% 50%');
        fig.style.setProperty('--rot', ((i % 2 ? 1 : -1) * (1 + (i % 3) * .45)).toFixed(2) + 'deg');
        fig.style.setProperty('--d', ((i % 3) * .09).toFixed(2) + 's');
        fig.innerHTML =
          '<button class="tile__btn" type="button" aria-label="Open photo ' + (i + 1) + ' of ' + PH.length + (p.caption ? ': ' + esc(p.caption) : '') + '">' +
          '<span class="tile__media"><img src="' + esc(p.thumb || p.src) + '" alt="" width="' + p.w + '" height="' + p.h + '" loading="lazy" decoding="async"></span>' +
          '<span class="tile__cap">' + (p.caption ? txt(p.caption) : '') + '</span></button>';
        fig.querySelector('button').addEventListener('click', function (e) { lbOpen(i, e.currentTarget); });
        tiles.push({ el: fig, est: (1 / (p.ratio || (p.w / p.h))) + (shape === 'polaroid' ? .3 : 0) });
        revealObserve(fig);
      });
    }
    var n = innerWidth >= 700 ? 3 : 2;
    if (!force && n === mosaicCols) return; mosaicCols = n;
    el.style.setProperty('--cols', n);
    el.innerHTML = '';
    var cols = [];
    for (var c = 0; c < n; c++) { var d = document.createElement('div'); d.className = 'mosaic__col'; el.appendChild(d); cols.push({ el: d, h: 0 }); }
    tiles.forEach(function (t) {
      var col = cols.reduce(function (a, b) { return b.h < a.h - 0.001 ? b : a; });
      col.el.appendChild(t.el); col.h += t.est;
    });
  }

  var lb = { el: $('#lb'), bg: $('#lbBg'), stage: $('#lbStage'), cap: $('#lbCap'), count: $('#lbCount'), i: 0, open: false, opener: null, dragged: false };
  function lbShow(i, dir) {
    var n = PH.length; i = (i % n + n) % n; var p = PH[i]; lb.i = i;
    $$('.lb__img', lb.stage).forEach(function (old) {
      if (old.classList.contains('is-leaving')) return;
      old.classList.add('is-leaving', dir < 0 ? 'to-right' : 'to-left'); old.style.transform = '';
      setTimeout(function () { old.remove(); }, 520);
    });
    var img = new Image(); img.className = 'lb__img ' + (dir === 0 ? 'enter-first' : dir > 0 ? 'enter-next' : 'enter-prev');
    img.alt = p.caption || ''; img.decoding = 'async'; img.draggable = false; img.style.setProperty('--ar', (p.ratio || p.w / p.h).toFixed(4)); img.src = p.thumb || p.src;
    lb.stage.insertBefore(img, lb.cap);
    void img.offsetWidth;
    requestAnimationFrame(function () { img.classList.remove('enter-first', 'enter-next', 'enter-prev'); });
    if (p.thumb && p.src !== p.thumb) { var hi = new Image(); hi.onload = function () { if (img.isConnected) img.src = p.src; }; hi.src = p.src; }
    lb.cap.innerHTML = p.caption ? txt(p.caption) : ''; lb.cap.classList.remove('is-in'); void lb.cap.offsetWidth; lb.cap.classList.add('is-in');
    lb.count.textContent = (i + 1) + ' / ' + n;
    lb.bg.style.backgroundImage = 'url("' + (p.thumb || p.src) + '")';
    [i + 1, i - 1].forEach(function (k) { var q = PH[(k % n + n) % n]; (new Image()).src = q.src; });
    var multiple = n > 1; $('#lbPrev').hidden = $('#lbNext').hidden = !multiple;
  }
  function lbOpen(i, opener) {
    lb.opener = opener; lb.open = true; lb.el.hidden = false; body.classList.add('lb-open');
    requestAnimationFrame(function () { lb.el.classList.add('is-open'); });
    lbShow(i, 0); $('#lbClose').focus({ preventScroll: true });
  }
  function lbClose() {
    if (!lb.open) return; lb.open = false; lb.el.classList.remove('is-open'); body.classList.remove('lb-open');
    setTimeout(function () { if (!lb.open) { lb.el.hidden = true; $$('.lb__img', lb.stage).forEach(function (x) { x.remove(); }); } }, reduce ? 0 : 420);
    if (lb.opener) lb.opener.focus({ preventScroll: true });
  }
  function initLightbox() {
    $('#lbClose').addEventListener('click', lbClose);
    $('#lbPrev').addEventListener('click', function () { lbShow(lb.i - 1, -1); });
    $('#lbNext').addEventListener('click', function () { lbShow(lb.i + 1, 1); });
    lb.el.addEventListener('click', function (e) {
      if (lb.dragged) { lb.dragged = false; return; }
      if (e.target === lb.el || e.target === lb.bg || e.target === lb.stage) lbClose();
    });
    document.addEventListener('keydown', function (e) {
      if (!lb.open) return;
      if (e.key === 'Escape') lbClose();
      else if (e.key === 'ArrowLeft') lbShow(lb.i - 1, -1);
      else if (e.key === 'ArrowRight') lbShow(lb.i + 1, 1);
      else if (e.key === 'Home') lbShow(0, -1);
      else if (e.key === 'End') lbShow(PH.length - 1, 1);
      else if (e.key === 'Tab') {            // keep focus inside the viewer
        var f = $$('.lb__btn', lb.el).filter(function (b) { return !b.hidden; });
        if (!f.length) return;
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
        else if (!lb.el.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
      }
    });
    // swipe left/right to change photo, swipe down to close
    var sx = 0, sy = 0, dx = 0, dy = 0, down = false;
    lb.stage.addEventListener('pointerdown', function (e) {
      if (e.target.closest('button')) return;
      down = true; sx = e.clientX; sy = e.clientY; dx = dy = 0;
    });
    lb.stage.addEventListener('pointermove', function (e) {
      if (!down) return; dx = e.clientX - sx; dy = e.clientY - sy;
      if (Math.abs(dx) > 8 || Math.abs(dy) > 8) {
        lb.dragged = true;
        var img = $('.lb__img:not(.is-leaving)', lb.stage);
        if (img) { img.style.transition = 'none'; img.style.transform = Math.abs(dx) > Math.abs(dy) ? 'translateX(' + dx + 'px)' : 'translateY(' + Math.max(0, dy) + 'px)'; }
      }
    });
    function end() {
      if (!down) return; down = false;
      var img = $('.lb__img:not(.is-leaving)', lb.stage);
      if (img) { img.style.transition = ''; img.style.transform = ''; }
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy)) lbShow(lb.i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
      else if (dy > 90 && Math.abs(dy) > Math.abs(dx)) lbClose();
      setTimeout(function () { lb.dragged = false; }, 60);
    }
    lb.stage.addEventListener('pointerup', end); lb.stage.addEventListener('pointercancel', end);
  }

  /* ======================================================================
     6. REASON CARDS
     ====================================================================== */
  function renderCards() {
    var wrap = $('#cards');
    S.reasons.forEach(function (r, i) {
      var d = document.createElement('div');
      d.className = 'rcard'; d.setAttribute('role', 'button'); d.tabIndex = 0; d.setAttribute('aria-pressed', 'false');
      d.setAttribute('aria-label', r.title + '. Tap to reveal why I love it.'); d.setAttribute('data-reveal', ''); d.setAttribute('data-noburst', '');
      d.style.setProperty('--d', ((i % 4) * .09).toFixed(2) + 's');
      d.innerHTML =
        '<span class="rcard__inner">' +
        '<span class="rcard__face rcard__front"><span class="rcard__num">' + pad(i + 1) + '</span>' +
        '<svg class="rcard__ico" aria-hidden="true"><use href="#i-fly"/></svg>' +
        '<span class="rcard__title">' + txt(r.title) + '</span>' +
        (r.ar ? '<span class="rcard__ar" lang="ar" dir="rtl">' + esc(r.ar) + '</span>' : '') +
        '<span class="rcard__tap">tap to open</span></span>' +
        '<span class="rcard__face rcard__back"><svg class="h" aria-hidden="true"><use href="#i-heart"/></svg>' +
        '<span class="rcard__text">' + txt(r.text) + '</span>' +
        (r.ar ? '<span class="rcard__ar2" lang="ar" dir="rtl">' + esc(r.ar) + '</span>' : '') + '</span></span>';
      function toggle() {
        var on = d.classList.toggle('is-pinned'); d.setAttribute('aria-pressed', String(on));
        if (on) { var c = center(d); FX.burst(c.x, c.y, 6); }
      }
      d.addEventListener('click', toggle);
      d.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
      wrap.appendChild(d); revealObserve(d);
    });
  }

  /* ======================================================================
     7. SURPRISES
     ====================================================================== */
  function initSurprises() {
    /* --- Click if you love me --- */
    var L = S.surprises.love, n = 0;
    var btn = $('#loveBtn'), msg = $('#loveMsg'), fill = $('#meterFill'), pct = $('#meterPct'), btnText = $('#loveBtnText');
    btn.setAttribute('data-noburst', '');
    btn.addEventListener('click', function () {
      n++; var total = L.replies.length, step = Math.min(n, total);
      msg.classList.remove('pop'); void msg.offsetWidth;
      msg.innerHTML = fmt(L.replies[step - 1]); msg.classList.add('pop');
      var p = Math.round(step / total * 100);
      fill.style.width = p + '%'; pct.textContent = p >= 100 ? '∞' : p + '%';
      var c = center(btn); FX.burst(c.x, c.y, 8 + step * 2);
      btn.classList.remove('wiggle'); void btn.offsetWidth; btn.classList.add('wiggle');
      if (step >= total) {
        FX.rain(3200); FX.release(7, c.x, c.y); btn.classList.add('is-full');
        btnText.innerHTML = fmt(L.buttonAgain); n = 0;
        setTimeout(function () { btn.classList.remove('is-full'); }, 3000);
      } else btnText.innerHTML = fmt(L.button);
    });

    /* --- Open my heart --- */
    var H = S.surprises.heart, hb = $('#heartBtn'), hm = $('#heartMsg'), hl = $('#heartBtnLabel');
    hb.setAttribute('data-noburst', '');
    hb.addEventListener('click', function () {
      var open = !hb.classList.contains('is-open');
      hb.classList.toggle('is-open', open); hb.setAttribute('aria-expanded', String(open));
      hl.innerHTML = fmt(open ? H.buttonClose : H.button);
      if (open) {
        hm.innerHTML = '<p>' + wordSpans(H.message) + '</p>' + (H.messageAr ? '<p class="heart-msg__ar" lang="ar" dir="rtl">' + esc(H.messageAr) + '</p>' : '');
        hm.classList.add('is-open');
        var c = center($('.heart-btn__art', hb)); FX.burst(c.x, c.y, 12); FX.release(3, c.x, c.y);
      } else hm.classList.remove('is-open');
    });
  }

  /* ======================================================================
     8. LETTER
     ====================================================================== */
  function initLetter() {
    var env = $('#envelope'), wrap = $('#paperWrap'), hint = $('#envHint'), textEl = $('#paperText'), paper = $('#paper');
    var lang = 'en';
    env.setAttribute('data-noburst', '');
    function render() {
      var Lt = S.letter[lang]; if (!Lt) return;
      var i = 0, rtl = lang === 'ar';
      paper.setAttribute('lang', lang); paper.setAttribute('dir', rtl ? 'rtl' : 'ltr'); paper.classList.toggle('is-ar', rtl);
      textEl.innerHTML =
        '<p class="paper__greet" style="--i:' + (i++) + '">' + fmt(esc(Lt.greeting)) + '</p>' +
        Lt.body.map(function (b) { return '<p style="--i:' + (i++) + '">' + fmt(esc(b)) + '</p>'; }).join('') +
        '<p class="paper__closing" style="--i:' + (i++) + '">' + fmt(esc(Lt.closing)) + '</p>' +
        '<p class="paper__sign" style="--i:' + (i++) + '">' + fmt(esc(Lt.signature)) + '</p>' +
        '<span class="paper__seal" aria-hidden="true" style="--i:' + (i++) + '"><svg><use href="#i-heart"/></svg></span>';
    }
    $$('.paper__lang button').forEach(function (b) {
      b.addEventListener('click', function () {
        if (b.dataset.lang === lang) return; lang = b.dataset.lang;
        $$('.paper__lang button').forEach(function (x) { var on = x === b; x.classList.toggle('is-on', on); x.setAttribute('aria-pressed', String(on)); });
        render();
      });
    });
    render();
    var busy = false;
    env.addEventListener('click', function () {
      if (busy) return;
      var open = !env.classList.contains('is-open');
      env.classList.toggle('is-open', open); env.setAttribute('aria-expanded', String(open));
      env.setAttribute('aria-label', open ? 'Close the letter' : 'Open the letter');
      hint.innerHTML = fmt(open ? S.sections.letter.hintOpen : S.sections.letter.hint);
      if (open) {
        busy = true;
        var c = center(env); FX.burst(c.x, c.y - 20, 10); FX.release(2, c.x, c.y);
        setTimeout(function () {
          wrap.classList.add('is-open'); render(); busy = false;
          setTimeout(function () {
            var top = wrap.getBoundingClientRect().top + window.scrollY - Math.min(100, innerHeight * .12);
            window.scrollTo({ top: top, behavior: reduce ? 'auto' : 'smooth' });
          }, 350);
        }, reduce ? 0 : 1250);
      } else wrap.classList.remove('is-open');
    });
  }

  /* ======================================================================
     9. FINAL SURPRISE
     ====================================================================== */
  function initFinal() {
    var F = S.final, btn = $('#finalBtn'), box = $('#finalMsg'), text = $('#finalText');
    btn.setAttribute('data-noburst', '');
    var done = false;
    btn.addEventListener('click', function () {
      var open = !box.classList.contains('is-open');
      box.classList.toggle('is-open', open); btn.setAttribute('aria-expanded', String(open));
      if (open) {
        if (!done) { text.innerHTML = F.message.map(function (m, i) { return '<p>' + wordSpans(m) + '</p>'; }).join(''); done = true; }
        // stagger words across the whole message
        $$('.wd', text).forEach(function (w, i) { w.style.setProperty('--i', i); });
        var c = center(btn); FX.burst(c.x, c.y, 18); FX.release(14, c.x, c.y); FX.rain(3600);
        setTimeout(function () {
          var top = box.getBoundingClientRect().top + window.scrollY - innerHeight * .22;
          window.scrollTo({ top: top, behavior: reduce ? 'auto' : 'smooth' });
        }, 400);
      }
    });

    // optional "days of loving you" counter
    var start = S.startDate ? new Date(S.startDate + 'T00:00:00') : null;
    if (start && !isNaN(start) && start < new Date()) {
      $('#counter').hidden = false;
      (function tick() {
        var diff = Math.max(0, Date.now() - start.getTime());
        $('#cDays').textContent = Math.floor(diff / 864e5).toLocaleString('en');
        $('#cHours').textContent = Math.floor(diff / 36e5) % 24;
        $('#cMins').textContent = Math.floor(diff / 6e4) % 60;
        $('#cSecs').textContent = Math.floor(diff / 1e3) % 60;
        setTimeout(tick, 1000);
      })();
    }
  }

  /* ======================================================================
     10. NAV, REVEALS, SCROLL EFFECTS
     ====================================================================== */
  var revealIO = ('IntersectionObserver' in window) ? new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); revealIO.unobserve(e.target); } });
  }, { threshold: .12, rootMargin: '0px 0px -6% 0px' }) : null;
  function revealObserve(el) { if (revealIO) revealIO.observe(el); else el.classList.add('in'); }

  function initNav() {
    var menu = $('#menu'), btn = $('#menuBtn'), close = $('#menuClose');
    function setMenu(open) {
      menu.hidden = !open; btn.setAttribute('aria-expanded', String(open)); body.classList.toggle('menu-open', open);
      if (open) { requestAnimationFrame(function () { menu.classList.add('is-open'); }); close.focus({ preventScroll: true }); }
      else { menu.classList.remove('is-open'); btn.focus({ preventScroll: true }); }
    }
    btn.addEventListener('click', function () { setMenu(true); });
    close.addEventListener('click', function () { setMenu(false); });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { menu.hidden = true; menu.classList.remove('is-open'); body.classList.remove('menu-open'); btn.setAttribute('aria-expanded', 'false'); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) setMenu(false); });

    // highlight the link of the section being read
    var links = $$('.nav__links a'); var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { var a = map[e.target.id]; if (a && e.isIntersecting) { links.forEach(function (l) { l.classList.toggle('is-active', l === a); }); } });
      }, { rootMargin: '-45% 0px -50% 0px' });
      Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
    }
  }

  var SCENES = { home: [1, 'day'], story: [.45, 'day'], memories: [.4, 'day'], reasons: [.5, 'day'], surprises: [.85, 'day'], letter: [.5, 'day'], forever: [1.1, 'night'] };
  function initScroll() {
    var nav = $('#nav'), tl = $('#timeline'), fillEl = $('.tl-fill', tl), nodes = $$('.tl-node', tl);
    var par = $$('[data-speed]'), secs = $$('main > section'), ticking = false, lastScene = '';
    function update() {
      ticking = false;
      var y = window.scrollY, vh = innerHeight;
      nav.classList.toggle('is-solid', y > 30);

      var r = tl.getBoundingClientRect(), line = vh * .62;
      var f = clamp(line - r.top, 0, r.height);
      tl.style.setProperty('--fill', f + 'px'); tl.classList.toggle('started', f > 30);
      nodes.forEach(function (n) { n.classList.toggle('is-lit', n.getBoundingClientRect().top + 20 < line); });

      if (!reduce && y < vh * 1.4) par.forEach(function (el) { el.style.translate = '0 ' + (y * parseFloat(el.dataset.speed)).toFixed(1) + 'px'; });

      if (entered) {
        for (var i = 0; i < secs.length; i++) {
          var b = secs[i].getBoundingClientRect();
          if (b.top <= vh * .5 && b.bottom > vh * .5) {
            var id = secs[i].id;
            if (id !== lastScene && SCENES[id]) { lastScene = id; FX.setScene(SCENES[id][0], SCENES[id][1]); }
            break;
          }
        }
      }
    }
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    addEventListener('resize', update);
    update();
  }

  function initGlobalClicks() {
    // little hearts wherever she taps
    document.addEventListener('click', function (e) {
      if (e.target.closest('[data-noburst], .lb, .player, .menu')) return;
      var x = e.clientX, y = e.clientY;
      if (!x && !y) { var c = center(e.target); x = c.x; y = c.y; }
      FX.burst(x, y, 5);
    });
  }

  /* ======================================================================
     BOOT
     ====================================================================== */
  function boot() {
    if (/[?&]edit\b/.test(location.search)) { body.classList.add('edit'); $('#editBanner').hidden = false; }
    bindText();
    if (S.song && S.song.src) { audio.src = S.song.src; audio.load(); }
    music.initEl();
    playerApi = initPlayer();
    var runGate = initGate();
    renderTimeline(); renderMosaic(); renderCards();
    initLightbox(); initSurprises(); initLetter(); initFinal(); initNav(); initScroll(); initGlobalClicks();
    $$('[data-reveal]').forEach(revealObserve);
    var rz; addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { renderMosaic(); }, 150); });
    runGate();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
