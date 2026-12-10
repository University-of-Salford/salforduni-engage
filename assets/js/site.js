(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Mobile menu
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.textContent = open ? 'Close' : 'Menu';
    });
  }

  // Wordmark opens up once the display font is ready
  var w = document.querySelector('.wordmark');
  if (w) {
    var go = function () { requestAnimationFrame(function () { w.classList.add('open'); }); };
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(go); setTimeout(go, 1200); } else { go(); }
  }

  // Stories carousel buttons
  var car = document.querySelector('.carousel');
  document.querySelectorAll('.car-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!car) return;
      var step = car.querySelector('.story').getBoundingClientRect().width + 20;
      car.scrollBy({ left: step * 2 * Number(b.dataset.dir), behavior: reduce ? 'auto' : 'smooth' });
    });
  });

  // "What we do": image follows the cursor
  var img = document.querySelector('.cursor-img');
  var rows = document.querySelectorAll('.programmes a[data-img]');
  if (img && rows.length && window.matchMedia('(hover: hover)').matches) {
    var x = 0, y = 0, tx = 0, ty = 0, raf;
    var loop = function () {
      x += (tx - x) * (reduce ? 1 : 0.18); y += (ty - y) * (reduce ? 1 : 0.18);
      img.style.left = x + 'px'; img.style.top = y + 'px';
      raf = requestAnimationFrame(loop);
    };
    rows.forEach(function (a) {
      a.addEventListener('mouseenter', function (e) {
        img.src = a.dataset.img; tx = x = e.clientX + 160; ty = y = e.clientY;
        img.classList.add('on'); if (!raf) loop();
      });
      a.addEventListener('mousemove', function (e) { tx = e.clientX + 160; ty = e.clientY; });
      a.addEventListener('mouseleave', function () { img.classList.remove('on'); });
    });
  }

  // Year chart grows when it scrolls into view
  var chart = document.querySelector('.chart');
  if (chart) {
    chart.querySelectorAll('li').forEach(function (li, i) { li.style.setProperty('--i', i); });
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { chart.classList.add('grown'); io.disconnect(); } });
      }, { threshold: 0.3 });
      io.observe(chart);
    } else { chart.classList.add('grown'); }
  }

  // Posts: drop the first image in the body when it repeats the header image
  var body = document.querySelector('.post-body[data-hero]');
  if (body && body.dataset.hero) {
    var first = body.querySelector('.fig img');
    var fig = first && first.closest('.fig');
    if (fig && fig === body.firstElementChild && first.getAttribute('src') === body.dataset.hero) fig.remove();
  }
})();

