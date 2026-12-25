// Small helpers: jump to an act of the video, sort a table, mark the section
// being read in the list beside the article, and read a chart under the pointer.
// No dependencies.
(function () {
  "use strict";

  // Act buttons under the video.
  document.querySelectorAll("figure.video").forEach(function (fig) {
    var video = fig.querySelector("video");
    if (!video) return;
    fig.querySelectorAll(".acts button").forEach(function (button) {
      button.addEventListener("click", function () {
        var t = parseFloat(button.dataset.t);
        var seek = function () { video.currentTime = t; video.play(); };
        if (video.readyState >= 1) seek();
        else { video.addEventListener("loadedmetadata", seek, { once: true }); video.load(); }
      });
    });
  });

  // Tables marked sortable: click a heading to sort by it, again to reverse.
  document.querySelectorAll("table.sortable").forEach(function (table) {
    var heads = table.tHead ? Array.prototype.slice.call(table.tHead.rows[table.tHead.rows.length - 1].cells) : [];
    heads.forEach(function (th, col) {
      if (!th.dataset.sort) return;
      th.tabIndex = 0;
      th.setAttribute("role", "button");
      var sort = function () {
        var down = th.getAttribute("aria-sort") === "ascending";
        heads.forEach(function (h) { h.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", down ? "descending" : "ascending");
        var body = table.tBodies[0];
        var rows = Array.prototype.slice.call(body.rows);
        var key = function (row) {
          var cell = row.cells[col];
          var v = cell.dataset.v !== undefined ? cell.dataset.v : cell.textContent.trim();
          return th.dataset.sort === "num" ? parseFloat(v) : v.toLowerCase();
        };
        rows.sort(function (a, b) {
          var x = key(a), y = key(b);
          return (x < y ? -1 : x > y ? 1 : 0) * (down ? -1 : 1);
        });
        rows.forEach(function (row) { body.appendChild(row); });
      };
      th.addEventListener("click", sort);
      th.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sort(); }
      });
    });
  });

  // The list beside the article follows the reader down the page: the section
  // marked is the last one whose heading has passed the top third of the window.
  var links = Array.prototype.slice.call(document.querySelectorAll(".rail-toc a"));
  var marks = links.map(function (a) {
    return { link: a, target: document.getElementById(a.getAttribute("href").slice(1)) };
  }).filter(function (m) { return m.target; });
  if (marks.length) {
    var waiting = false, marked = null;
    var list = document.querySelector(".rail-scroll");
    var mark = function () {
      waiting = false;
      var line = window.innerHeight / 3, current = null;
      marks.forEach(function (m) {
        if (m.target.getBoundingClientRect().top <= line) current = m;
      });
      var atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
      if (atEnd) current = marks[marks.length - 1];
      marks.forEach(function (m) {
        if (m === current) m.link.setAttribute("aria-current", "true");
        else m.link.removeAttribute("aria-current");
      });
      // The list scrolls by itself, so it is moved to keep the marked section in it.
      if (current && current !== marked && list) {
        var at = current.link.getBoundingClientRect(), box = list.getBoundingClientRect();
        if (at.top < box.top || at.bottom > box.bottom) list.scrollTop += at.top - box.top - (box.height - at.height) / 2;
      }
      marked = current;
    };
    window.addEventListener("scroll", function () {
      if (!waiting) { waiting = true; window.requestAnimationFrame(mark); }
    }, { passive: true });
    window.addEventListener("resize", mark);
    mark();
  }

  // Charts. One small box shows the figures under the pointer or the keyboard's place;
  // everything it shows is also in the table under the chart.
  var tipBox = function (host) {
    var box = host.querySelector(".chart-tip");
    if (!box) { box = document.createElement("div"); box.className = "chart-tip"; box.hidden = true; host.appendChild(box); }
    return box;
  };
  var fillTip = function (box, head, rows, note) {
    box.textContent = "";
    var h = document.createElement("div"); h.className = "tip-head"; h.textContent = head; box.appendChild(h);
    if (note) { var n = document.createElement("div"); n.className = "tip-note"; n.textContent = note; box.appendChild(n); }
    rows.forEach(function (r) {
      var row = document.createElement("div"); row.className = "tip-row";
      var key = document.createElement("span"); key.className = "tip-key " + r[0];
      var value = document.createElement("span"); value.className = "tip-value"; value.textContent = r[1];
      var name = document.createElement("span"); name.className = "tip-name"; name.textContent = r[2];
      row.appendChild(key); row.appendChild(value); row.appendChild(name); box.appendChild(row);
    });
    box.hidden = false;
  };
  var placeTip = function (box, host, x, y) {
    var room = host.clientWidth, w = box.offsetWidth;
    box.style.left = Math.max(0, x + 14 + w > room ? x - 14 - w : x + 14) + "px";
    box.style.top = Math.max(0, y) + "px";
  };

  // Line charts: a hairline snaps to the nearest measured frequency and every line is read there.
  document.querySelectorAll(".chart-panel svg[data-chart]").forEach(function (svg) {
    var d = JSON.parse(svg.dataset.chart), host = svg.parentNode, box = tipBox(host);
    var hair = svg.querySelector(".crosshair"), dots = svg.querySelectorAll(".dot.follow");
    var grid = d.series[0].points, at = -1;
    var show = function (i) {
      at = Math.max(0, Math.min(grid.length - 1, i));
      var rect = svg.getBoundingClientRect(), frame = host.getBoundingClientRect(), scale = rect.width / d.w;
      var px = d.x0 + (grid[at][0] - d.min) / (d.max - d.min) * (d.x1 - d.x0);
      hair.setAttribute("x1", px); hair.setAttribute("x2", px); hair.setAttribute("visibility", "visible");
      var rows = d.series.map(function (s, n) {
        var db = s.points[at][1], py = d.y0 + (d.hi - Math.max(db, d.lo)) / (d.hi - d.lo) * (d.y1 - d.y0);
        dots[n].setAttribute("cx", px); dots[n].setAttribute("cy", py); dots[n].setAttribute("visibility", "visible");
        return [s.cls, (db > 0 ? "+" : db < 0 ? "\u2212" : "") + Math.abs(db).toFixed(1) + " dB", s.name];
      });
      fillTip(box, grid[at][0].toFixed(2) + " MHz", rows);
      var x = px * scale + rect.left - frame.left, top = rect.top - frame.top + d.y0 * scale;
      if (host.clientWidth < 420) {   // a small plot: the box goes above it, over the legend it repeats
        box.style.left = Math.max(0, Math.min(host.clientWidth - box.offsetWidth, x - box.offsetWidth / 2)) + "px";
        box.style.top = (top - box.offsetHeight - 4) + "px";
      } else placeTip(box, host, x, top);
    };
    var hide = function () {
      at = -1; box.hidden = true; hair.setAttribute("visibility", "hidden");
      dots.forEach(function (dot) { dot.setAttribute("visibility", "hidden"); });
    };
    svg.addEventListener("pointermove", function (e) {
      var rect = svg.getBoundingClientRect();
      var mhz = d.min + ((e.clientX - rect.left) * d.w / rect.width - d.x0) / (d.x1 - d.x0) * (d.max - d.min);
      var best = 0;
      grid.forEach(function (p, i) { if (Math.abs(p[0] - mhz) < Math.abs(grid[best][0] - mhz)) best = i; });
      show(best);
    });
    svg.addEventListener("pointerleave", hide);
    svg.addEventListener("focus", function () { if (at < 0) show(Math.round(grid.length / 2)); });
    svg.addEventListener("blur", hide);
    svg.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { e.preventDefault(); show(at - 1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); show(at + 1); }
      else if (e.key === "Escape") hide();
    });
  });

  // Rows of marks: the whole row is the target.
  document.querySelectorAll(".dot-rows .row[data-tip]").forEach(function (row) {
    var host = row.parentNode, box = tipBox(host), tip = JSON.parse(row.dataset.tip);
    var show = function () {
      fillTip(box, tip.head, tip.rows, tip.note);
      var track = row.querySelector(".track");
      placeTip(box, host, track.offsetLeft + track.offsetWidth / 2, row.offsetTop + row.offsetHeight);
    };
    var hide = function () { box.hidden = true; };
    row.addEventListener("pointerenter", show); row.addEventListener("pointerleave", hide);
    row.addEventListener("focus", show); row.addEventListener("blur", hide);
  });

  // Device names on the evaluation's pages. Each carries the key of a box that lists the settings of
  // that capture. The boxes are in the page, hidden, so a screen reader hears one as the name's
  // description; here one floating card shows a copy on hover, on a tap and at the keyboard's place.
  // The pointer can move onto the card and follow its link without the card going. A second tap on
  // the name puts it away, and so does Escape. At the keyboard, Enter on a name opens its card, and
  // Enter again follows the card's link (the card is outside the page's order of tab stops).
  var devs = document.querySelectorAll(".dev[data-tip]");
  if (devs.length) {
    var card = document.createElement("div");
    card.className = "chart-tip dev-tip"; card.hidden = true; card.setAttribute("aria-hidden", "true");
    document.body.appendChild(card);
    var shown = null, timer = 0, byTouch = false, wasShown = false, onCard = false;
    var close = function () { clearTimeout(timer); card.hidden = true; shown = null; };
    var later = function () { clearTimeout(timer); timer = setTimeout(close, 180); };
    var open = function (el) {
      var from = document.getElementById("tip-" + el.dataset.tip);
      if (!from) return;
      clearTimeout(timer);
      card.innerHTML = from.innerHTML;
      card.querySelectorAll("a").forEach(function (a) { a.tabIndex = -1; });   // the page's own text has these links
      card.hidden = false; shown = el;
      var r = el.getBoundingClientRect();           // of every line, where a long name runs onto a second
      var w = card.offsetWidth, h = card.offsetHeight, page = document.documentElement.clientWidth;
      var left = Math.max(8, Math.min(r.left, page - w - 8));
      var below = r.bottom + 6, above = r.top - h - 6;
      var top = below + h > window.innerHeight && above > 0 ? above : below;
      // In a table the names are a column, and a card under one would lie over the next: it goes beside
      // the name instead, where there is room, so the pointer can run down the column from card to card.
      if (el.closest("th[scope=row]") && r.right + 12 + w <= page - 8) {
        left = r.right + 12;
        top = Math.max(8, Math.min(r.top - 8, window.innerHeight - h - 8));
      }
      card.style.left = (left + window.scrollX) + "px";
      card.style.top = (top + window.scrollY) + "px";
    };
    devs.forEach(function (el) {
      el.addEventListener("pointerenter", function (e) { if (e.pointerType !== "touch") open(el); });
      el.addEventListener("pointerleave", function (e) { if (e.pointerType !== "touch") later(); });
      el.addEventListener("focus", function () { open(el); });
      // A press on the card takes the keyboard's place from the name. The card stays for it.
      el.addEventListener("blur", function (e) { if (!onCard && !card.contains(e.relatedTarget)) close(); });
      // A tap gives a name the keyboard's place first, which opens its card, and only then is a click.
      // So what a tap does goes by how things stood when the finger came down, not by how they stand now.
      el.addEventListener("click", function () { if (byTouch && wasShown) close(); else open(el); });
      el.addEventListener("keydown", function (e) {
        if (e.key !== "Enter") return;
        var link = shown === el ? card.querySelector("a[href]") : null;
        if (link) link.click(); else open(el);
      });
    });
    card.addEventListener("pointerenter", function () { onCard = true; clearTimeout(timer); });
    card.addEventListener("pointerleave", function () { onCard = false; later(); });
    card.addEventListener("click", function (e) { if (e.target.closest("a")) { onCard = false; later(); } });
    card.addEventListener("focusout", function (e) {
      if (!card.contains(e.relatedTarget) && e.relatedTarget !== shown) later();
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    document.addEventListener("pointerdown", function (e) {
      byTouch = e.pointerType === "touch";
      var on = e.target.closest ? e.target.closest(".dev[data-tip]") : null;
      wasShown = !!on && shown === on;
      onCard = card.contains(e.target);
      if (shown && on !== shown && !onCard) close();
    });
  }

  // The opening clip on the home page plays only for readers who have not asked for less motion.
  var hero = document.querySelector("video[data-quiet-loop]");
  if (hero && window.matchMedia && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    hero.muted = true;
    var started = hero.play();
    if (started && started.catch) started.catch(function () {});
  }
})();
