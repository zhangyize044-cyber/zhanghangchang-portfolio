// 轻量的可访问页签：点击 / 左右方向键切换；不依赖框架，file:// 下也能用。
(function () {
  document.querySelectorAll("[data-tabs]").forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
    var panels = Array.prototype.slice.call(root.querySelectorAll('[role="tabpanel"]'));
    if (!tabs.length) return;

    function activate(index) {
      tabs.forEach(function (tab, i) {
        var on = i === index;
        tab.setAttribute("aria-selected", on ? "true" : "false");
        tab.tabIndex = on ? 0 : -1;
      });
      panels.forEach(function (panel, i) {
        panel.hidden = i !== index;
      });
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { activate(i); });
      tab.addEventListener("keydown", function (event) {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
        event.preventDefault();
        var next = (i + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
        tabs[next].focus();
        activate(next);
      });
    });

    var initial = tabs.findIndex(function (tab) { return tab.getAttribute("aria-selected") === "true"; });
    activate(initial < 0 ? 0 : initial);
  });

  // 平面图切换：三张图共用同一舞台，按钮用 aria-pressed 表示当前状态。
  document.querySelectorAll("[data-plan]").forEach(function (view) {
    var buttons = Array.prototype.slice.call(view.querySelectorAll("[data-plan-target]"));
    var figures = Array.prototype.slice.call(view.querySelectorAll("[data-plan-figure]"));
    if (!buttons.length) return;
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var target = button.getAttribute("data-plan-target");
        buttons.forEach(function (b) { b.setAttribute("aria-pressed", b === button ? "true" : "false"); });
        figures.forEach(function (fig) {
          var on = fig.getAttribute("data-plan-figure") === target;
          fig.hidden = !on;
        });
      });
    });
  });
})();
