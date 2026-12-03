/* MarkSense Content Studio interactions */
(function () {
  "use strict";

  const sidebar = document.getElementById("staffSidebar");
  const backdrop = document.querySelector("[data-staff-close]");
  const toggle = document.querySelector("[data-staff-toggle]");

  function setSidebar(open) {
    if (!sidebar) return;
    sidebar.classList.toggle("is-open", open);
    if (backdrop) backdrop.classList.toggle("is-open", open);
    if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
    document.body.style.overflow = open ? "hidden" : "";
  }

  if (toggle) {
    toggle.addEventListener("click", function () {
      setSidebar(!sidebar.classList.contains("is-open"));
    });
  }
  if (backdrop) {
    backdrop.addEventListener("click", function () { setSidebar(false); });
  }
  document.querySelectorAll(".staff-nav-link").forEach(function (link) {
    link.addEventListener("click", function () {
      if (window.innerWidth < 992) setSidebar(false);
    });
  });
  window.addEventListener("keydown", function (event) {
    if (event.key === "Escape") setSidebar(false);
  });

  /* Password visibility */
  const passwordToggle = document.querySelector("[data-password-toggle]");
  if (passwordToggle) {
    passwordToggle.addEventListener("click", function () {
      const input = passwordToggle.parentNode.querySelector("input");
      if (!input) return;
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      passwordToggle.setAttribute("aria-label", show ? "Hide password" : "Show password");
      const icon = passwordToggle.querySelector("i");
      if (icon) icon.className = show ? "bi bi-eye-slash" : "bi bi-eye";
    });
  }
})();
