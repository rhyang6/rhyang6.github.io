// Author: Rui Heng Yang
"use strict";

const root = document.documentElement;
const menuToggle = document.querySelector("#menu-toggle");
const masthead = document.querySelector(".masthead");
const sections = document.querySelector("#sections");
const links = [...sections.querySelectorAll('a[href^="#"]')];
const targets = links.map((link) => document.querySelector(link.hash));

function closeMenu() {
  menuToggle.setAttribute("aria-expanded", "false");
}

menuToggle.addEventListener("click", () => {
  menuToggle.setAttribute("aria-expanded", String(menuToggle.getAttribute("aria-expanded") !== "true"));
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
    closeMenu();
    menuToggle.focus();
  }
});
document.addEventListener("click", (event) => {
  if (!menuToggle.contains(event.target)) closeMenu();
});
document.addEventListener("focusin", (event) => {
  if (!sections.contains(event.target) && !menuToggle.contains(event.target)) closeMenu();
});
menuToggle.hidden = false;

// Use the current geometry even after history navigation or a jump from inside a project.
// On a tall screen, the last few destinations may share the same scroll position.
function markCurrent() {
  const threshold = Math.max(innerHeight * .25, masthead.offsetHeight + 24);
  let current = targets[0];
  if (scrollY > 1) {
    const atBottom = scrollY + innerHeight >= root.scrollHeight - 2;
    if (atBottom) {
      const anchor = document.getElementById(location.hash.slice(1));
      current = targets.find((section) => section.contains(anchor) && anchor.getBoundingClientRect().top >= 0)
        || targets.at(-1);
    } else {
      for (const target of targets) {
        if (target.getBoundingClientRect().top <= threshold) current = target;
      }
    }
  }
  for (const link of links) {
    if (link.hash === "#" + current.id) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
}

for (const event of ["scroll", "resize", "hashchange", "pageshow"]) {
  window.addEventListener(event, markCurrent, { passive: true });
}
markCurrent();

const lightbox = document.querySelector("#lightbox");
const view = document.querySelector("#figure-view");
const zoom = lightbox.querySelector(".zoom");
const figure = new Image();
figure.alt = "";
let opener;

function toggleZoom() {
  const enlarged = view.classList.toggle("enlarged");
  zoom.textContent = enlarged ? "Fit to screen" : "Zoom in";
  view.scrollTo(0, 0);
  if (enlarged) view.focus();
}

if (typeof lightbox.showModal === "function") {
  for (const link of document.querySelectorAll(".figure")) {
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      const title = link.dataset.title || link.closest("article").querySelector("h3").textContent;
      const description = link.dataset.description || link.querySelector("img").alt;
      document.querySelector("#figure-title").textContent = title;
      document.querySelector("#figure-description").textContent = description;
      figure.src = link.href;
      view.append(figure);
      lightbox.showModal();
    });
  }
  zoom.addEventListener("click", toggleZoom);
  view.addEventListener("click", toggleZoom);
  lightbox.querySelector(".lightbox-close").addEventListener("click", () => lightbox.close());
  lightbox.addEventListener("click", (event) => {
    if (event.target === lightbox) lightbox.close();
  });
  lightbox.addEventListener("close", () => {
    if (view.classList.contains("enlarged")) toggleZoom();
    opener.focus({ preventScroll: true });
  });
}
