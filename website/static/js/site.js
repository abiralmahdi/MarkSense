/* MarkSense public site interactions */
(function () {
  "use strict";

  document.documentElement.classList.add("js");

  const nav = document.getElementById("siteNav");
  const backToTop = document.querySelector(".back-to-top");

  function onScroll() {
    if (nav) nav.classList.toggle("is-scrolled", window.scrollY > 12);
    if (backToTop) backToTop.classList.toggle("is-visible", window.scrollY > 600);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if (backToTop) {
    backToTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* Reveal on scroll */
  const revealItems = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && revealItems.length) {
    const revealObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    revealItems.forEach(function (item) { revealObserver.observe(item); });
  } else {
    revealItems.forEach(function (item) { item.classList.add("is-visible"); });
  }

  /* Animated statistics */
  const counters = document.querySelectorAll("[data-counter]");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function animateCounter(el) {
    const raw = el.getAttribute("data-counter");
    if (!raw || raw.indexOf("/") !== -1 || reduceMotion) return;
    const target = parseFloat(raw);
    if (isNaN(target)) return;
    const decimals = (raw.split(".")[1] || "").length;
    const duration = 1300;
    const start = performance.now();

    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = (target * eased).toFixed(decimals);
      if (progress < 1) requestAnimationFrame(tick);
      else el.textContent = raw;
    }
    requestAnimationFrame(tick);
  }

  if (counters.length && "IntersectionObserver" in window) {
    const counterObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            animateCounter(entry.target);
            counterObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.6 }
    );
    counters.forEach(function (counter) { counterObserver.observe(counter); });
  }

  /* Solution category scrollspy */
  const spySections = document.querySelectorAll("[data-spy-section]");
  const spyPills = document.querySelectorAll("[data-spy-target]");
  if (spySections.length && spyPills.length) {
    function setActiveSpy(id) {
      spyPills.forEach(function (pill) {
        pill.classList.toggle("is-active", pill.getAttribute("data-spy-target") === id);
      });
    }
    if ("IntersectionObserver" in window) {
      const spyObserver = new IntersectionObserver(
        function (entries) {
          const visible = entries
            .filter(function (e) { return e.isIntersecting; })
            .sort(function (a, b) { return b.intersectionRatio - a.intersectionRatio; });
          if (visible.length) setActiveSpy(visible[0].target.getAttribute("data-spy-section"));
        },
        { rootMargin: "-25% 0px -60% 0px", threshold: [0, 0.1, 0.4] }
      );
      spySections.forEach(function (section) { spyObserver.observe(section); });
    }
    spyPills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        setActiveSpy(pill.getAttribute("data-spy-target"));
      });
    });
  }

  /* Dismiss flash messages */
  document.querySelectorAll(".flash-alert").forEach(function (alert) {
    window.setTimeout(function () {
      if (!window.bootstrap || !alert.parentNode) return;
      const instance = window.bootstrap.Alert.getOrCreateInstance(alert);
      instance.close();
    }, 6500);
  });
})();
