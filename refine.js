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
    ["#c2e2ff", "#5db2ff", "#eaf6ff", "#2ea8ff"],   /* azure */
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

/* Micro-interactions: tilt+glare, word reveal, count-up, CTA burst */
(function () {
  "use strict";
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced) return;

  /* Word-by-word headline reveal */
  document.querySelectorAll("h1").forEach(function (h) {
    var i = 0;
    Array.prototype.slice.call(h.childNodes).forEach(function (node) {
      if (node.nodeType === 3 && node.textContent.trim()) {
        var frag = document.createDocumentFragment();
        node.textContent.split(/(\s+)/).forEach(function (part) {
          if (!part.trim()) { frag.appendChild(document.createTextNode(part)); return; }
          var s = document.createElement("span");
          s.className = "rf-word"; s.style.setProperty("--i", i++);
          s.textContent = part; frag.appendChild(s);
        });
        h.replaceChild(frag, node);
      } else if (node.nodeType === 1) {
        /* BR/HR/WBR carry no word: giving them .rf-word (display:inline-block)
           kills the break, so the headline wraps by width instead of breaking
           where written. Skip them, no index consumed. */
        if (node.tagName === "BR" || node.tagName === "HR" || node.tagName === "WBR") return;
        node.classList.add("rf-word"); node.style.setProperty("--i", i++);
      }
    });
  });

  /* Tilt + glare on cards that don't already tilt */
  if (window.matchMedia("(hover: hover)").matches) {
    document.querySelectorAll(".card:not(.tilt), .feature, .way").forEach(function (el) {
      el.classList.add("rf-tilt");
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
        el.style.setProperty("--ry", ((px - .5) * 7).toFixed(2) + "deg");
        el.style.setProperty("--rx", ((.5 - py) * 7).toFixed(2) + "deg");
        el.style.setProperty("--mx", (px * 100) + "%");
        el.style.setProperty("--my", (py * 100) + "%");
      });
      el.addEventListener("pointerleave", function () {
        el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg");
      });
    });
  }

  /* Count-up numbers when they scroll into view */
  var nums = document.querySelectorAll(".strip b, .price, .final-score");
  if ("IntersectionObserver" in window && nums.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target, m = el.textContent.match(/([\d,]+(?:\.\d+)?)/);
        if (!m) return;
        var end = parseFloat(m[1].replace(/,/g, "")), pre = el.textContent.slice(0, m.index),
            post = el.textContent.slice(m.index + m[1].length), t0 = null;
        var step = function (t) {
          if (!t0) t0 = t;
          var k = Math.min((t - t0) / 800, 1), e = 1 - Math.pow(1 - k, 3);
          el.textContent = pre + Math.round(end * e).toLocaleString() + post;
          if (k < 1) window.requestAnimationFrame(step);
          else el.classList.add("rf-pop");
        };
        window.requestAnimationFrame(step);
      });
    }, { threshold: .6 });
    nums.forEach(function (n) { io.observe(n); });
  }

  /* Small gold burst when a game actually starts */
  ["btnStart", "startBtn", "ovBtn"].forEach(function (id) {
    var b = document.getElementById(id);
    if (!b) return;
    b.addEventListener("click", function () {
      var r = b.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
      for (var i = 0; i < 26; i++) {
        var d = document.createElement("span");
        var a = Math.random() * Math.PI * 2, v = 34 + Math.random() * 66;
        d.style.cssText = "position:fixed;z-index:120;pointer-events:none;width:5px;height:5px;border-radius:50%;" +
          "left:" + x + "px;top:" + y + "px;background:" + ["#ffe98a", "#e8c15a", "#fff6d8"][i % 3];
        document.body.appendChild(d);
        d.animate([
          { transform: "translate(0,0) scale(1)", opacity: 1 },
          { transform: "translate(" + (Math.cos(a) * v) + "px," + (Math.sin(a) * v - 26) + "px) scale(.2)", opacity: 0 }
        ], { duration: 620 + Math.random() * 260, easing: "cubic-bezier(.22,1,.36,1)" })
          .onfinish = (function (el) { return function () { el.remove(); }; })(d);
      }
    });
  });
})();