// The #SciComm Space starfield: every diary post is a star, placed by date (old → new, left → right)
(function () {
  var hero = document.querySelector('.hero');
  var cv = document.querySelector('.starfield');
  var dataEl = document.getElementById('stars-data');
  if (!hero || !cv || !dataEl) return;
  var posts; try { posts = JSON.parse(dataEl.textContent); } catch (e) { return; }
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ctx = cv.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2);
  var tip = document.querySelector('.star-tip'), tipImg = tip.querySelector('img');
  var tipDate = tip.querySelector('.star-tip-date'), tipTitle = tip.querySelector('.star-tip-title');
  var W, H, stars = [], dust = [], mx = -1e4, my = -1e4, px = 0, py = 0, hover = null, t0 = performance.now();
  var minS = Infinity, maxS = -Infinity;
  posts.forEach(function (p) { minS = Math.min(minS, p.s); maxS = Math.max(maxS, p.s); });
  function rand(seed) { var x = Math.sin(seed * 9301 + 49297) * 233280; return x - Math.floor(x); }
  function layout() {
    var r = hero.getBoundingClientRect(); W = r.width; H = r.height;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var mobile = W < 760;
    var x0 = mobile ? W * 0.06 : W * 0.30, x1 = W * 0.97, y0 = H * 0.11, y1 = mobile ? H * 0.50 : H * 0.62;
    var newest = posts.length ? posts[0].s : 0;
    stars = posts.map(function (p, i) {
      var f = (p.s - minS) / Math.max(1, maxS - minS);
      var jx = (rand(i + 1) - .5) * (x1 - x0) * 0.035;
      return { p: p, x: x0 + f * (x1 - x0) + jx, y: y0 + rand(i * 7 + 3) * (y1 - y0),
        r: p.i ? 1.9 + rand(i + 11) * 1.4 : 1.2 + rand(i + 5) * .8, tw: rand(i + 21) * 6.28,
        z: .3 + rand(i + 31) * .7, recent: (newest - p.s) < 3600 * 24 * 120 };
    });
    dust = []; for (var k = 0; k < (mobile ? 70 : 160); k++) dust.push({ x: rand(k + 500) * W, y: rand(k + 900) * H, r: rand(k + 77) * .9 + .2, a: rand(k + 33) * .35 + .08 });
  }
  function draw(now) {
    var t = (now - t0) / 1000;
    ctx.clearRect(0, 0, W, H);
    px += ((mx - W / 2) / W - px) * .05; py += ((my - H / 2) / H - py) * .05;
    var ox = mx > -1e3 ? px * -14 : 0, oy = my > -1e3 ? py * -10 : 0;
    dust.forEach(function (d) { ctx.fillStyle = 'rgba(214,216,255,' + d.a + ')'; ctx.beginPath(); ctx.arc(d.x + ox * .3, d.y + oy * .3, d.r, 0, 6.283); ctx.fill(); });
    // constellations: link each star to its next in time when close
    ctx.lineWidth = 1;
    for (var i = 0; i < stars.length - 1; i++) {
      var a = stars[i], b = stars[i + 1];
      var ax = a.x + ox * a.z, ay = a.y + oy * a.z, bx = b.x + ox * b.z, by = b.y + oy * b.z;
      var dx = ax - bx, dy = ay - by, dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < 140) { ctx.strokeStyle = 'rgba(160,168,255,' + (0.22 * (1 - dist / 140)) + ')'; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke(); }
    }
    hover = null; var best = 18;
    stars.forEach(function (s) {
      var x = s.x + ox * s.z, y = s.y + oy * s.z;
      var d = Math.hypot(x - mx, y - my); if (d < best) { best = d; hover = s; }
      s.sx = x; s.sy = y;
    });
    stars.forEach(function (s) {
      var tw = reduce ? 1 : (.75 + .25 * Math.sin(t * 1.6 + s.tw));
      var r = s.r * (s === hover ? 2.4 : 1);
      var col = s.recent ? '255,79,154' : '255,255,255';
      var g = ctx.createRadialGradient(s.sx, s.sy, 0, s.sx, s.sy, r * 5);
      g.addColorStop(0, 'rgba(' + col + ',' + (.55 * tw) + ')'); g.addColorStop(1, 'rgba(' + col + ',0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(s.sx, s.sy, r * 5, 0, 6.283); ctx.fill();
      ctx.fillStyle = 'rgba(' + col + ',' + (0.95 * tw) + ')'; ctx.beginPath(); ctx.arc(s.sx, s.sy, r, 0, 6.283); ctx.fill();
    });
    // year ticks along the bottom of the star band
    if (W >= 760) {
      ctx.font = '600 11px Archivo, sans-serif'; ctx.fillStyle = 'rgba(214,216,255,.35)';
      var y0 = new Date(minS * 1000).getFullYear(), y1 = new Date(maxS * 1000).getFullYear();
      for (var yr = y0; yr <= y1; yr++) {
        var f = (Date.UTC(yr, 0, 1) / 1000 - minS) / (maxS - minS); if (f < 0 || f > 1) continue;
        var x = W * 0.30 + f * (W * 0.67) + ox * .5; ctx.fillText("’" + String(yr).slice(2), x - 8, H * 0.67);
      }
    }
    if (hover) {
      hero.classList.add('star-hover'); tip.classList.add('on');
      tip.style.left = Math.min(Math.max(hover.sx, 130), W - 130) + 'px'; tip.style.top = hover.sy + 'px'; tip.classList.toggle('below', hover.sy < 260);
      if (tip.dataset.u !== hover.p.u) {
        tip.dataset.u = hover.p.u; tipTitle.textContent = hover.p.t; tipDate.textContent = hover.p.d;
        if (hover.p.i) { tipImg.src = hover.p.i; tip.classList.add('has-img'); } else tip.classList.remove('has-img');
      }
    } else { hero.classList.remove('star-hover'); tip.classList.remove('on'); }
    if (!reduce || mx > -1e3) requestAnimationFrame(draw);
  }
  hero.addEventListener('mousemove', function (e) { var r = hero.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; if (reduce) requestAnimationFrame(draw); });
  hero.addEventListener('mouseleave', function () { mx = my = -1e4; });
  hero.addEventListener('click', function (e) { if (hover && !e.target.closest('a,button')) window.location.href = hover.p.u; });
  window.addEventListener('resize', function () { layout(); if (reduce) requestAnimationFrame(draw); });
  layout(); requestAnimationFrame(draw);
})();
