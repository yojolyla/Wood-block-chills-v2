(() => {
  'use strict';
  const capacitor = window.Capacitor;
  const plugin = capacitor?.Plugins?.HallLeaderboard;
  if (!capacitor?.isNativePlatform?.()) return;
  if (!plugin) {
    console.warn('[WBC-Hall] Native leaderboard plugin unavailable');
    return;
  }

  function logFailure(stage, error) {
    const detail = [error?.code, error?.message].filter(Boolean).join(' ');
    console.warn('[WBC-Hall] ' + stage + ' failed: ' + detail);
  }

  let lastSubmitted = 0;
  let submission = null;
  let loading = false;

  function submitBest() {
    if (submission) return submission;
    const score = Number(localStorage.getItem('wood-best'));
    if (!Number.isSafeInteger(score) || score <= lastSubmitted) return Promise.resolve();

    submission = plugin.submitBest({ score: String(score) })
      .then(() => { lastSubmitted = score; })
      .catch(error => logFailure('submit', error))
      .finally(() => { submission = null; });
    return submission;
  }

  async function refreshHall() {
    if (loading) return;
    loading = true;
    try {
      await submitBest();
      const data = await plugin.fetch();
      window.dispatchEvent(new CustomEvent('wbc-leaderboard-data', { detail: data }));
    } catch (error) {
      logFailure('fetch', error);
    } finally {
      loading = false;
    }
  }

  window.addEventListener('wbc-open-hall-of-legends', refreshHall);
  window.setInterval(submitBest, 15000);
})();
