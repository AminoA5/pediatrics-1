/* ==========================================================================
   FX ENGINE
   One fixed canvas that draws: glowing dust, floating hearts, butterflies,
   click-bursts and (in the finale) twinkling stars.
   Everything is drawn from pre-rendered sprites so it stays smooth on phones.
   Public API (window.FX):
     FX.setScene(density, mood)   density 0‥1.4,  mood "day" | "night"
     FX.burst(x, y, n)            little hearts pop out of a point
     FX.rain(ms)                  a shower of hearts from the top
     FX.release(n, x, y)          set n butterflies free
   ========================================================================== */
(function () {
  'use strict';

  var cvs = document.getElementById('fx');
  if (!cvs || !cvs.getContext) { window.FX = { setScene() {}, burst() {}, rain() {}, release() {} }; return; }
  var ctx = cvs.getContext('2d');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var W = 0, H = 0, DPR = 1;
  function resize() {
    var w = cvs.clientWidth || innerWidth, h = cvs.clientHeight || innerHeight;
    // Mobile browsers resize the viewport while scrolling (address bar): ignore tiny height changes.
    if (w === W && Math.abs(h - H) < 120 && H) return;
    W = w; H = h;
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    cvs.width = Math.round(W * DPR); cvs.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  }
  resize();
  addEventListener('resize', resize);

  var rnd = function (a, b) { return a + Math.random() * (b - a); };
  var pick = function (arr) { return arr[(Math.random() * arr.length) | 0]; };
  var TAU = Math.PI * 2;

  /* ------------------------------------------------------------ sprites */
  function sprite(w, h, draw) {
    var c = document.createElement('canvas');
    c.width = w * 2; c.height = h * 2;
    var g = c.getContext('2d'); g.scale(2, 2); draw(g, w, h);
    return c;
  }

  var HEART = new Path2D('M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z');

  // [light, dark, glow]
  var HEART_COLORS = [
    ['#ffd3da', '#ee8aa0', 'rgba(255,150,175,.75)'],
    ['#ffb7c5', '#d9566f', 'rgba(240,100,130,.7)'],
    ['#f6808f', '#b3213a', 'rgba(210,50,80,.6)'],
    ['#fff1f2', '#f2b3c0', 'rgba(255,200,215,.8)'],
  ];
  var heartSprites = HEART_COLORS.map(function (c) {
    return sprite(64, 64, function (g) {
      g.translate(32, 33); g.scale(2.2, 2.2); g.translate(-12, -12);
      g.shadowColor = c[2]; g.shadowBlur = 7;
      var gr = g.createLinearGradient(4, 3, 20, 21); gr.addColorStop(0, c[0]); gr.addColorStop(1, c[1]);
      g.fillStyle = gr; g.fill(HEART);
      g.shadowBlur = 0; g.globalAlpha = .55; g.fillStyle = '#fff';
      g.beginPath(); g.ellipse(8, 7.2, 2.6, 1.5, -.6, 0, TAU); g.fill();
    });
  });

  function glowDot(rgb) {
    return sprite(48, 48, function (g) {
      var gr = g.createRadialGradient(24, 24, 0, 24, 24, 24);
      gr.addColorStop(0, 'rgba(' + rgb + ',1)');
      gr.addColorStop(.35, 'rgba(' + rgb + ',.45)');
      gr.addColorStop(1, 'rgba(' + rgb + ',0)');
      g.fillStyle = gr; g.fillRect(0, 0, 48, 48);
    });
  }
  var dustDay = [glowDot('255,170,185'), glowDot('255,205,150'), glowDot('240,130,155')];
  var dustNight = [glowDot('255,222,185'), glowDot('255,190,205'), glowDot('255,255,255')];

  var starSprite = sprite(40, 40, function (g) {
    g.translate(20, 20);
    var gr = g.createRadialGradient(0, 0, 0, 0, 0, 20);
    gr.addColorStop(0, 'rgba(255,255,255,.95)'); gr.addColorStop(.25, 'rgba(255,225,230,.45)'); gr.addColorStop(1, 'rgba(255,200,215,0)');
    g.fillStyle = gr; g.fillRect(-20, -20, 40, 40);
    g.fillStyle = 'rgba(255,255,255,.95)';
    g.beginPath(); g.moveTo(0, -17); g.quadraticCurveTo(1.2, -1.2, 17, 0); g.quadraticCurveTo(1.2, 1.2, 0, 17);
    g.quadraticCurveTo(-1.2, 1.2, -17, 0); g.quadraticCurveTo(-1.2, -1.2, 0, -17); g.fill();
  });

  // Butterfly: one wing, drawn from the body outwards (x → right), mirrored at draw time.
  var WING_W = 100, WING_H = 130, WING_OY = 70;
  var WING_PALETTES = [
    { a: '#ffe3e6', b: '#f09aae', edge: '#b94a63', spot: '#fff', body: '#6b1d31' },   // blush
    { a: '#ffb3c1', b: '#d4506b', edge: '#8e1f38', spot: '#ffe9ed', body: '#4a0f20' },  // rose
    { a: '#fff9ef', b: '#f3d9c9', edge: '#c78b7a', spot: '#fff', body: '#7a3b3b' },     // ivory
    { a: '#f2889a', b: '#a8192e', edge: '#5a0f21', spot: '#ffd0d8', body: '#2b0610' },  // red
    { a: '#ffd9d0', b: '#e7829a', edge: '#a24060', spot: '#fff6f2', body: '#5d1a2c' },  // peach-rose
  ];
  WING_PALETTES.forEach(function (p) {
    p.sprite = sprite(WING_W, WING_H, function (g) {
      g.translate(0, WING_OY);
      var up = new Path2D(); up.moveTo(0, -2); up.bezierCurveTo(10, -44, 52, -68, 80, -46); up.bezierCurveTo(98, -30, 70, -6, 0, 0);
      var lo = new Path2D(); lo.moveTo(0, 2); lo.bezierCurveTo(40, 2, 66, 20, 56, 42); lo.bezierCurveTo(46, 60, 12, 40, 0, 6);
      [up, lo].forEach(function (path) {
        var gr = g.createRadialGradient(4, 0, 2, 40, -14, 90); gr.addColorStop(0, p.a); gr.addColorStop(1, p.b);
        g.fillStyle = gr; g.fill(path);
        g.lineWidth = 1.6; g.strokeStyle = p.edge; g.globalAlpha = .75; g.stroke(path); g.globalAlpha = 1;
      });
      // veins
      g.strokeStyle = p.edge; g.globalAlpha = .28; g.lineWidth = 1;
      g.beginPath();
      g.moveTo(2, -2); g.quadraticCurveTo(34, -34, 70, -42);
      g.moveTo(2, -1); g.quadraticCurveTo(44, -20, 86, -30);
      g.moveTo(2, 2); g.quadraticCurveTo(34, 12, 56, 32);
      g.stroke(); g.globalAlpha = 1;
      // spots
      g.fillStyle = p.spot; g.globalAlpha = .85;
      [[62, -40, 5.2], [74, -30, 3.2], [46, 28, 4.4], [52, 18, 2.6]].forEach(function (s) { g.beginPath(); g.arc(s[0], s[1], s[2], 0, TAU); g.fill(); });
      g.globalAlpha = 1;
    });
  });

  /* ------------------------------------------------------------ state */
  var density = 1, mood = 'day';
  var dust = [], hearts = [], flies = [], bursts = [], stars = [];
  var small = function () { return W < 700; };
  var cap = function () {
    var k = reduce ? .3 : 1, s = small();
    return {
      dust: Math.round((s ? 26 : 46) * density * k),
      hearts: Math.round((s ? 6 : 10) * density * k),
      flies: reduce ? (density > .3 ? 2 : 1) : Math.max(density > .05 ? 1 : 0, Math.round((s ? 4 : 6) * density)),
      stars: mood === 'night' ? Math.round((s ? 20 : 36) * k) : 0,
    };
  };

  var pointer = { x: -999, y: -999 };
  addEventListener('pointermove', function (e) { pointer.x = e.clientX; pointer.y = e.clientY; }, { passive: true });
  addEventListener('pointerup', function (e) { if (e.pointerType !== 'mouse') pointer.x = pointer.y = -999; }, { passive: true });
  document.documentElement.addEventListener('pointerleave', function () { pointer.x = pointer.y = -999; });

  function newDust(anywhere) {
    var set = mood === 'night' ? dustNight : dustDay;
    return { x: rnd(0, W), y: anywhere ? rnd(0, H) : H + 20, r: rnd(3, 11), vy: -rnd(6, 20), sw: rnd(.4, 1.4), ph: rnd(0, TAU), a: rnd(.25, .8), life: anywhere ? rnd(0, 1) : 0, spr: pick(set), tw: rnd(.6, 1.8) };
  }
  function newHeart(anywhere) {
    return { x: rnd(0, W), y: anywhere ? rnd(H * .1, H) : H + 40, s: rnd(10, 26), vy: -rnd(18, 42), sw: rnd(10, 26), sf: rnd(.4, 1), ph: rnd(0, TAU), a: rnd(.22, .6), rot: rnd(-.4, .4), spr: pick(heartSprites) };
  }
  function newFly(anywhere, temp, x, y) {
    var side = (Math.random() * 4) | 0, px, py;
    if (anywhere) { px = rnd(W * .08, W * .92); py = rnd(H * .1, H * .85); }
    else if (side === 0) { px = -60; py = rnd(0, H); } else if (side === 1) { px = W + 60; py = rnd(0, H); }
    else if (side === 2) { px = rnd(0, W); py = -60; } else { px = rnd(0, W); py = H + 60; }
    if (x != null) { px = x; py = y; }
    var pal = pick(WING_PALETTES);
    return {
      x: px, y: py, ang: Math.atan2(H / 2 - py, W / 2 - px) + rnd(-.8, .8), speed: rnd(38, 76), size: rnd(small() ? 24 : 28, small() ? 40 : 54),
      phase: rnd(0, TAU), seed: rnd(0, 100), pal: pal, a: rnd(.8, .98), temp: !!temp, born: perf(), leave: false, fadeIn: 0,
    };
  }
  var perf = function () { return performance.now() / 1000; };

  /* ------------------------------------------------------------ public API */
  var FX = {
    setScene: function (d, m) {
      density = Math.max(0, d == null ? 1 : d);
      if (m && m !== mood) { mood = m; dust.forEach(function (p) { p.spr = pick(mood === 'night' ? dustNight : dustDay); }); }
    },
    burst: function (x, y, n) {
      n = reduce ? Math.min(n || 6, 2) : (n || 6);
      for (var i = 0; i < n; i++) {
        var ang = -Math.PI / 2 + rnd(-1.15, 1.15), sp = rnd(70, 220);
        bursts.push({ x: x, y: y, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, g: rnd(70, 130), s: rnd(9, 22), life: 0, max: rnd(1.1, 2), rot: rnd(-.5, .5), vr: rnd(-1.2, 1.2), spr: pick(heartSprites), star: false });
      }
      if (!reduce) for (var j = 0; j < 4; j++) {
        var a2 = rnd(0, TAU), s2 = rnd(40, 120);
        bursts.push({ x: x, y: y, vx: Math.cos(a2) * s2, vy: Math.sin(a2) * s2, g: 0, s: rnd(8, 16), life: 0, max: rnd(.6, 1.1), rot: 0, vr: 0, spr: starSprite, star: true });
      }
    },
    rain: function (ms) {
      if (reduce) { FX.burst(W / 2, H * .4, 4); return; }
      var end = perf() + (ms || 2800) / 1000;
      (function drop() {
        if (perf() > end) return;
        for (var i = 0; i < 2; i++) bursts.push({ x: rnd(0, W), y: -30, vx: rnd(-20, 20), vy: rnd(60, 160), g: rnd(20, 60), s: rnd(10, 26), life: 0, max: rnd(2.6, 4.2), rot: rnd(-.5, .5), vr: rnd(-1, 1), spr: pick(heartSprites), star: false });
        setTimeout(drop, 70);
      })();
    },
    release: function (n, x, y) {
      n = reduce ? Math.min(n, 3) : n;
      for (var i = 0; i < n; i++) {
        var f = newFly(true, true, (x == null ? W / 2 : x) + rnd(-20, 20), (y == null ? H * .6 : y) + rnd(-20, 20));
        f.ang = -Math.PI / 2 + rnd(-1.3, 1.3); f.speed = rnd(70, 130); f.size = rnd(26, 52); f.born = perf() + rnd(0, .35); flies.push(f);
      }
    },
  };
  window.FX = FX;

  /* initial population (so the page never starts empty) */
  (function seed() {
    var c = cap();
    for (var i = 0; i < c.dust; i++) dust.push(newDust(true));
    for (var j = 0; j < c.hearts; j++) hearts.push(newHeart(true));
    for (var k = 0; k < c.flies; k++) flies.push(newFly(true));
  })();

  /* ------------------------------------------------------------ loop */
  var last = performance.now(), t = 0, running = true;
  document.addEventListener('visibilitychange', function () { running = !document.hidden; last = performance.now(); if (running) requestAnimationFrame(frame); });

  function frame(now) {
    if (!running) return;
    var dt = Math.min((now - last) / 1000, .05); last = now; t += dt;
    ctx.clearRect(0, 0, W, H);
    var c = cap();

    /* dust */
    if (dust.length < c.dust && Math.random() < dt * 6) dust.push(newDust(false));
    for (var i = dust.length - 1; i >= 0; i--) {
      var d = dust[i];
      d.y += d.vy * dt; d.x += Math.sin(t * d.sw + d.ph) * 8 * dt; d.life += dt * .08;
      var tw = .6 + .4 * Math.sin(t * d.tw + d.ph);
      var edge = Math.min(1, d.y / 80, (H - d.y + 30) / 60);
      if (d.y < -20 || (dust.length > c.dust && Math.random() < dt)) { if (dust.length > c.dust) { dust.splice(i, 1); continue; } dust[i] = newDust(false); continue; }
      ctx.globalAlpha = Math.max(0, d.a * tw * Math.max(0, edge));
      ctx.drawImage(d.spr, d.x - d.r, d.y - d.r, d.r * 2, d.r * 2);
    }

    /* stars (finale) */
    while (stars.length < c.stars) stars.push({ x: rnd(0, W), y: rnd(0, H), s: rnd(5, 15), ph: rnd(0, TAU), f: rnd(.6, 2) });
    if (stars.length > c.stars) stars.length = c.stars;
    for (var s = 0; s < stars.length; s++) {
      var st = stars[s];
      ctx.globalAlpha = Math.max(0, (.15 + .5 * Math.abs(Math.sin(t * st.f + st.ph))) * Math.min(1, density));
      ctx.drawImage(starSprite, st.x - st.s, st.y - st.s, st.s * 2, st.s * 2);
    }

    /* hearts */
    if (hearts.length < c.hearts && Math.random() < dt * 1.4) hearts.push(newHeart(false));
    for (var h = hearts.length - 1; h >= 0; h--) {
      var p = hearts[h];
      p.y += p.vy * dt; p.ph += dt * p.sf;
      var px = p.x + Math.sin(p.ph * 2) * p.sw;
      if (p.y < -50) { if (hearts.length > c.hearts) { hearts.splice(h, 1); continue; } hearts[h] = newHeart(false); continue; }
      var fade = Math.min(1, (H - p.y) / 120, (p.y + 50) / 160);
      ctx.globalAlpha = Math.max(0, p.a * fade);
      ctx.save(); ctx.translate(px, p.y); ctx.rotate(p.rot + Math.sin(p.ph * 2) * .2);
      ctx.drawImage(p.spr, -p.s, -p.s, p.s * 2, p.s * 2); ctx.restore();
    }

    /* butterflies */
    var perm = 0; for (var q = 0; q < flies.length; q++) if (!flies[q].temp && !flies[q].leave) perm++;
    if (perm < c.flies && Math.random() < dt * .5) flies.push(newFly(false));
    if (perm > c.flies) { for (var z = 0; z < flies.length; z++) if (!flies[z].temp && !flies[z].leave) { flies[z].leave = true; break; } }
    for (var k = flies.length - 1; k >= 0; k--) {
      var f = flies[k];
      var age = perf() - f.born; if (age < 0) continue;
      f.fadeIn = Math.min(1, f.fadeIn + dt * 1.2);
      if (f.temp && age > 14) f.leave = true;

      // steering
      var wob = Math.sin(t * .9 + f.seed) * 1.1 + Math.sin(t * 2.3 + f.seed * 2) * .8;
      f.ang += wob * dt * (reduce ? .5 : 1);
      var cx = W / 2 - f.x, cy = H / 2 - f.y, out = 90;
      if (f.leave) {
        f.ang = turn(f.ang, Math.atan2(-1, (f.x - W / 2) / W), dt * 1.5);   // drift up and away
        if (f.y < -90 || f.y > H + 90 || f.x < -90 || f.x > W + 90) { flies.splice(k, 1); continue; }
      } else if (f.x < -out || f.x > W + out || f.y < -out || f.y > H + out) {
        f.ang = turn(f.ang, Math.atan2(cy, cx), dt * 2.2);
      }
      // shy of the pointer
      var dx = f.x - pointer.x, dy = f.y - pointer.y, dist = Math.hypot(dx, dy);
      if (dist < 130 && !reduce) { f.ang = turn(f.ang, Math.atan2(dy, dx), dt * 3); f.x += dx / (dist + 1) * 70 * dt * (1 - dist / 130); f.y += dy / (dist + 1) * 70 * dt * (1 - dist / 130); }

      var rate = 7 + 5 * (.5 + .5 * Math.sin(t * .7 + f.seed));
      f.phase += dt * rate * (reduce ? .45 : 1);
      var sp = f.speed * (reduce ? .45 : 1) * (.75 + .25 * Math.sin(f.phase * 2));
      f.x += Math.cos(f.ang) * sp * dt; f.y += Math.sin(f.ang) * sp * dt + Math.sin(f.phase * 2) * 10 * dt;

      drawFly(f);
    }

    /* click / burst hearts */
    for (var b = bursts.length - 1; b >= 0; b--) {
      var u = bursts[b]; u.life += dt;
      if (u.life >= u.max) { bursts.splice(b, 1); continue; }
      u.vy += u.g * dt; u.x += u.vx * dt; u.y += u.vy * dt; u.vx *= (1 - dt * .6); u.rot += u.vr * dt;
      var k2 = u.life / u.max, grow = u.star ? 1 - k2 : Math.min(1, k2 * 6) * (1 - k2 * .25);
      ctx.globalAlpha = Math.max(0, 1 - k2 * k2);
      ctx.save(); ctx.translate(u.x, u.y); ctx.rotate(u.rot);
      var sz = u.s * grow; ctx.drawImage(u.spr, -sz, -sz, sz * 2, sz * 2); ctx.restore();
    }

    ctx.globalAlpha = 1;
    requestAnimationFrame(frame);
  }

  function turn(a, target, k) {
    var d = Math.atan2(Math.sin(target - a), Math.cos(target - a));
    return a + d * Math.min(1, k);
  }

  function drawFly(f) {
    var flap = .22 + .78 * Math.abs(Math.cos(f.phase));
    var sc = f.size / 100;
    ctx.save();
    ctx.globalAlpha = f.a * f.fadeIn;
    ctx.translate(f.x, f.y); ctx.rotate(f.ang + Math.PI / 2); ctx.scale(sc, sc);
    // soft shadow-glow under the wings
    ctx.save(); ctx.scale(flap, 1); ctx.drawImage(f.pal.sprite, 0, -WING_OY, WING_W, WING_H); ctx.restore();
    ctx.save(); ctx.scale(-flap, 1); ctx.drawImage(f.pal.sprite, 0, -WING_OY, WING_W, WING_H); ctx.restore();
    // body + antennae
    ctx.fillStyle = f.pal.body; ctx.strokeStyle = f.pal.body; ctx.lineWidth = 1.4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.ellipse(0, 2, 2.8, 19, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(0, -19, 3.1, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-1, -21); ctx.quadraticCurveTo(-7, -34, -13, -36); ctx.moveTo(1, -21); ctx.quadraticCurveTo(7, -34, 13, -36); ctx.stroke();
    ctx.restore();
  }

  requestAnimationFrame(frame);
})();
