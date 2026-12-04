(function () {
  "use strict";
  document.documentElement.classList.add("js");

  // Menu mobile
  var toggle = document.querySelector(".nav__toggle");
  var menu = document.getElementById("menu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var open = menu.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
    });
  }

  // Apparition des blocs au défilement
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("is-visible"); });
  }

  // Lecteur vidéo : démarre en muet quand il devient visible, se met en pause hors écran
  document.querySelectorAll("[data-player]").forEach(function (player) {
    var video = player.querySelector("video");
    var playBtn = player.querySelector("[data-play]");
    var soundBtn = player.querySelector("[data-sound]");
    var pausedByUser = false;
    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    var play = function () { var p = video.play(); if (p && p.catch) { p.catch(function () {}); } };
    video.addEventListener("play", function () { playBtn.hidden = true; soundBtn.hidden = false; });
    video.addEventListener("pause", function () { playBtn.hidden = false; });
    playBtn.addEventListener("click", function () { pausedByUser = false; play(); });
    video.addEventListener("click", function () {
      if (video.paused) { pausedByUser = false; play(); } else { pausedByUser = true; video.pause(); }
    });
    soundBtn.addEventListener("click", function () {
      video.muted = !video.muted;
      soundBtn.setAttribute("aria-pressed", String(!video.muted));
      soundBtn.textContent = video.muted ? "Activer le son" : "Couper le son";
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting && !pausedByUser && !reduceMotion) { play(); }
          else if (!entry.isIntersecting && !video.paused) { video.pause(); }
        });
      }, { threshold: 0.5 }).observe(player);
    }
  });

  // Filtres du catalogue par pôle
  var filters = document.querySelector(".filters");
  if (filters) {
    var chips = filters.querySelectorAll(".chip");
    var groups = document.querySelectorAll(".secteur");
    var apply = function (slug) {
      chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c.dataset.filter === slug)); });
      groups.forEach(function (g) { g.hidden = Boolean(slug) && g.dataset.secteur !== slug; });
    };
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        apply(chip.dataset.filter);
        var url = new URL(window.location);
        if (chip.dataset.filter) { url.searchParams.set("secteur", chip.dataset.filter); }
        else { url.searchParams.delete("secteur"); }
        history.replaceState(null, "", url);
      });
    });
    apply(filters.dataset.actif || "");
  }
})();
