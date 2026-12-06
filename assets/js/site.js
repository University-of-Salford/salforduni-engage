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
