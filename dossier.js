/* HTML 作品档案：按类型 / 关键词筛选；图版与视频用原生 <dialog> 预览。 */
(() => {
  "use strict";

  const entries = Array.from(document.querySelectorAll(".file-entry"));
  const chips = Array.from(document.querySelectorAll(".dossier-chip"));
  const tocItems = Array.from(document.querySelectorAll("[data-toc-work]"));
  const search = document.getElementById("file-search");
  const status = document.querySelector(".dossier-status");
  const empty = document.getElementById("files-empty");
  const clearButtons = Array.from(document.querySelectorAll("[data-clear-files]"));
  if (!entries.length || !search || !status) return;

  let activeKind = "all";

  const norm = (value) => String(value || "").trim().toLowerCase();

  function applyFilters() {
    const query = norm(search.value);
    let visibleWorks = 0;
    let visibleFiles = 0;

    entries.forEach((entry) => {
      const workText = norm(entry.dataset.search);
      let count = 0;

      entry.querySelectorAll(".file-row").forEach((row) => {
        const kindOk = activeKind === "all" || row.dataset.kind === activeKind;
        const textOk = !query || workText.includes(query) || norm(row.dataset.search).includes(query);
        const show = kindOk && textOk;
        const li = row.parentElement;
        if (li) li.hidden = !show;
        if (show) count += 1;
      });

      entry.hidden = count === 0;
      if (count > 0) visibleWorks += 1;
      visibleFiles += count;

      const toc = tocItems.find((item) => item.dataset.tocWork === entry.dataset.work);
      if (toc) toc.hidden = count === 0;
    });

    const filtering = activeKind !== "all" || query.length > 0;
    status.textContent = `显示 ${visibleWorks} 件作品 / ${visibleFiles} 份文件`;
    empty.hidden = !(filtering && visibleWorks === 0);
    clearButtons.forEach((button) => { button.hidden = !filtering; });
    chips.forEach((chip) => {
      chip.setAttribute("aria-pressed", String(chip.dataset.filter === activeKind));
    });
  }

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      activeKind = chip.dataset.filter || "all";
      applyFilters();
    });
  });

  search.addEventListener("input", applyFilters);
  search.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && search.value) {
      search.value = "";
      applyFilters();
    }
  });

  clearButtons.forEach((button) => {
    button.addEventListener("click", () => {
      activeKind = "all";
      search.value = "";
      applyFilters();
      search.focus();
    });
  });

  // 浏览器后退 / 前进可能恢复输入框内容；页面显示时重新套一次筛选状态。
  applyFilters();
  window.addEventListener("pageshow", applyFilters);

  /* ---------- 图版 / 视频：原生 dialog 预览 ---------- */
  const dialog = document.getElementById("file-preview");
  const stage = document.getElementById("file-preview-stage");
  const previewTitle = document.getElementById("file-preview-title");
  const previewNote = document.getElementById("file-preview-note");
  const previewOpen = document.getElementById("file-preview-open");
  const previewClose = document.getElementById("file-preview-close");

  if (dialog && stage && previewTitle && previewNote && previewOpen && previewClose && typeof dialog.showModal === "function") {
    function openPreview(link) {
      const source = link.dataset.previewSrc || link.getAttribute("href");
      const kind = link.dataset.previewKind || "image";
      const title = link.dataset.previewTitle || "文件预览";
      stage.replaceChildren();

      let media;
      if (kind === "video") {
        media = document.createElement("video");
        media.controls = true;
        media.playsInline = true;
        media.preload = "metadata";
        media.src = source;
        media.setAttribute("aria-label", title);
      } else {
        media = document.createElement("img");
        media.src = source;
        media.alt = title;
        media.decoding = "async";
      }

      stage.appendChild(media);
      previewTitle.textContent = title;
      previewNote.textContent = link.dataset.previewNote || "";
      previewOpen.href = link.getAttribute("href") || source;
      dialog.showModal();
      document.documentElement.classList.add("preview-open");
    }

    document.addEventListener("click", (event) => {
      const link = event.target.closest("a.file-row[data-preview]");
      if (!link || event.defaultPrevented) return;
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      openPreview(link);
    });

    function closePreview() {
      if (dialog.open) dialog.close();
    }

    previewClose.addEventListener("click", closePreview);
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) closePreview();
    });
    dialog.addEventListener("close", () => {
      stage.replaceChildren();
      document.documentElement.classList.remove("preview-open");
    });
  }
})();
