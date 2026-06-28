/* Tiny reusable stopwatch utility. Used by missions.js to show the
   "⏱ mm:ss" chip during an investigation. Kept standalone so any other
   timed mini-game (e.g. a future Daily Challenge) can reuse it. */

function formatMMSS(totalSeconds) {
  const s = Math.max(0, Math.floor(totalSeconds));
  const mm = String(Math.floor(s / 60)).padStart(2, "0");
  const ss = String(s % 60).padStart(2, "0");
  return `${mm}:${ss}`;
}

/**
 * Starts a self-rescheduling stopwatch that writes "⏱ mm:ss" into the
 * element with id `elementId` every second, based on `getElapsedSeconds()`.
 * Returns a `stop()` function to cancel it.
 */
function startStopwatch(elementId, getElapsedSeconds) {
  let cancelled = false;

  function tick() {
    if (cancelled) return;
    const el = document.getElementById(elementId);
    if (el) el.textContent = `⏱ ${formatMMSS(getElapsedSeconds())}`;
    if (el) setTimeout(tick, 1000);
  }
  tick();

  return function stop() {
    cancelled = true;
  };
}
