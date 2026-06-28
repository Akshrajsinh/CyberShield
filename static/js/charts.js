/* Minimal, dependency-free bar chart renderer (plain divs, no canvas/SVG
   libs needed) -- used on the dashboard to show per-mission accuracy. */
const CyberShieldCharts = (function () {
  function renderBarChart(containerId, labels, values) {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!labels.length) {
      el.innerHTML = '<p class="muted" style="font-size:0.85rem;">No mission data yet.</p>';
      return;
    }

    let html = '<div style="display:flex; align-items:flex-end; gap:6px; height:120px;">';
    labels.forEach((label, i) => {
      const v = values[i] || 0;
      const color = v >= 90 ? "var(--green)" : v >= 60 ? "var(--cyan)" : v > 0 ? "var(--gold)" : "rgba(148,163,184,0.2)";
      html += `
        <div style="flex:1; display:flex; flex-direction:column; align-items:center; gap:4px;" title="${label}: ${v}%">
          <div style="width:100%; height:${Math.max(4, v)}px; background:${color}; border-radius:4px 4px 0 0; transition: height .4s ease;"></div>
          <span style="font-size:0.62rem; color:var(--text-dim);">${label}</span>
        </div>`;
    });
    html += "</div>";
    el.innerHTML = html;
  }

  return { renderBarChart };
})();
