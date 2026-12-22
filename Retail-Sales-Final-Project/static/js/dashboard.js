/* ============================================================
   dashboard.js - Dashboard Overview page
   Fetches /api/dashboard/ (single combined payload) and renders
   KPI cards, monthly trend, quarterly bars, category/gender/age
   charts and the insights teaser. Re-renders on filter & theme
   changes. All values come from the Django API - none hard-coded.
   ============================================================ */

let charts = {};
let lastPayload = null;

async function loadDashboard() {
    const qs = Filters.queryString(Filters.collect());
    const data = await fetchJSON(`/api/dashboard/${qs}`);
    lastPayload = data;
    renderKPIs(data.kpis);
    renderMonthly(data.monthly);
    renderQuarterly(data.quarterly);
    renderCategory(data.categories);
    renderGender(data.gender);
    renderAge(data.age_groups);
    renderInsights(data.insights);
}

/* ---------------- KPI cards ---------------- */
function renderKPIs(k) {
    document.getElementById("kpi-revenue").textContent = fmt.money(k.total_revenue);
    document.getElementById("kpi-transactions").textContent = fmt.int(k.total_transactions);
    document.getElementById("kpi-avg").textContent = fmt.money2(k.avg_transaction_value);
    document.getElementById("kpi-customers").textContent = fmt.int(k.total_customers);
    document.getElementById("kpi-quantity").textContent = fmt.int(k.total_quantity);

    document.getElementById("kpi-revenue-foot").textContent =
        k.total_transactions ? `Avg basket: ${fmt.money2(k.avg_transaction_value)}` : "No data in range";
    document.getElementById("kpi-transactions-foot").textContent =
        k.total_customers ? `${fmt.int(k.total_customers)} unique customers` : "—";
    document.getElementById("kpi-avg-foot").textContent =
        k.total_transactions ? `${fmt.money2(k.total_revenue / k.total_transactions)} per order` : "—";
    document.getElementById("kpi-customers-foot").textContent =
        k.total_transactions ? `${fmt.money2(k.total_transactions ? k.total_revenue / k.total_customers : 0)} revenue / customer` : "—";
    document.getElementById("kpi-quantity-foot").textContent =
        k.total_transactions ? `Avg ${fmt.money2(k.total_quantity / k.total_transactions)} units / transaction` : "—";
}

/* ---------------- Charts ---------------- */
function renderMonthly(m) {
    const ctx = document.getElementById("chart-monthly");
    const t = chartTheme();
    const labels = m.labels.map(fmt.month);
    const gradient = ctx.getContext("2d").createLinearGradient(0, 0, 0, 320);
    gradient.addColorStop(0, "rgba(79,70,229,0.28)");
    gradient.addColorStop(1, "rgba(79,70,229,0.02)");

    charts.monthly?.destroy();
    charts.monthly = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label: "Revenue",
                data: m.revenue,
                borderColor: PALETTE.primary,
                backgroundColor: gradient,
                fill: true,
                tension: 0.35,
                pointRadius: 3,
                pointHoverRadius: 5,
                borderWidth: 2.5,
            }],
        },
        options: {
            maintainAspectRatio: false,
            interaction: { mode: "index", intersect: false },
            plugins: {
                legend: { display: false },
                tooltip: { callbacks: { label: (c) => ` Revenue: ${fmt.money(c.parsed.y)}` } },
            },
            scales: {
                y: { grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } },
                x: { grid: { display: false } },
            },
        },
    });
}

function renderQuarterly(q) {
    const t = chartTheme();
    charts.quarterly?.destroy();
    charts.quarterly = new Chart(document.getElementById("chart-quarterly"), {
        type: "bar",
        data: {
            labels: q.labels.map(fmt.quarter),
            datasets: [{
                label: "Revenue",
                data: q.revenue,
                backgroundColor: PALETTE.series[0],
                borderRadius: 6,
                maxBarThickness: 46,
            }],
        },
        options: {
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { callbacks: { label: (c) => ` Revenue: ${fmt.money(c.parsed.y)}` } },
            },
            scales: {
                y: { grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } },
                x: { grid: { display: false } },
            },
        },
    });
}

