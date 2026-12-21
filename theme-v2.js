(() => {
  /* 已选定：B 暖纸金。A 的变量保留在 CSS 里作归档，不再在页面上切换。 */
  const root = document.documentElement;
  const KEY = 'zc-mode-v1';
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (error) { saved = {}; }

  const state = {
    mode: saved.mode === 'dark' || saved.mode === 'light'
      ? saved.mode
      : (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'),
  };

  function apply() {
    root.setAttribute('data-skin', 'paper');
    root.setAttribute('data-mode', state.mode);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', state.mode === 'dark' ? '#12100C' : '#F5F0E8');
    document.querySelectorAll('[data-theme-toggle]').forEach((button) => {
      const label = state.mode === 'dark' ? '切换为浅色' : '切换为深色';
      button.setAttribute('aria-label', label);
      button.setAttribute('aria-pressed', String(state.mode === 'dark'));
      button.title = label;
    });
  }

  function persist() {
    try { localStorage.setItem(KEY, JSON.stringify({ mode: state.mode })); } catch (error) { /* file:// / private mode */ }
  }

  apply();

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-theme-toggle]').forEach((button) => {
      button.addEventListener('click', () => {
        state.mode = state.mode === 'dark' ? 'light' : 'dark';
        apply();
        persist();
      });
    });
    apply();
  });
})();
