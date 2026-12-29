(() => {
  const main = document.querySelector(".main");
  if (!main) return;

  main.querySelectorAll('iframe[src*="youtube"]').forEach((frame) => {
    const width = Number(frame.getAttribute("width"));
    const height = Number(frame.getAttribute("height"));
    if (width > 0) frame.style.setProperty("--video-width", `${Math.min(width, 560)}px`);
    if (width > 0 && height > 0) frame.style.setProperty("--video-ratio", `${width} / ${height}`);
  });

  const parents = [main, ...main.querySelectorAll("p, div, section, article")];
  parents.forEach((parent) => {
    if (parent.closest("table, a, h1, h2, h3, h4, h5, h6, .image-container, .archive-gallery")) return;
    let images = [];
    const group = () => {
      if (images.length > 1) {
        const gallery = document.createElement("span");
        gallery.className = "archive-gallery";
        parent.insertBefore(gallery, images[0]);
        images.forEach((image) => gallery.append(image));
      }
      images = [];
    };
    [...parent.childNodes].forEach((node) => {
      if (node.nodeType === Node.TEXT_NODE && !node.textContent.trim()) return;
      if (node.nodeType === Node.ELEMENT_NODE && node.tagName === "IMG") images.push(node);
      else group();
    });
    group();
  });

  main.querySelectorAll(".image-container").forEach((container) => {
    if (container.querySelectorAll(":scope > img, :scope > a > img").length > 1) {
      container.classList.add("archive-gallery");
    }
  });

  let stopFollowingStory = () => {};
  const followStory = () => {
    stopFollowingStory();
    if (!location.hash) return;
    const fragment = location.hash.slice(1);
    let target = document.getElementById(fragment);
    if (!target && main.classList.contains("chennai-article")) {
      const anchor = [...document.getElementsByName(fragment)].find((element) => main.contains(element));
      if (anchor) {
        target = [...main.querySelectorAll("h2")].find((heading) =>
          anchor.compareDocumentPosition(heading) & Node.DOCUMENT_POSITION_FOLLOWING
        );
      }
    }
    if (!target || target.tagName !== "H2" || !main.contains(target)) return;

    const controller = new AbortController();
    // Keep deep links aligned while embeds resize, but never interrupt the reader.
    const align = () => {
      if (controller.signal.aborted) return;
      const top = target.getBoundingClientRect().top;
      if (top < 0 || top > 40) target.scrollIntoView({ block: "start", behavior: "instant" });
    };
    const observer = typeof ResizeObserver === "function" ? new ResizeObserver(align) : null;
    const timeout = setTimeout(() => stopFollowingStory(), 15000);
    stopFollowingStory = () => {
      controller.abort();
      observer?.disconnect();
      clearTimeout(timeout);
    };
    for (const event of ["pointerdown", "wheel", "touchstart", "keydown"]) {
      window.addEventListener(event, stopFollowingStory, { once: true, passive: true, signal: controller.signal });
    }
    main.addEventListener("load", align, { capture: true, signal: controller.signal });
    window.addEventListener("load", align, { once: true, signal: controller.signal });
    observer?.observe(main);
    requestAnimationFrame(align);
  };
  window.addEventListener("hashchange", followStory);
  followStory();

  const dialog = document.createElement("dialog");
  if (typeof dialog.showModal !== "function") return;
  dialog.className = "archive-lightbox";
  dialog.lang = "en-GB";
  dialog.setAttribute("aria-label", "View photo");
  dialog.innerHTML = '<button type="button" aria-label="Close photo">Close ×</button><img alt=""><a>Open original photo</a>';
  document.body.append(dialog);
  const close = dialog.querySelector("button");
  const fullImage = dialog.querySelector("img");
  const original = dialog.querySelector("a");
  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });

  main.querySelectorAll(".archive-gallery > img").forEach((image) => {
    const link = document.createElement("a");
    link.href = image.getAttribute("src");
    link.setAttribute("aria-label", image.alt ? `View photo: ${image.alt}` : "View photo at full size");
    link.lang = "en-GB";
    image.replaceWith(link);
    link.append(image);
    link.addEventListener("click", (event) => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      fullImage.src = link.href;
      fullImage.alt = image.alt || "Photo from the Berggeit archive";
      original.href = link.href;
      dialog.showModal();
      close.focus();
    });
  });
})();