function renderCategory(cats) {
    charts.category?.destroy();
    charts.category = new Chart(document.getElementById("chart-category"), {
        type: "doughnut",
        data: {
            labels: cats.categories,
            datasets: [{
                data: cats.rows.map((r) => r.revenue),
                backgroundColor: PALETTE.series.slice(0, cats.categories.length),
                borderWidth: 0,
                hoverOffset: 6,
            }],
        },
        options: {
            maintainAspectRatio: false,
            cutout: "62%",
            plugins: {
                legend: { position: "bottom" },
                tooltip: {
                    callbacks: {
                        label: (c) => ` ${c.label}: ${fmt.money(c.parsed)}`,
                    },
                },
            },
        },
    });
}

function renderGender(g) {
    charts.gender?.destroy();
    charts.gender = new Chart(document.getElementById("chart-gender"), {
        type: "doughnut",
        data: {
            labels: g.labels,
            datasets: [{
                data: g.pct,
                backgroundColor: g.labels.map((l) => PALETTE.gender[l] || PALETTE.series[0]),
                borderWidth: 0,
                hoverOffset: 6,
            }],
        },
        options: {
            maintainAspectRatio: false,
            cutout: "62%",
            plugins: {
                legend: { position: "bottom" },
                tooltip: {
                    callbacks: {
                        label: (c) => ` ${c.label}: ${c.parsed}% of transactions`,
                    },
                },
            },
        },
    });
}

function renderAge(age) {
    const t = chartTheme();
    charts.age?.destroy();
    charts.age = new Chart(document.getElementById("chart-age"), {
        type: "bar",
        data: {
            labels: age.labels,
            datasets: [{
                label: "Customers",
                data: age.customers,
                backgroundColor: PALETTE.series[1],
                borderRadius: 5,
                maxBarThickness: 40,
            }],
        },
        options: {
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { color: t.grid }, beginAtZero: true },
                x: { grid: { display: false } },
            },
        },
    });
}

/* ---------------- Insights teaser ---------------- */
function renderInsights(ins) {
    const box = document.getElementById("insights-teaser");
    const icons = {
        currency: "bi-cash-stack", trophy: "bi-trophy", chart: "bi-bar-chart-line",
        calendar: "bi-calendar-event", "calendar-x": "bi-calendar-x",
        person: "bi-person", people: "bi-people", wallet: "bi-wallet2", link: "bi-link-45deg",
    };
    box.innerHTML = ins.insights.slice(0, 3).map((i) => `
        <div class="insight-card">
            <div class="insight-icon"><i class="bi ${icons[i.icon] || "bi-info-circle"}"></i></div>
            <div>
                <div class="insight-title">${i.title}</div>
                <div class="insight-text">${i.text}</div>
            </div>
        </div>
    `).join("");
}

/* ---------------- Theme re-render ---------------- */
onThemeChange(() => {
    applyChartDefaults();
    if (lastPayload) {
        renderMonthly(lastPayload.monthly);
        renderQuarterly(lastPayload.quarterly);
        renderCategory(lastPayload.categories);
        renderGender(lastPayload.gender);
        renderAge(lastPayload.age_groups);
    }
});

/* ---------------- Boot ---------------- */
document.addEventListener("DOMContentLoaded", async () => {
    await Filters.initMeta();
    Filters.bind(() => loadDashboard().catch(showError));
    loadDashboard().catch(showError);
});

function showError(e) {
    console.error(e);
    document.getElementById("insights-teaser").innerHTML =
        '<div class="note-box"><i class="bi bi-exclamation-triangle me-2"></i>' +
        "Failed to load data. Is the Django server running and the database imported?" +
        "</div>";
}
