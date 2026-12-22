/* ============================================================
   customers.js - Customer Demographics page
   Endpoint: /api/demographics/ (+ /api/dashboard/ for gender-
   category and age-gender series).
   ============================================================ */

let charts = {};

async function loadCustomers() {
    const qs = Filters.queryString(Filters.collect());
    const [demo, dash] = await Promise.all([
        fetchJSON(`/api/demographics/${qs}`),
        fetchJSON(`/api/dashboard/${qs}`),
    ]);
    renderKPIs(dash.kpis, demo);
    renderGenderSplit(demo.gender);
    renderGenderRevenue(demo.gender);
    renderAgeGender(dash.age_gender);
    renderAgeRevenue(demo.age_groups);
    renderGenderCategory(dash.gender_category);
    renderAgeTable(demo.age_groups, dash.kpis);
}

/* ---------------- KPI strip ---------------- */
function renderKPIs(k, demo) {
    const g = demo.gender;
    const idxOf = (label) => g.labels.indexOf(label);
    const fi = idxOf("Female");
    const mi = idxOf("Male");
    document.getElementById("ckpi-female").textContent = fi >= 0 ? fmt.pct(g.pct[fi]) : "—";
    document.getElementById("ckpi-female-foot").textContent = fi >= 0 ? `${fmt.int(g.customers[fi])} customers` : "—";
    document.getElementById("ckpi-male").textContent = mi >= 0 ? fmt.pct(g.pct[mi]) : "—";
    document.getElementById("ckpi-male-foot").textContent = mi >= 0 ? `${fmt.int(g.customers[mi])} customers` : "—";

    const age = demo.age_groups;
    if (age.customers.length) {
        let bi = 0;
        age.customers.forEach((c, i) => { if (c > age.customers[bi]) bi = i; });
        document.getElementById("ckpi-top-age").textContent = `${age.labels[bi]} yrs`;
        document.getElementById("ckpi-top-age-foot").textContent =
            `${fmt.int(age.customers[bi])} customers | ${fmt.money(age.revenue[bi])} revenue`;
    }

    document.getElementById("ckpi-avg-spend").textContent =
        k.total_customers ? fmt.money2(k.total_revenue / k.total_customers) : "—";
    document.getElementById("ckpi-avg-spend-foot").textContent = "Revenue per unique customer";
}

/* ---------------- Charts ---------------- */
function renderGenderSplit(g) {
    charts.split?.destroy();
    charts.split = new Chart(document.getElementById("chart-gender-split"), {
        type: "doughnut",
        data: {
            labels: g.labels,
            datasets: [{
                data: g.pct,
                backgroundColor: g.labels.map((l) => PALETTE.gender[l] || PALETTE.series[0]),
                borderWidth: 0, hoverOffset: 6,
            }],
        },
        options: {
            maintainAspectRatio: false, cutout: "62%",
            plugins: {
                legend: { position: "bottom" },
                tooltip: { callbacks: { label: (c) => ` ${c.label}: ${c.parsed}% of transactions` } },
            },
        },
    });
}

function renderGenderRevenue(g) {
    const t = chartTheme();
    charts.rev?.destroy();
    charts.rev = new Chart(document.getElementById("chart-gender-revenue"), {
        type: "bar",
        data: {
            labels: g.labels,
            datasets: [{
                label: "Revenue",
                data: g.revenue,
                backgroundColor: g.labels.map((l) => PALETTE.gender[l] || PALETTE.series[0]),
                borderRadius: 6,
                maxBarThickness: 60,
            }],
        },
        options: {
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { callbacks: { label: (c) => ` Revenue: ${fmt.money(c.parsed.y)}` } },
            },
            scales: { y: { grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } }, x: { grid: { display: false } } },
        },
    });
}

function renderAgeGender(ag) {
    const t = chartTheme();
    charts.ageGender?.destroy();
    charts.ageGender = new Chart(document.getElementById("chart-age-gender"), {
        type: "bar",
        data: {
            labels: ag.labels,
            datasets: Object.entries(ag.series).map(([gender, series]) => ({
                label: gender,
                data: series,
                backgroundColor: PALETTE.gender[gender] || PALETTE.series[0],
                borderRadius: 4,
                maxBarThickness: 26,
            })),
        },
        options: {
            maintainAspectRatio: false,
            plugins: { legend: { position: "bottom" } },
            scales: {
                y: { stacked: false, beginAtZero: true, grid: { color: t.grid } },
                x: { grid: { display: false } },
            },
        },
    });
}

function renderAgeRevenue(age) {
    const t = chartTheme();
    charts.ageRev?.destroy();
    charts.ageRev = new Chart(document.getElementById("chart-age-revenue"), {
        data: {
            labels: age.labels,
            datasets: [
                {
                    type: "bar",
                    label: "Revenue",
                    data: age.revenue,
                    backgroundColor: PALETTE.series[0],
                    borderRadius: 5,
                    maxBarThickness: 44,
                },
                {
                    type: "line",
                    label: "Avg spend / transaction",
                    data: age.avg_spend,
                    borderColor: PALETTE.series[3],
                    backgroundColor: PALETTE.series[3],
                    tension: 0.3,
                    pointRadius: 4,
                    borderWidth: 2,
                },
            ],
        },
        options: {
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "top", align: "end" },
                tooltip: { callbacks: { label: (c) => ` ${c.dataset.label}: ${fmt.money2(c.parsed.y)}` } },
            },
            scales: { y: { grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } }, x: { grid: { display: false } } },
        },
    });
}

function renderGenderCategory(gc) {
    const t = chartTheme();
    charts.genCat?.destroy();
    charts.genCat = new Chart(document.getElementById("chart-gender-category"), {
        type: "bar",
        data: {
            labels: gc.labels,
            datasets: Object.entries(gc.series).map(([gender, series]) => ({
                label: gender,
                data: series,
                backgroundColor: PALETTE.gender[gender] || PALETTE.series[0],
                borderRadius: 4,
                maxBarThickness: 50,
            })),
        },
        options: {
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "bottom" },
                tooltip: { callbacks: { label: (c) => ` ${c.dataset.label}: ${fmt.money(c.parsed.y)}` } },
            },
            scales: {
                y: { stacked: true, grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } },
                x: { stacked: true, grid: { display: false } },
            },
        },
    });
}

/* ---------------- Age group table ---------------- */
function renderAgeTable(age, k) {
    const body = document.getElementById("age-table-body");
    body.innerHTML = age.labels.map((label, i) => {
        const tx = age.revenue[i] && age.avg_spend[i]
            ? Math.round(age.revenue[i] / age.avg_spend[i]) : 0;
        return `<tr>
            <td><span class="badge-cat">${label}</span></td>
            <td class="num">${fmt.int(age.customers[i])}</td>
            <td class="num">${fmt.int(tx)}</td>
            <td class="num">${fmt.money(age.revenue[i])}</td>
            <td class="num">${fmt.money2(age.avg_spend[i])}</td>
        </tr>`;
    }).join("");
}

/* ---------------- Theme re-render ---------------- */
onThemeChange(() => {
    applyChartDefaults();
    loadCustomers().catch((e) => console.error(e));
});

/* ---------------- Boot ---------------- */
document.addEventListener("DOMContentLoaded", async () => {
    await Filters.initMeta();
    Filters.bind(() => loadCustomers().catch((e) => console.error(e)));
    loadCustomers().catch((e) => console.error(e));
});
