// Author: Rui Heng Yang
(() => {
  "use strict";

  const root = document.documentElement;
  const systemDark = matchMedia("(prefers-color-scheme: dark)");
  const key = "theme";

  function readTheme() {
    try {
      const storage = window.localStorage;
      if (!storage) return undefined;
      const saved = storage.getItem(key);
      return saved === "light" || saved === "dark" ? saved : null;
    } catch (error) {
      if (error.name !== "SecurityError") throw error;
      return undefined;
    }
  }

  let lastSaved = readTheme();
  let preference = lastSaved;

  function applyTheme() {
    root.dataset.theme = preference ?? (systemDark.matches ? "dark" : "light");
  }

  // The script runs in the head so the preference takes effect before paint.
  applyTheme();

  document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.querySelector("#theme-toggle");

    function showTheme() {
      applyTheme();
      toggle.setAttribute("aria-checked", String(root.dataset.theme === "dark"));
    }

    function syncTheme() {
      const saved = readTheme();
      // A failed write still permits a page-local choice until the saved theme changes.
      if (saved !== undefined && saved !== lastSaved) {
        lastSaved = saved;
        preference = saved;
      }
      showTheme();
    }

    toggle.addEventListener("click", () => {
      preference = root.dataset.theme === "dark" ? "light" : "dark";
      showTheme();
      try {
        const storage = window.localStorage;
        if (!storage) return;
        storage.setItem(key, preference);
        lastSaved = preference;
      } catch (error) {
        if (error.name !== "SecurityError" && error.name !== "QuotaExceededError") throw error;
      }
    });
    systemDark.addEventListener("change", showTheme);
    window.addEventListener("storage", (event) => {
      if (event.key === key || event.key === null) syncTheme();
    });
    window.addEventListener("pageshow", (event) => {
      if (event.persisted) syncTheme();
    });
    syncTheme();
    toggle.hidden = false;
  });
})();
