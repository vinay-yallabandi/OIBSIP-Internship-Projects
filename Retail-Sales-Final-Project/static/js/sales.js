/* ============================================================
   sales.js - Sales Analysis page
   Endpoints: /api/monthly-sales/, /api/quarterly-sales/,
              /api/dashboard/ (KPIs reused for the strip)
   ============================================================ */

let charts = {};

async function loadSales() {
    const qs = Filters.queryString(Filters.collect());
    const [monthly, quarterly, dash] = await Promise.all([
        fetchJSON(`/api/monthly-sales/${qs}`),
        fetchJSON(`/api/quarterly-sales/${qs}`),
        fetchJSON(`/api/dashboard/${qs}`),
    ]);
    renderKPIs(dash, monthly.monthly, quarterly.quarterly);
    renderMonthlyDual(monthly.monthly);
    renderMonthlyCategory(monthly.monthly_category);
    renderQuarterlyDual(quarterly.quarterly);
    renderMonthlyTable(monthly.monthly);
}

/* ---------------- KPI strip ---------------- */
function renderKPIs(dash, monthly, quarterly) {
    const k = dash.kpis;
    document.getElementById("skpi-revenue").textContent = fmt.money(k.total_revenue);
    document.getElementById("skpi-revenue-foot").textContent =
        `${fmt.int(k.total_transactions)} transactions`;

    // best month (complete months only - matches the notebook logic)
    const complete = monthly.labels
        .map((m, i) => ({ m, r: monthly.revenue[i] }))
        .filter((x) => !(dash.insights.partial_months || []).includes(x.m));
    if (complete.length) {
        const best = complete.reduce((a, b) => (b.r > a.r ? b : a));
        document.getElementById("skpi-best-month").textContent = fmt.month(best.m);
        document.getElementById("skpi-best-month-foot").textContent = `Revenue: ${fmt.money(best.r)}`;
    } else {
        document.getElementById("skpi-best-month").textContent = "—";
        document.getElementById("skpi-best-month-foot").textContent = "";
    }

    if (quarterly.labels.length) {
        let bi = 0;
        quarterly.revenue.forEach((r, i) => { if (r > quarterly.revenue[bi]) bi = i; });
        document.getElementById("skpi-best-quarter").textContent = fmt.quarter(quarterly.labels[bi]);
        document.getElementById("skpi-best-quarter-foot").textContent = `Revenue: ${fmt.money(quarterly.revenue[bi])}`;
    }

    const n = monthly.revenue.length;
    const avgMonth = n ? monthly.revenue.reduce((a, b) => a + b, 0) / n : 0;
    document.getElementById("skpi-avg-month").textContent = fmt.money(avgMonth);
    document.getElementById("skpi-avg-month-foot").textContent = `Across ${n} month(s)`;
}

/* ---------------- Charts ---------------- */
function renderMonthlyDual(m) {
    const t = chartTheme();
    charts.monthlyDual?.destroy();
    charts.monthlyDual = new Chart(document.getElementById("chart-monthly-dual"), {
        data: {
            labels: m.labels.map(fmt.month),
            datasets: [
                {
                    type: "line",
                    label: "Revenue",
                    data: m.revenue,
                    borderColor: PALETTE.primary,
                    backgroundColor: PALETTE.primary,
                    yAxisID: "y",
                    tension: 0.35,
                    pointRadius: 3,
                    borderWidth: 2.5,
                },
                {
                    type: "bar",
                    label: "Transactions",
                    data: m.transactions,
                    backgroundColor: "rgba(14,165,233,0.55)",
                    borderRadius: 4,
                    yAxisID: "y1",
                    maxBarThickness: 30,
                },
            ],
        },
        options: {
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: { position: "top", align: "end" },
                tooltip: { callbacks: { label: (c) => ` ${c.dataset.label}: ${fmt.int(c.parsed.y)}` } },
            },
            scales: {
                y: {
                    position: "left", grid: { color: t.grid },
                    ticks: { callback: (v) => fmt.money(v) }, title: { display: true, text: "Revenue" },
                },
                y1: {
                    position: "right", grid: { drawOnChartArea: false }, beginAtZero: true,
                    title: { display: true, text: "Transactions" },
                },
                x: { grid: { display: false } },
            },
        },
    });
}

function renderMonthlyCategory(mc) {
    const t = chartTheme();
    charts.monthlyCat?.destroy();
    charts.monthlyCat = new Chart(document.getElementById("chart-monthly-category"), {
        type: "bar",
        data: {
            labels: mc.labels.map(fmt.month),
            datasets: mc.categories.map((cat, i) => ({
                label: cat,
                data: mc.series[cat],
                backgroundColor: PALETTE.series[i % PALETTE.series.length],
                borderRadius: 3,
                maxBarThickness: 26,
            })),
        },
        options: {
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "top", align: "end" },
                tooltip: { callbacks: { label: (c) => ` ${c.dataset.label}: ${fmt.money(c.parsed.y)}` } },
            },
            scales: {
                y: { stacked: true, grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } },
                x: { stacked: true, grid: { display: false } },
            },
        },
    });
}

function renderQuarterlyDual(q) {
    const t = chartTheme();
    charts.quarterlyDual?.destroy();
    charts.quarterlyDual = new Chart(document.getElementById("chart-quarterly-dual"), {
        type: "bar",
        data: {
            labels: q.labels.map(fmt.quarter),
            datasets: [
                {
                    label: "Revenue",
                    data: q.revenue,
                    backgroundColor: PALETTE.series[2],
                    borderRadius: 6,
                    maxBarThickness: 44,
                },
            ],
        },
        options: {
            maintainAspectRatio: false,
            plugins: { legend: { display: false },
                tooltip: { callbacks: { label: (c) => ` Revenue: ${fmt.money(c.parsed.y)} | Transactions: ${q.transactions[c.dataIndex]}` } },
            },
            scales: {
                y: { grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } },
                x: { grid: { display: false } },
            },
        },
    });
}

/* ---------------- Monthly table ---------------- */
function renderMonthlyTable(m) {
    const body = document.getElementById("monthly-table-body");
    body.innerHTML = m.labels.map((mo, i) => {
        const rev = m.revenue[i];
        const tx = m.transactions[i];
        return `<tr>
            <td>${fmt.month(mo)}</td>
            <td class="num">${fmt.money(rev)}</td>
            <td class="num">${fmt.int(tx)}</td>
            <td class="num">${fmt.money2(tx ? rev / tx : 0)}</td>
        </tr>`;
    }).join("");
}

/* ---------------- Theme re-render ---------------- */
onThemeChange(() => {
    applyChartDefaults();
    loadSales().catch((e) => console.error(e));
});

/* ---------------- Boot ---------------- */
document.addEventListener("DOMContentLoaded", async () => {
    await Filters.initMeta();
    Filters.bind(() => loadSales().catch((e) => console.error(e)));
    loadSales().catch((e) => console.error(e));
});
