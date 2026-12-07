(() => {
  'use strict';
  const id = 'wbc-hall-diagnostic-status';

  function panel() {
    let el = document.getElementById(id);
    if (el) return el;

    el = document.createElement('div');
    el.id = id;
    el.setAttribute('aria-live', 'polite');
    el.style.cssText = [
      'position:fixed',
      'z-index:9999',
      'left:50%',
      'bottom:104px',
      'transform:translateX(-50%)',
      'max-width:88vw',
      'padding:7px 10px',
      'border:1px solid #d6ad68',
      'border-radius:8px',
      'background:rgba(24,12,7,.94)',
      'color:#ffe4a6',
      'font:600 12px/1.25 monospace',
      'text-align:center',
      'box-shadow:0 3px 14px rgba(0,0,0,.6)',
      'pointer-events:none'
    ].join(';');
    document.body.appendChild(el);
    return el;
  }

  window.addEventListener('wbc-leaderboard-debug', event => {
    panel().textContent = 'Leaderboard diagnostic: ' + String(event.detail || 'no detail');
  });
})();
