(() => {
  'use strict';

  const list = document.getElementById('wbc-hall-ranking-layer');
  const playerName = document.getElementById('wbc-hall-player-name');
  const playerRank = document.getElementById('wbc-hall-player-rank');
  const playerAvatar = document.getElementById('wbc-hall-player-avatar');
  const number = new Intl.NumberFormat();

  function validRank(rank) {
    return Number.isSafeInteger(rank) && rank > 0;
  }

  function avatarUrl(value) {
    if (typeof value !== 'string') return '';
    try {
      const url = new URL(value);
      if (url.protocol === 'content:' && window.Capacitor?.isNativePlatform?.()) {
        return window.Capacitor.convertFileSrc?.(url.href) || '';
      }
      return url.protocol === 'https:' ? url.href : '';
    } catch {
      return '';
    }
  }

  function textElement(tag, className, value) {
    const element = document.createElement(tag);
    element.className = className;
    element.textContent = value;
    return element;
  }

  function avatarFallback() {
    const icon = textElement('span', 'wbc-rank-avatar', '♙');
    icon.setAttribute('aria-hidden', 'true');
    return icon;
  }

  function row(entry) {
    const item = textElement('div', 'wbc-rank-row', '');
    item.setAttribute('role', 'listitem');
    if (entry.rank <= 3) item.dataset.medal = String(entry.rank);
    const url = avatarUrl(entry.avatarUrl);
    const avatar = url ? textElement('img', 'wbc-rank-avatar', '') : avatarFallback();
    if (url) {
      avatar.alt = '';
      avatar.loading = 'lazy';
      avatar.referrerPolicy = 'no-referrer';
      avatar.addEventListener('error', () => avatar.replaceWith(avatarFallback()), { once:true });
      avatar.src = url;
    }
    const nickname = typeof entry.nickname === 'string' ? entry.nickname.trim() : '';
    const name = textElement('span', 'wbc-rank-name', nickname || 'Player');
    name.title = nickname;
    item.append(
      textElement('span', 'wbc-rank-position', String(entry.rank)),
      avatar,
      name,
      textElement('span', 'wbc-rank-score', number.format(entry.score))
    );
    return item;
  }

  function render(data = {}) {
    const entries = Array.isArray(data.entries) ? data.entries : [];
    const rows = entries
      .filter(entry => entry && validRank(entry.rank) && entry.rank <= 100 &&
        Number.isSafeInteger(entry.score) && entry.score >= 0)
      .sort((left, right) => left.rank - right.rank);
    if (rows.length) {
      const items = document.createElement('div');
      items.setAttribute('role', 'list');
      items.append(...rows.slice(0, 100).map(row));
      list.replaceChildren(items);
    } else {
      list.replaceChildren(textElement('p', 'wbc-rank-empty', 'No rankings yet'));
    }

    const player = data.player;
    playerName.textContent = typeof player?.nickname === 'string' ? player.nickname : '';
    playerRank.textContent = validRank(player?.rank) ? '#' + number.format(player.rank) : '';
    const url = avatarUrl(player?.avatarUrl);
    playerAvatar.hidden = !url;
    if (url) playerAvatar.src = url;
    else playerAvatar.removeAttribute('src');
  }

  playerAvatar.referrerPolicy = 'no-referrer';
  playerAvatar.addEventListener('error', () => { playerAvatar.hidden = true; });
  window.addEventListener('wbc-leaderboard-data', event => render(event.detail ?? {}));
  render();
})();
