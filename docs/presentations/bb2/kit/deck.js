/* Поведение деки: масштаб под окно, перелистывание, ссылка на слайд.
   Работает без сборки и без сети — файл открывается двойным щелчком. */

(() => {
  "use strict";

  const deck = document.querySelector(".deck");
  const stage = document.querySelector(".deck__stage");
  const slides = Array.from(document.querySelectorAll(".slide"));
  if (!deck || !slides.length) return;

  const counter = document.querySelector(".deck__count");
  const CANVAS_W = 1920;
  const CANVAS_H = 1080;
  let current = 0;

  /* Слайд всегда 1920×1080, под окно подгоняется весь холст целиком. */
  function fit() {
    const scale = Math.min(
      window.innerWidth / CANVAS_W,
      window.innerHeight / CANVAS_H
    );
    stage.style.setProperty("--deck-scale", scale.toFixed(4));
  }

  function show(index, updateHash = true) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => slide.classList.toggle("is-active", i === current));
    if (counter) {
      counter.textContent = String(current + 1).padStart(3, "0") + " / " + String(slides.length).padStart(3, "0");
    }
    if (updateHash) {
      history.replaceState(null, "", "#" + (current + 1));
    }
  }

  function fromHash() {
    const n = parseInt(location.hash.slice(1), 10);
    show(Number.isFinite(n) ? n - 1 : 0, false);
  }

  const next = () => show(current + 1);
  const prev = () => show(current - 1);

  const KEYS = {
    ArrowRight: next,
    ArrowDown: next,
    PageDown: next,
    " ": next,
    l: next,
    ArrowLeft: prev,
    ArrowUp: prev,
    PageUp: prev,
    h: prev,
    Home: () => show(0),
    End: () => show(slides.length - 1),
    f: () => {
      if (document.fullscreenElement) document.exitFullscreen();
      else document.documentElement.requestFullscreen?.();
    },
  };

  document.addEventListener("keydown", (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey) return;
    const handler = KEYS[event.key];
    if (!handler) return;
    event.preventDefault();
    handler();
  });

  /* Колесо и свайп листают только по горизонтали окна, вертикаль не ловим. */
  deck.addEventListener("click", (event) => {
    if (event.target.closest(".deck__hud")) return;
    event.clientX > window.innerWidth * 0.5 ? next() : prev();
  });

  let touchX = 0;
  deck.addEventListener("touchstart", (event) => {
    touchX = event.changedTouches[0].clientX;
  }, { passive: true });

  deck.addEventListener("touchend", (event) => {
    const delta = event.changedTouches[0].clientX - touchX;
    if (Math.abs(delta) > 40) (delta < 0 ? next : prev)();
  }, { passive: true });

  document.addEventListener("fullscreenchange", fit);
  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", fromHash);

  /* Печать: показываем все слайды, CSS раскладывает их по страницам. */
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") fit();
  });
  window.addEventListener("beforeprint", () => {
    slides.forEach((slide) => slide.classList.add("is-active"));
  });
  window.addEventListener("afterprint", () => {
    slides.forEach((slide, i) => slide.classList.toggle("is-active", i === current));
  });

  const hud = document.querySelector(".deck__hud");
  if (hud) {
    hud.querySelector("[data-action=prev]")?.addEventListener("click", prev);
    hud.querySelector("[data-action=next]")?.addEventListener("click", next);
    hud.querySelector("[data-action=print]")?.addEventListener("click", () => window.print());
  }

  fit();
  fromHash();
})();