/* Standout effects: frosted glow, layered reveal, footer stickers */
(function () {
  "use strict";
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var btns = document.querySelector(".main-btns");
  if (btns && window.matchMedia("(hover: hover)").matches) {
    btns.addEventListener("pointermove", function (e) {
      var r = btns.getBoundingClientRect();
      btns.style.setProperty("--gx", ((e.clientX - r.left) / r.width * 100) + "%");
      btns.style.setProperty("--gy", ((e.clientY - r.top) / r.height * 100) + "%");
    });
  }

  if (!reduced && "IntersectionObserver" in window) {
    var layers = document.querySelectorAll(".card, .feature, .way");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("rf-in"); io.unobserve(en.target); }
      });
    }, { threshold: .18 });
    layers.forEach(function (el) {
      if (el.getBoundingClientRect().top > window.innerHeight * .92) {
        el.classList.add("rf-layer"); io.observe(el);
      }
    });
  }

  var footer = document.querySelector("footer");
  if (footer && !footer.querySelector(".rf-sticker")) {
    footer.style.paddingBottom = "76px";
    [["?", "6%", "-8deg", ""], ["One why a day", "30%", "4deg", "cream"],
     ["Oddservable", "58%", "-3deg", ""], ["?", "84%", "7deg", "azure"]].forEach(function (cfg) {
      var s = document.createElement("span");
      s.className = "rf-sticker " + cfg[3];
      s.textContent = cfg[0];
      s.style.left = cfg[1]; s.style.bottom = "18px";
      s.style.setProperty("--rot", cfg[2]);
      s.setAttribute("aria-hidden", "true");
      footer.appendChild(s);
      s.addEventListener("pointerdown", function (e) {
        s.setPointerCapture(e.pointerId);
        var fr = footer.getBoundingClientRect(), sr = s.getBoundingClientRect();
        var dx = e.clientX - sr.left, dy = e.clientY - sr.top;
        var move = function (ev) {
          s.style.left = Math.max(0, Math.min(ev.clientX - fr.left - dx, fr.width - sr.width)) + "px";
          s.style.top = Math.max(0, Math.min(ev.clientY - fr.top - dy, fr.height - sr.height)) + "px";
          s.style.bottom = "auto";
        };
        var up = function () {
          s.removeEventListener("pointermove", move);
          s.removeEventListener("pointerup", up);
        };
        s.addEventListener("pointermove", move);
        s.addEventListener("pointerup", up);
      });
    });
  }
})();

/* Before/after divider on the homepage hero photo */
(function () {
  "use strict";
  var photo = document.getElementById("photo");
  if (!photo || photo.closest(".rf-ba")) return;
  var wrap = document.createElement("div");
  wrap.className = "rf-ba";
  photo.parentNode.insertBefore(wrap, photo);
  wrap.appendChild(photo);
  var top = document.createElement("img");
  top.className = "rf-ba-top"; top.alt = ""; top.setAttribute("aria-hidden", "true");
  top.src = photo.src;
  wrap.appendChild(top);
  [["left", "Sunlight in"], ["right", "Azure survives"]].forEach(function (cfg) {
    var t = document.createElement("span");
    t.className = "rf-ba-tag " + cfg[0]; t.textContent = cfg[1];
    wrap.appendChild(t);
  });
  var line = document.createElement("div"); line.className = "rf-ba-line"; wrap.appendChild(line);
  var knob = document.createElement("div"); knob.className = "rf-ba-knob";
  knob.textContent = "↔"; knob.setAttribute("aria-hidden", "true"); wrap.appendChild(knob);
  var range = document.createElement("input");
  range.type = "range"; range.min = 4; range.max = 96; range.value = 50;
  range.setAttribute("aria-label", "Drag to compare sunlight entering the ocean with the azure that survives");
  wrap.appendChild(range);
  var set = function (v) { wrap.style.setProperty("--split", v + "%"); };
  range.addEventListener("input", function () { set(range.value); });
  new MutationObserver(function () { top.src = photo.src; })
    .observe(photo, { attributes: true, attributeFilter: ["src"] });
})();

