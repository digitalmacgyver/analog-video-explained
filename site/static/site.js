// Three small helpers: jump to an act of the video, sort a table, and mark
// the section being read in the list beside the article. No dependencies.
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
  var links = Array.prototype.slice.call(document.querySelectorAll(".rail a"));
  var marks = links.map(function (a) {
    return { link: a, target: document.getElementById(a.getAttribute("href").slice(1)) };
  }).filter(function (m) { return m.target; });
  if (marks.length) {
    var waiting = false;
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
    };
    window.addEventListener("scroll", function () {
      if (!waiting) { waiting = true; window.requestAnimationFrame(mark); }
    }, { passive: true });
    window.addEventListener("resize", mark);
    mark();
  }

  // The opening clip on the home page plays only for readers who have not asked for less motion.
  var hero = document.querySelector("video[data-quiet-loop]");
  if (hero && window.matchMedia && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    hero.muted = true;
    var started = hero.play();
    if (started && started.catch) started.catch(function () {});
  }
})();
