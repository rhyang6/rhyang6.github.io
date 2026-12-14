// Author: Rui Heng Yang
(() => {
  const viewer = document.querySelector(".gallery-viewer");
  if (typeof viewer.showModal !== "function") return;

  const albumName = document.querySelector("#gallery-viewer-album");
  const stage = viewer.querySelector(".gallery-viewer-image");
  const image = new Image();
  const caption = document.querySelector("#gallery-caption");
  const count = document.querySelector("#gallery-position");
  const fullSize = viewer.querySelector(".gallery-full-size");
  let opener;
  let photos;
  let current;
  let swipe;

  stage.append(image);

  function showPhoto(index) {
    current = (index + photos.length) % photos.length;
    const link = photos[current];
    const description = link.querySelector("img").alt;
    image.alt = description;
    image.src = link.href;
    fullSize.href = link.href;
    fullSize.target = link.target;
    fullSize.rel = link.rel;
    caption.textContent = description;
    count.textContent = `${current + 1} of ${photos.length}`;
  }

  document.querySelectorAll(".gallery-album").forEach((album) => {
    const albumPhotos = Array.from(album.querySelectorAll(".gallery-grid a"));
    const title = album.querySelector("h2").textContent;
    albumPhotos.forEach((link, index) => {
      link.addEventListener("click", (event) => {
        if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.defaultPrevented) return;
        opener = link;
        photos = albumPhotos;
        albumName.textContent = title;
        showPhoto(index);
        viewer.showModal();
        event.preventDefault();
      });
    });
  });

  viewer.querySelector(".gallery-close").addEventListener("click", () => viewer.close());
  viewer.querySelector(".gallery-previous").addEventListener("click", () => showPhoto(current - 1));
  viewer.querySelector(".gallery-next").addEventListener("click", () => showPhoto(current + 1));
  viewer.addEventListener("keydown", (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    showPhoto(current + (event.key === "ArrowLeft" ? -1 : 1));
  });
  viewer.addEventListener("close", () => {
    swipe = null;
    opener.focus({ preventScroll: true });
  });

  stage.addEventListener("pointerdown", (event) => {
    swipe = event.pointerType === "touch" && event.isPrimary
      ? { id: event.pointerId, x: event.clientX, y: event.clientY }
      : null;
  });
  stage.addEventListener("pointercancel", () => { swipe = null; });
  stage.addEventListener("pointerup", (event) => {
    if (event.pointerId !== swipe?.id) return;
    const horizontal = event.clientX - swipe.x;
    const vertical = event.clientY - swipe.y;
    swipe = null;

    // Leave vertical gestures and short or diagonal movements to the browser.
    if (Math.abs(horizontal) >= 48 && Math.abs(horizontal) > Math.abs(vertical) * 1.25) {
      showPhoto(current + (horizontal < 0 ? 1 : -1));
    }
  });
})();
