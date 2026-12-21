(() => {
  const root = document.documentElement;
  const KEY = 'zc-theme-v2';
  const params = new URLSearchParams(location.search);
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (error) { saved = {}; }

  const state = {
    skin: params.get('skin') || saved.skin || 'klein',
    mode: params.get('mode') || saved.mode || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'),
  };
  if (!['klein', 'paper'].includes(state.skin)) state.skin = 'klein';
  if (!['light', 'dark'].includes(state.mode)) state.mode = 'light';

  function persist() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (error) { /* file:// / private mode */ }
  }

  function apply() {
    root.setAttribute('data-skin', state.skin);
    root.setAttribute('data-mode', state.mode);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', state.mode === 'dark' ? '#0D1015' : '#F3F4F1');
  }

  apply();
  persist();

  document.addEventListener('DOMContentLoaded', () => {
    const dock = document.createElement('div');
    dock.className = 'review-dock';
    dock.setAttribute('role', 'region');
    dock.setAttribute('aria-label', '预览：切换配色与明暗');
    dock.innerHTML = [
      '<span class="review-dock__label">预览风格</span>',
      '<button type="button" data-set-skin="klein" aria-pressed="false">A · 克莱因蓝</button>',
      '<button type="button" data-set-skin="paper" aria-pressed="false">B · 暖纸金</button>',
      '<span class="review-dock__divider" aria-hidden="true"></span>',
      '<button type="button" data-set-mode="light" aria-pressed="false">浅色</button>',
      '<button type="button" data-set-mode="dark" aria-pressed="false">深色</button>',
    ].join('');
    document.body.appendChild(dock);

    const sync = () => {
      dock.querySelectorAll('[data-set-skin]').forEach((button) => {
        button.setAttribute('aria-pressed', String(button.dataset.setSkin === state.skin));
      });
      dock.querySelectorAll('[data-set-mode]').forEach((button) => {
        button.setAttribute('aria-pressed', String(button.dataset.setMode === state.mode));
      });
    };
    sync();

    dock.addEventListener('click', (event) => {
      const skinButton = event.target.closest('[data-set-skin]');
      const modeButton = event.target.closest('[data-set-mode]');
      if (skinButton) state.skin = skinButton.dataset.setSkin;
      if (modeButton) state.mode = modeButton.dataset.setMode;
      if (skinButton || modeButton) {
        apply();
        persist();
        sync();
      }
    });
  });
})();
