(() => {
  'use strict';
  const capacitor = window.Capacitor;
  const plugin = capacitor?.Plugins?.HallLeaderboard;

  function detail(error) {
    return [error?.code, error?.message].filter(Boolean).join(' ') || 'Unknown error';
  }

  function report(message) {
    console.warn('[WBC-Hall] ' + message);
    window.dispatchEvent(new CustomEvent('wbc-leaderboard-debug', { detail: message }));
  }

  if (!capacitor?.isNativePlatform?.()) {
    report('NOT NATIVE: leaderboard plugin is unavailable');
    return;
  }
  if (!plugin) {
    report('PLUGIN MISSING: HallLeaderboard is unavailable');
    return;
  }

  let lastSubmitted = 0;
  let submission = null;
  let loading = false;

  function submitBest() {
    if (submission) return submission;

    const score = Number(localStorage.getItem('wood-best'));
    if (!Number.isSafeInteger(score) || score <= 0) {
      report('SUBMIT SKIPPED: local best score is ' + String(score));
      return Promise.resolve();
    }
    if (score <= lastSubmitted) {
      report('SUBMIT SKIPPED: score ' + score + ' was already sent this session');
      return Promise.resolve();
    }

    report('SUBMITTING SCORE: ' + score);
    submission = plugin.submitBest({ score: String(score) })
      .then(() => {
        lastSubmitted = score;
        report('SUBMIT OK: ' + score);
      })
      .catch(error => {
        report('SUBMIT FAILED: ' + detail(error));
      })
      .finally(() => {
        submission = null;
      });
    return submission;
  }

  async function refreshHall() {
    if (loading) return;
    loading = true;
    report('OPENING HALL...');
    try {
      await submitBest();
      report('FETCHING LEADERBOARD...');
      const data = await plugin.fetch();
      const entries = Array.isArray(data?.entries) ? data.entries.length : 0;
      const mine = data?.player?.score ?? 'none';
      report('FETCH OK: entries=' + entries + ', myScore=' + mine);
      window.dispatchEvent(new CustomEvent('wbc-leaderboard-data', { detail: data }));
    } catch (error) {
      report('FETCH FAILED: ' + detail(error));
    } finally {
      loading = false;
    }
  }

  window.addEventListener('wbc-open-hall-of-legends', refreshHall);
  window.setInterval(submitBest, 15000);
})();
