(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Scroll progress + active navigation */
  const progress = $('#progressBar');
  const topbar = $('.topbar');
  const navLinks = $$('.topnav a[href^="#"]');
  const sections = $$('main > section[id]');
  let rafPending = false;

  function updateScrollState() {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    if (progress) progress.style.transform = `scaleX(${ratio})`;

    const line = (topbar ? topbar.offsetHeight : 0) + 100;
    let activeId = '';
    for (const section of sections) {
      if (section.getBoundingClientRect().top <= line) activeId = section.id;
    }
    navLinks.forEach((link) => {
      const isActive = link.getAttribute('href') === `#${activeId}`;
      if (isActive) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    rafPending = false;
  }

  function requestScrollState() {
    if (rafPending) return;
    rafPending = true;
    requestAnimationFrame(updateScrollState);
  }

  window.addEventListener('scroll', requestScrollState, { passive: true });
  window.addEventListener('resize', requestScrollState);
  updateScrollState();

  /* Work index preview */
  const works = $$('.work');
  const preview = $('.work-preview');
  if (works.length && preview) {
    const previewMedia = $('.work-preview__media', preview);
    const previewImage = $('#previewImage', preview);
    const previewNo = $('#previewNo', preview);
    const previewForm = $('#previewForm', preview);
    const previewStatus = $('#previewStatus', preview);
    const previewTitle = $('#previewTitle', preview);
    const previewSummary = $('#previewSummary', preview);
    const previewLink = $('#previewLink', preview);
    const previewLinkText = $('#previewLinkText', preview);
    let currentWork = works.find((item) => item.classList.contains('is-current')) || works[0];

    function setPreview(work) {
      if (!work || work === currentWork) return;
      const imageSrc = work.dataset.image || '';
      if (!imageSrc) return;

      currentWork.classList.remove('is-current');
      work.classList.add('is-current');
      currentWork = work;

      previewImage.classList.add('is-loading');
      const loader = new Image();
      loader.onload = () => {
        previewImage.src = imageSrc;
        previewImage.alt = work.dataset.alt || work.dataset.title || '';
        previewImage.classList.remove('is-loading');
      };
      loader.onerror = () => previewImage.classList.remove('is-loading');
      loader.src = imageSrc;

      previewNo.textContent = work.querySelector('.work__no').textContent.trim();
      previewForm.textContent = work.dataset.form || '';
      previewStatus.textContent = work.dataset.status || '';
      previewTitle.textContent = work.dataset.title || '';
      previewSummary.textContent = work.dataset.summary || '';
      previewLink.href = work.getAttribute('href');
      previewMedia.href = work.getAttribute('href');
      previewLinkText.textContent = work.dataset.label || '看作品';
    }

    works.forEach((work) => {
      work.addEventListener('pointerenter', () => setPreview(work));
      work.addEventListener('focus', () => setPreview(work));
    });

    /* Warm the remaining project images without delaying first paint. */
    const warm = () => works.forEach((work) => {
      if (work.dataset.image) {
        const image = new Image();
        image.src = work.dataset.image;
      }
    });
    if ('requestIdleCallback' in window) requestIdleCallback(warm, { timeout: 2500 });
    else setTimeout(warm, 1200);
  }

  /* Reveal on scroll — content is visible without JS. */
  const revealNodes = $$('.reveal');
  if (!reduceMotion && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealNodes.forEach((node) => observer.observe(node));
  } else {
    revealNodes.forEach((node) => node.classList.add('is-visible'));
  }

  /* Copy email */
  const toast = $('#toast');
  let toastTimer;
  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('is-visible'), 2200);
  }
  function copyText(email) {
    const textarea = document.createElement('textarea');
    textarea.value = email;
    textarea.setAttribute('readonly', '');
    textarea.style.position = 'fixed';
    textarea.style.opacity = '0';
    document.body.appendChild(textarea);
    textarea.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch (error) { copied = false; }
    textarea.remove();
    return copied;
  }
  $$('.js-copy-email').forEach((copyButton) => {
    copyButton.addEventListener('click', () => {
      const email = copyButton.dataset.email || '3976909320@qq.com';
      if (copyText(email)) {
        showToast('邮箱已复制');
      } else {
        showToast('邮箱：3976909320@qq.com');
      }
    });
  });
})();
