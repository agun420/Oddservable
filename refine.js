/* Oddservable refinement behaviours (Dec 12, 2026)
   - Sticky ribbon condenses once you scroll.
   - Pulling the light fires a small firework in the light's colour.
   - The pull cord works from the keyboard. */
(function () {
  "use strict";
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Ribbon / header condense on scroll */
  var bars = document.querySelectorAll(".soc-ribbon, header.topbar, body > header, .topbar");
  if (bars.length) {
    var ticking = false;
    var onScroll = function () {
      var y = window.scrollY || 0;
      bars.forEach(function (b) { b.classList.toggle("rf-scrolled", y > 24); });
      ticking = false;
    };
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
    }, { passive: true });
    onScroll();
  }

  /* Firework on pull */
  var pull = document.getElementById("pullLight");
  if (!pull) return;
  pull.setAttribute("tabindex", "0");
  pull.addEventListener("keydown", function (e) {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pull.click(); }
  });
  if (reduced) return;

  var palettes = [
    ["#ffe98a", "#e8c15a", "#fff6d8", "#c9962a"],   /* gold */
    ["#bfe3ff", "#5db2ff", "#eaf6ff", "#2ea8ff"],   /* azure */
    ["#ffd2a8", "#ff9a4d", "#fff0dd", "#e06a1e"],   /* ember */
    ["#e8e2d2", "#c9c2ae", "#ffffff", "#9a927c"]    /* off */
  ];
  var canvas = null, ctx = null, parts = [], raf = null;

  function ensureCanvas() {
    if (canvas) return;
    canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    canvas.style.cssText = "position:fixed;inset:0;z-index:120;pointer-events:none";
    document.body.appendChild(canvas);
    ctx = canvas.getContext("2d");
  }
  function size() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function burst(x, y, colours, count, power) {
    for (var i = 0; i < count; i++) {
      var a = Math.random() * Math.PI * 2;
      var v = (0.25 + Math.random() * 0.75) * power;
      parts.push({
        x: x, y: y,
        vx: Math.cos(a) * v, vy: Math.sin(a) * v - power * 0.35,
        life: 1, decay: 0.008 + Math.random() * 0.012,
        r: 1.2 + Math.random() * 2.2,
        c: colours[(Math.random() * colours.length) | 0]
      });
    }
  }
  function frame() {
    ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);
    ctx.globalCompositeOperation = "lighter";
    parts = parts.filter(function (p) { return p.life > 0; });
    parts.forEach(function (p) {
      p.x += p.vx; p.y += p.vy;
      p.vx *= 0.985; p.vy = p.vy * 0.985 + 0.045;
      p.life -= p.decay;
      ctx.globalAlpha = Math.max(p.life, 0);
      ctx.fillStyle = p.c;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
    });
    ctx.globalAlpha = 1;
    if (parts.length) { raf = window.requestAnimationFrame(frame); }
    else { raf = null; ctx.clearRect(0, 0, window.innerWidth, window.innerHeight); }
  }
  function fire() {
    /* The pull script cycles the mode on the same click; read it after. */
    window.setTimeout(function () {
      var mode = 0;
      try { mode = parseInt(window.localStorage.getItem("oddPullLight") || "0", 10) || 0; } catch (e) {}
      var colours = palettes[mode % palettes.length];
      ensureCanvas(); size();
      var bulb = pull.querySelector(".bulb");
      var r = (bulb || pull).getBoundingClientRect();
      var x = Math.min(r.left + r.width / 2, window.innerWidth - 70), y = r.top + r.height / 2 + 46;
      burst(x, y, colours, 110, 7);
      window.setTimeout(function () { burst(x - 46, y + 26, colours, 42, 3.6); }, 130);
      window.setTimeout(function () { burst(x + 40, y + 44, colours, 34, 3.1); }, 240);
      if (!raf) raf = window.requestAnimationFrame(frame);
    }, 230);
  }
  pull.addEventListener("click", fire);
  window.addEventListener("resize", function () { if (canvas) size(); });
})();