/* Image accordion of episode covers, above the feature cards */
(function () {
  "use strict";
  var features = document.querySelector(".features");
  if (!features || document.querySelector(".rf-acc")) return;
  var items = null;
  try {
    if (typeof episodes !== "undefined" && episodes.length) {
      items = episodes.slice(-10).reverse();
    }
  } catch (e) { items = null; }
  if (!items) items = [
    ["Why is the ocean blue?", "why-is-the-ocean-blue", "63AqtryLSuA"],
    ["Why is the sky blue?", "why-is-the-sky-blue", "0Wy6eH4PsGI"],
    ["Why does El Niño change winter?", "why-does-el-nino-change-winter", "E4PudNemVbI"],
    ["Sharks are older than trees", "sharks-are-older-than-trees", "fQbWUlJMUk0"],
    ["Cleopatra and the iPhone", "cleopatra-lived-closer-to-the-iphone-than-to-the-great-pyramid", "h002gdJu1jw"]
  ];
  var head = document.createElement("p");
  head.className = "rf-acc-head"; head.textContent = "Hover a cover — it opens";
  var acc = document.createElement("div");
  acc.className = "rf-acc";
  items.forEach(function (it, i) {
    var a = document.createElement("a");
    a.href = "https://oddservable.com/episodes/" + it[1] + "/";
    if (i === 0) a.className = "open";
    var img = document.createElement("img");
    img.src = "/assets/thumbs/" + it[2] + ".jpg";
    img.alt = it[0]; img.loading = "lazy";
    var s = document.createElement("span"); s.textContent = it[0];
    a.appendChild(img); a.appendChild(s); acc.appendChild(a);
    a.addEventListener("pointerenter", function () {
      acc.querySelectorAll("a").forEach(function (x) { x.classList.remove("open"); });
      a.classList.add("open");
    });
  });
  features.parentNode.insertBefore(head, features);
  features.parentNode.insertBefore(acc, features);
})();

/* Holographic sheen follows the cursor */
(function () {
  "use strict";
  if (!window.matchMedia("(hover: hover)").matches) return;
  document.querySelectorAll(".feature, .way, .shop-card").forEach(function (el) {
    el.addEventListener("pointermove", function (e) {
      var r = el.getBoundingClientRect();
      el.style.setProperty("--hx", ((e.clientX - r.left) / r.width * 100) + "%");
      el.style.setProperty("--hy", ((e.clientY - r.top) / r.height * 100) + "%");
    });
  });
})();

/* Text roll on main buttons and nav links */
(function () {
  "use strict";
  document.querySelectorAll(".main-btn, .site-nav a, .merch-nav a").forEach(function (el) {
    var node = Array.prototype.find.call(el.childNodes, function (n) {
      return n.nodeType === 3 && n.textContent.trim().length > 1;
    });
    if (!node) return;
    var text = node.textContent.trim();
    var roll = document.createElement("span");
    roll.className = "rf-roll";
    roll.innerHTML = "<i></i><i aria-hidden=\"true\"></i>";
    roll.children[0].textContent = text;
    roll.children[1].textContent = text;
    el.replaceChild(roll, node);
  });
})();

