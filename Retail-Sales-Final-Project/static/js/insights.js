/* ============================================================
   insights.js - Business Insights & EDA page
   Endpoints: /api/statistics/, /api/correlation/, /api/insights/
   ============================================================ */

/* Colour scale for the correlation heatmap (-1 blue ... +1 red). */
function corrColor(v) {
    if (v >= 0) {
        // white -> red
        const t = Math.min(v, 1);
        const r = 248, g = Math.round(250 - 88 * t), b = Math.round(252 - 90 * t);
        if (t < 0.02) return "rgba(148,163,184,0.25)";
        return `rgb(${r},${g},${b})`;
    }
    const t = Math.min(Math.abs(v), 1);
    const r = Math.round(248 - 216 * t), g = Math.round(250 - 122 * t), b = Math.round(252 - 166 * t);
    return `rgb(${r},${g},${b})`;
}

async function loadInsights() {
    const qs = Filters.queryString(Filters.collect());
    const [stats, corr, insights] = await Promise.all([
        fetchJSON(`/api/statistics/${qs}`),
        fetchJSON(`/api/correlation/${qs}`),
        fetchJSON(`/api/insights/${qs}`),
    ]);
    renderStats(stats);
    renderHeatmap(corr);
    renderInsights(insights);
}

/* ---------------- Descriptive statistics ---------------- */
function renderStats(stats) {
    const body = document.getElementById("stats-body");
    body.innerHTML = stats.rows.map((r) => `<tr>
        <td><span class="badge-cat">${r.column}</span></td>
        <td class="num">${fmt.money2(r.mean)}</td>
        <td class="num">${fmt.money2(r.median)}</td>
        <td class="num stat-mode">${fmt.money2(r.mode)}</td>
        <td class="num">${fmt.money2(r.std)}</td>
        <td class="num">${fmt.money2(r.min)}</td>
        <td class="num">${fmt.money2(r.max)}</td>
    </tr>`).join("");
}

/* ---------------- Correlation heatmap (CSS grid) ---------------- */
function renderHeatmap(corr) {
    const cols = corr.columns;
    const wrap = document.getElementById("heatmap");
    const short = { "Age": "Age", "Quantity": "Qty", "Price per Unit": "Price", "Total Amount": "Total" };

    let html = '<div class="heatmap-grid" style="grid-template-columns: 90px repeat(' + cols.length + ', 1fr);">';
    html += '<div class="heatmap-cell axis"></div>';
    cols.forEach((c) => { html += `<div class="heatmap-cell axis">${short[c]}</div>`; });

    cols.forEach((rowLabel, i) => {
        html += `<div class="heatmap-cell axis" style="justify-items:start">${short[rowLabel]}</div>`;
        cols.forEach((colLabel, j) => {
            const v = corr.matrix[i][j];
            html += `<div class="heatmap-cell" style="background:${corrColor(v)}"
                        title="${rowLabel} vs ${colLabel}: r = ${v.toFixed(2)}">${v.toFixed(2)}</div>`;
        });
    });
    html += "</div>";
    wrap.innerHTML = html;
}

/* ---------------- Insights & recommendations ---------------- */
function renderInsights(ins) {
    const icons = {
        currency: "bi-cash-stack", trophy: "bi-trophy", chart: "bi-bar-chart-line",
        calendar: "bi-calendar-event", "calendar-x": "bi-calendar-x",
        person: "bi-person", people: "bi-people", wallet: "bi-wallet2", link: "bi-link-45deg",
    };
    const list = document.getElementById("insights-list");
    list.innerHTML = ins.insights.map((i) => `
        <div class="insight-card">
            <div class="insight-icon"><i class="bi ${icons[i.icon] || "bi-info-circle"}"></i></div>
            <div>
                <div class="insight-title">${i.title}</div>
                <div class="insight-text">${i.text}</div>
            </div>
        </div>
    `).join("") || '<div class="note-box">No data available for the selected filters.</div>';

    const note = document.getElementById("insights-note");
    if (ins.notes && ins.notes.length) {
        note.style.display = "block";
        note.innerHTML = '<i class="bi bi-info-circle me-2"></i>' + ins.notes.join(" ");
    } else {
        note.style.display = "none";
    }

    const reco = document.getElementById("recommendations");
    reco.innerHTML = ins.recommendations.map((r) => `
        <div class="reco-item">
            <div class="reco-num">${r.index}</div>
            <div class="reco-text">${r.text}</div>
        </div>
    `).join("") || '<div class="note-box">No recommendations available.</div>';
}

/* ---------------- Boot (no charts, so no theme hook needed) ---------------- */
document.addEventListener("DOMContentLoaded", async () => {
    await Filters.initMeta();
    Filters.bind(() => loadInsights().catch((e) => console.error(e)));
    loadInsights().catch((e) => console.error(e));
});
