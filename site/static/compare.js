/* The comparison of two recordings side by side (the pages of Part 2 that compare recordings of a tape).

   Each side is a small video of the same pictures. This keeps the two on the same picture: one set of
   controls plays, stops and steps both, and whichever recording a side is changed to takes up where the
   other side is. Without this script each video still plays by its own controls.

   Where the clips are whole pictures there are three views: the two beside each other, one picture that
   is the left recording up to a line and the right one beyond it, and one recording in the other's place.
   In the last two both videos lie in the same place on the page and both go on playing.

   `picture` is the one record of where the comparison is. A video's own clock is believed only while
   that video is ready: one that is fetching a new recording, or finding its place, is waited for. */
(function () {
  "use strict";
  var root = document.querySelector("[data-compare]");
  if (!root) return;
  var data = JSON.parse(root.querySelector(".compare-data").textContent);
  var byId = Object.create(null);     // so that no word in an address is taken for a recording
  data.clips.forEach(function (clip, i) { clip.at = i; byId[clip.id] = clip; });
  var fps = data.fps, frames = data.frames;
  var sides = {};
  ["left", "right"].forEach(function (name) {
    var panel = root.querySelector('.compare-panel[data-side="' + name + '"]');
    sides[name] = {
      name: name,
      select: root.querySelector('select[data-side="' + name + '"]'),
      now: root.querySelector('.compare-side[data-side="' + name + '"] .compare-now'),
      video: panel.querySelector("video"),
      deck: panel.querySelector(".compare-deck"),
      path: panel.querySelector(".compare-path"),
      file: panel.querySelector(".compare-file")
    };
  });
  var A = sides.left.video, B = sides.right.video;
  var bar = root.querySelector(".compare-bar");
  var playButton = bar.querySelector("[data-play]");
  var scrub = bar.querySelector(".compare-scrub");
  var at = bar.querySelector(".compare-at");
  var speed = bar.querySelector("[data-speed]");
  var playing = false;
  var picture = data.still;   // the picture both sides are meant to show, counted from 0: at first the freeze frame
  var stage = root.querySelector(".compare-stage");
  var viewSelect = bar.querySelector("[data-view]");      // only where the clips are whole pictures
  var wipe = bar.querySelector("[data-wipe]");
  var flip = bar.querySelector("[data-flip]");
  var line = root.querySelector(".compare-line");
  var which = root.querySelector(".compare-which");
  var view = "side", shown = "left", dragging = false;

  [A, B].forEach(function (video) {
    video.removeAttribute("controls");      // the bar below works both at once
    video.muted = true;
    video.loop = false;
    video.fetching = false;                 // true from the moment a side is given another recording until it is in place
  });
  bar.hidden = false;
  root.classList.add("is-live");

  function timeOf(n) { return (n + 0.5) / fps; }          // the middle of a picture's time, so rounding cannot miss it
  function pictureAt(video) { return Math.max(0, Math.min(frames - 1, Math.floor(video.currentTime * fps + 1e-6))); }
  function ready(video) { return video.readyState >= 3 && !video.seeking && !video.fetching && !video.error; }
  function start(video) { var asked = video.play(); if (asked && asked.catch) asked.catch(function () {}); }

  function show() {
    var words = "picture " + (picture + 1) + " of " + frames;
    scrub.value = String(picture + 1);
    scrub.setAttribute("aria-valuetext", words);
    at.textContent = words;
    playButton.textContent = playing ? "Pause" : "Play";
    playButton.setAttribute("aria-pressed", playing ? "true" : "false");
  }

  function seek(n) {
    picture = Math.max(0, Math.min(frames - 1, n));
    [A, B].forEach(function (video) {
      // a side that is fetching a recording goes to `picture` by itself once it can
      if (video.readyState >= 1 && !video.fetching) video.currentTime = timeOf(picture);
    });
    show();
  }

  function pause() {
    playing = false;
    A.pause(); B.pause();
    seek(picture);            // stop both on one picture: the last one both were on
  }

  function play() {
    if (A.error || B.error) return;         // the side that failed says so; there is nothing to keep in step
    playing = true;
    show();
    requestAnimationFrame(tick);
  }

  /* While playing: both run only when both can. The left one keeps the time, and the right one is pulled
     to it if they ever part by more than a picture. */
  function tick() {
    if (!playing) return;
    if (ready(A) && ready(B)) {
      if (A.ended || B.ended || A.currentTime >= frames / fps - 0.5 / fps) {
        A.pause(); B.pause();                 // the end: both start again together
        seek(0);
      } else {
        if (Math.abs(B.currentTime - A.currentTime) > 1.5 / fps) B.currentTime = A.currentTime;
        if (A.paused) start(A);
        if (B.paused) start(B);
        picture = pictureAt(A);
      }
    } else {
      [A, B].forEach(function (video) {
        if (ready(video)) { if (!video.paused) video.pause(); }      // the side that can run waits for the other
        // Some browsers fetch no pictures until a video is asked to play: ask the side that is waited for.
        else if (!video.fetching && !video.seeking && !video.error && video.readyState >= 1 && video.paused) start(video);
      });
    }
    show();
    requestAnimationFrame(tick);
  }

  function setRate() {
    var rate = parseFloat(speed.value) || 1;
    A.playbackRate = rate; B.playbackRate = rate;
  }

  /* Put a recording on a side. It starts on the picture the other side is on. */
  function put(side, id, quiet) {
    var clip = byId[id];
    if (!clip) return;
    var s = sides[side];
    s.select.value = id;
    s.now.textContent = ": " + clip.deck;
    s.deck.textContent = clip.deck;
    s.path.textContent = clip.path;
    s.path.dataset.tip = "rec-" + clip.id;            /* the box of settings this name opens (site.js shows it) */
    s.path.setAttribute("aria-describedby", "tip-rec-" + clip.id);
    s.file.innerHTML = "";
    var whole = data.kind === "whole";
    if (whole) s.file.appendChild(document.createTextNode("Clip of " + clip.mb + " MB. Whole pictures: "));
    clip.stills.forEach(function (still, i) {          // [what the link says, where the picture is]
      if (i) s.file.appendChild(document.createTextNode(", "));
      var link = document.createElement("a");
      link.href = still[1];
      link.textContent = still[0];
      s.file.appendChild(link);
    });
    if (!whole) s.file.appendChild(document.createTextNode(", clip of " + clip.mb + " MB"));
    s.video.setAttribute("aria-label", data.what + clip.deck + data.join + clip.path);
    if (s.video.getAttribute("data-id") !== id) {
      s.video.setAttribute("data-id", id);
      s.video.fetching = true;              // until it has found `picture` (see the listeners below)
      s.video.poster = clip.still;
      s.video.src = clip.video;
      s.video.load();
    }
    if (!quiet) remember();
  }

  /* A side that cannot be fetched says so, and nothing waits for it. */
  function failed(side) {
    var s = sides[side];
    s.video.fetching = false;
    s.video.removeAttribute("data-id");     // so that coming back to this recording fetches it afresh
    if (playing) { playing = false; A.pause(); B.pause(); }
    s.file.textContent = "This clip could not be fetched. Choose another recording, or load the page again.";
    show();
  }

  function chosen(side) { return sides[side].select.value; }

  /* The address keeps the pair, so a comparison can be sent to someone. */
  function remember() {
    if (!window.history || !history.replaceState) return;
    var url = new URL(window.location.href);
    url.searchParams.set("left", chosen("left"));
    url.searchParams.set("right", chosen("right"));
    if (view === "side") url.searchParams.delete("view"); else url.searchParams.set("view", view);
    history.replaceState(null, "", url.pathname + url.search + url.hash);
  }

  /* The views of whole pictures. In "wipe" the right recording is cut away to the left of the line; in
     "flip" the recording that is not shown is made clear, and it goes on playing underneath. */
  function show_(side) {
    shown = side;
    root.setAttribute("data-show", side);
    if (which) which.textContent = side === "left" ? "Left" : "Right";
    if (flip) flip.setAttribute("aria-label", "Show the " + (side === "left" ? "right" : "left") + " recording in place of the " + side + " one");
  }

  function setWipe(share) {
    share = Math.max(0, Math.min(100, share));
    root.style.setProperty("--wipe", share + "%");
    if (wipe) wipe.value = String(Math.round(share));
  }

  function setView(name, quiet) {
    if (!viewSelect || ["side", "wipe", "flip"].indexOf(name) < 0) return;
    view = name;
    viewSelect.value = name;
    root.setAttribute("data-view", name);
    wipe.parentNode.hidden = line.hidden = name !== "wipe";
    flip.hidden = which.hidden = name !== "flip";
    show_(shown);
    if (!quiet) remember();
  }

  function wipeTo(x) {
    var box = A.getBoundingClientRect();
    if (box.width) setWipe((x - box.left) / box.width * 100);
  }

  ["left", "right"].forEach(function (name) {
    var video = sides[name].video;
    video.setAttribute("data-id", chosen(name));
    sides[name].select.addEventListener("change", function () { put(name, chosen(name)); });
    // A recording that has just arrived goes to the picture the comparison is on, and counts as in place
    // once it is there.
    video.addEventListener("loadedmetadata", function () { video.currentTime = timeOf(picture); setRate(); });
    video.addEventListener("seeked", function () { video.fetching = false; });
    video.addEventListener("error", function () { failed(name); });
    var source = video.querySelector("source");
    if (source) source.addEventListener("error", function () { failed(name); });
  });

  root.addEventListener("click", function (event) {
    var button = event.target.closest("button");
    if (!button || !root.contains(button)) return;
    if (button.hasAttribute("data-play")) { if (playing) pause(); else play(); }
    else if (button.hasAttribute("data-frame")) { if (playing) pause(); seek(picture + parseInt(button.getAttribute("data-frame"), 10)); }
    else if (button.hasAttribute("data-still")) { if (playing) pause(); seek(data.still); }
    else if (button.hasAttribute("data-moment")) { if (playing) pause(); seek(parseInt(button.getAttribute("data-moment"), 10)); }
    else if (button.hasAttribute("data-flip")) { show_(shown === "left" ? "right" : "left"); }
    else if (button.hasAttribute("data-swap")) {
      var left = chosen("left"), right = chosen("right");
      put("left", right, true); put("right", left);
    } else if (button.hasAttribute("data-step")) {
      var side = button.getAttribute("data-side");
      var next = (byId[chosen(side)].at + parseInt(button.getAttribute("data-step"), 10) + data.clips.length) % data.clips.length;
      put(side, data.clips[next].id);
    } else if (button.hasAttribute("data-full")) {
      if (document.fullscreenElement) document.exitFullscreen();
      else if (root.requestFullscreen) root.requestFullscreen();
    }
  });

  scrub.addEventListener("input", function () {
    if (playing) pause();
    seek(parseInt(scrub.value, 10) - 1);
  });
  speed.addEventListener("change", setRate);

  stage.addEventListener("keydown", function (event) {
    if (event.target !== stage) return;         // a key pressed on a name in the stage is not for the pictures
    var up = event.key === "ArrowUp", down = event.key === "ArrowDown";
    if (event.key === " ") { event.preventDefault(); if (playing) pause(); else play(); }
    else if (event.key === "ArrowLeft") { event.preventDefault(); if (playing) pause(); seek(picture - 1); }
    else if (event.key === "ArrowRight") { event.preventDefault(); if (playing) pause(); seek(picture + 1); }
    else if ((up || down) && view === "flip") { event.preventDefault(); show_(shown === "left" ? "right" : "left"); }
    else if ((up || down) && view === "wipe") { event.preventDefault(); setWipe(parseFloat(wipe.value) + (up ? 2 : -2)); }
  });
  stage.addEventListener("click", function (event) {
    if (event.target.tagName !== "VIDEO") return;
    if (view === "flip") show_(shown === "left" ? "right" : "left");
    else if (view === "side") { if (playing) pause(); else play(); }
  });
  if (viewSelect) {
    viewSelect.addEventListener("change", function () { setView(viewSelect.value); });
    wipe.addEventListener("input", function () { setWipe(parseFloat(wipe.value)); });
    stage.addEventListener("pointerdown", function (event) {
      if (view !== "wipe" || event.target.tagName !== "VIDEO") return;
      dragging = true;
      if (stage.setPointerCapture) stage.setPointerCapture(event.pointerId);
      wipeTo(event.clientX);
      event.preventDefault();
    });
    stage.addEventListener("pointermove", function (event) { if (dragging) wipeTo(event.clientX); });
    ["pointerup", "pointercancel"].forEach(function (name) {
      stage.addEventListener(name, function () { dragging = false; });
    });
  }

  /* A freeze frame further down the page can be sent to either side. */
  document.addEventListener("click", function (event) {
    var button = event.target.closest("button[data-to][data-id]");
    if (!button || root.contains(button)) return;
    if (playing) pause();
    put(button.getAttribute("data-to"), button.getAttribute("data-id"));
    seek(button.hasAttribute("data-at") ? parseInt(button.getAttribute("data-at"), 10) : data.still);
    if (view === "flip") show_(button.getAttribute("data-to"));
    root.scrollIntoView({ block: "start" });
    sides[button.getAttribute("data-to")].select.focus({ preventScroll: true });
  });

  /* An address that names a pair opens on it. */
  var asked = new URL(window.location.href).searchParams;
  ["left", "right"].forEach(function (name) {
    var id = asked.get(name);
    if (id && byId[id] && id !== chosen(name)) put(name, id, true);
  });
  [A, B].forEach(function (video) {       // one that was here before this script ran has no event to come
    if (video.readyState >= 1 && !video.fetching) video.currentTime = timeOf(picture);
  });
  if (viewSelect) {
    setWipe(50);
    // On a narrow screen two pictures side by side are very small: one at a time is the better start.
    var narrow = window.matchMedia && window.matchMedia("(max-width: 40rem)").matches;
    setView(asked.get("view") || (narrow ? "flip" : "side"), true);
  }
  setRate();
  show();
})();