/* Split-flap board cycling the promise, above the cover accordion */
(function () {
  "use strict";
  var head = document.querySelector(".rf-acc-head");
  if (!head || document.querySelector(".rf-flap")) return;
  var phrases = ["ONE WHY A DAY", "WHY IS THE SKY BLUE", "WHY MIRRORS FOG UP", "SHARKS BEAT TREES", "ONE WHY A DAY"];
  var board = document.createElement("div");
  board.className = "rf-flap";
  board.setAttribute("aria-label", "One why a day");
  head.parentNode.insertBefore(board, head);
  var width = Math.max.apply(null, phrases.map(function (p) { return p.length; }));
  var cells = [];
  for (var i = 0; i < width; i++) {
    var b = document.createElement("b");
    b.textContent = " ";
    board.appendChild(b); cells.push(b);
  }
  var idx = 0;
  var show = function (phrase) {
    var pad = Math.floor((width - phrase.length) / 2);
    cells.forEach(function (cell, i) {
      var ch = phrase[i - pad] || " ";
      if (cell.textContent === ch) return;
      setTimeout(function () {
        cell.classList.remove("flip"); void cell.offsetWidth;
        cell.classList.add("flip");
        cell.textContent = ch;
        cell.classList.toggle("gold", ch === "?");
      }, i * 34);
    });
  };
  show(phrases[0]);
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    setInterval(function () { idx = (idx + 1) % phrases.length; show(phrases[idx]); }, 4200);
  }
})();

/* Warped grid: points lean toward the cursor and spring back */
(function () {
  "use strict";
  var hero = document.querySelector(".hero");
  if (!hero || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var canvas = document.createElement("canvas");
  canvas.className = "rf-warp"; canvas.setAttribute("aria-hidden", "true");
  hero.insertBefore(canvas, hero.firstChild);
  var ctx = canvas.getContext("2d");
  var pts = [], mx = -9999, my = -9999, W = 0, H = 0, raf = null;
  var GAP = 46;
  function build() {
    W = hero.clientWidth; H = hero.clientHeight;
    canvas.width = W; canvas.height = H;
    pts = [];
    for (var y = GAP / 2; y < H; y += GAP)
      for (var x = GAP / 2; x < W; x += GAP)
        pts.push({ x: x, y: y, ox: x, oy: y });
  }
  function frame(t) {
    ctx.clearRect(0, 0, W, H);
    var pulse = 1 + Math.sin(t / 1400) * .12;
    pts.forEach(function (p) {
      var dx = mx - p.ox, dy = my - p.oy;
      var d = Math.hypot(dx, dy) || 1;
      var pull = Math.max(0, 1 - d / 220) * 26 * pulse;
      p.x += ((p.ox + dx / d * pull) - p.x) * .08;
      p.y += ((p.oy + dy / d * pull) - p.y) * .08;
      var near = Math.max(0, 1 - d / 220);
      ctx.beginPath();
      ctx.arc(p.x, p.y, 1.1 + near * 1.8, 0, 6.2832);
      ctx.fillStyle = near > .05
        ? "rgba(255,233,138," + (.25 + near * .65) + ")"
        : "rgba(241,196,95,.20)";
      ctx.fill();
    });
    raf = requestAnimationFrame(frame);
  }
  build();
  raf = requestAnimationFrame(frame);
  hero.addEventListener("pointermove", function (e) {
    var r = hero.getBoundingClientRect();
    mx = e.clientX - r.left; my = e.clientY - r.top;
  });
  hero.addEventListener("pointerleave", function () { mx = my = -9999; });
  window.addEventListener("resize", build);
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { cancelAnimationFrame(raf); raf = null; }
    else if (!raf) raf = requestAnimationFrame(frame);
  });
})();

/* One big accent: oversized gold ? at the foot of every page */
(function () {
  "use strict";
  var footer = document.querySelector("footer");
  if (!footer || footer.querySelector(".rf-bigaccent")) return;
  var big = document.createElement("span");
  big.className = "rf-bigaccent";
  big.textContent = "?";
  big.setAttribute("aria-hidden", "true");
  footer.insertBefore(big, footer.firstChild);
})();

/* Reading progress bar on long episode pages */
(function () {
  "use strict";
  if (!/\/episodes\/[^/]+\//.test(location.pathname)) return;
  var bar = document.createElement("div");
  bar.className = "rf-progress"; bar.setAttribute("aria-hidden", "true");
  document.body.appendChild(bar);
  var update = function () {
    var max = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = (max > 0 ? Math.min(100, window.scrollY / max * 100) : 0) + "%";
  };
  window.addEventListener("scroll", update, { passive: true });
  update();
})();
