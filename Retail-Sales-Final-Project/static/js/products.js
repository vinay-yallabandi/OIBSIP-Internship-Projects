/* ============================================================
   products.js - Product Category Performance page
   Endpoint: /api/category-performance/
   ============================================================ */

let charts = {};

async function loadProducts() {
    const qs = Filters.queryString(Filters.collect());
    const cats = await fetchJSON(`/api/category-performance/${qs}`);
    renderKPIs(cats);
    renderRevenue(cats);
    renderQtyTx(cats);
    renderTable(cats);
}

function renderKPIs(cats) {
    const rows = cats.rows;
    if (!rows.length) {
        ["pkpi-top", "pkpi-qty", "pkpi-tx", "pkpi-count"].forEach((id) =>
            document.getElementById(id).textContent = "—");
        return;
    }
    const topRev = rows[0];
    document.getElementById("pkpi-top").textContent = topRev.category;
    document.getElementById("pkpi-top-foot").textContent =
        `${fmt.money(topRev.revenue)} (${fmt.pct(topRev.revenue_share_pct)} of revenue)`;

    const topQty = [...rows].sort((a, b) => b.quantity - a.quantity)[0];
    document.getElementById("pkpi-qty").textContent = topQty.category;
    document.getElementById("pkpi-qty-foot").textContent = `${fmt.int(topQty.quantity)} units sold`;

    const topTx = [...rows].sort((a, b) => b.transactions - a.transactions)[0];
    document.getElementById("pkpi-tx").textContent = topTx.category;
    document.getElementById("pkpi-tx-foot").textContent = `${fmt.int(topTx.transactions)} transactions`;

    document.getElementById("pkpi-count").textContent = rows.length;
    document.getElementById("pkpi-count-foot").textContent = "Product categories in dataset";
}

function renderRevenue(cats) {
    const t = chartTheme();
    charts.rev?.destroy();
    charts.rev = new Chart(document.getElementById("chart-cat-revenue"), {
        type: "bar",
        data: {
            labels: cats.categories,
            datasets: [{
                label: "Revenue",
                data: cats.rows.map((r) => r.revenue),
                backgroundColor: PALETTE.series.slice(0, cats.categories.length),
                borderRadius: 6,
                maxBarThickness: 56,
            }],
        },
        options: {
            indexAxis: "y",
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { callbacks: { label: (c) => ` Revenue: ${fmt.money(c.parsed.x)}` } },
            },
            scales: {
                x: { grid: { color: t.grid }, ticks: { callback: (v) => fmt.money(v) } },
                y: { grid: { display: false } },
            },
        },
    });
}

function renderQtyTx(cats) {
    const t = chartTheme();
    charts.qty?.destroy();
    charts.qty = new Chart(document.getElementById("chart-cat-qty"), {
        type: "bar",
        data: {
            labels: cats.categories,
            datasets: [
                {
                    label: "Units sold",
                    data: cats.rows.map((r) => r.quantity),
                    backgroundColor: PALETTE.series[1],
                    borderRadius: 5,
                    maxBarThickness: 46,
                },
                {
                    label: "Transactions",
                    data: cats.rows.map((r) => r.transactions),
                    backgroundColor: PALETTE.series[2],
                    borderRadius: 5,
                    maxBarThickness: 46,
                },
            ],
        },
        options: {
            maintainAspectRatio: false,
            plugins: { legend: { position: "top", align: "end" } },
            scales: { y: { beginAtZero: true, grid: { color: t.grid } }, x: { grid: { display: false } } },
        },
    });
}

function renderTable(cats) {
    const body = document.getElementById("cat-table-body");
    body.innerHTML = cats.rows.map((r) => `<tr>
        <td><span class="badge-cat">${r.category}</span></td>
        <td class="num">${fmt.money(r.revenue)}</td>
        <td class="num">${fmt.pct(r.revenue_share_pct)}</td>
        <td class="num">${fmt.int(r.quantity)}</td>
        <td class="num">${fmt.int(r.transactions)}</td>
        <td class="num">${fmt.money2(r.avg_transaction)}</td>
        <td class="num">${fmt.int(r.customers)}</td>
    </tr>`).join("");
}

/* ---------------- Theme re-render ---------------- */
onThemeChange(() => {
    applyChartDefaults();
    loadProducts().catch((e) => console.error(e));
});

/* ---------------- Boot ---------------- */
document.addEventListener("DOMContentLoaded", async () => {
    await Filters.initMeta();
    Filters.bind(() => loadProducts().catch((e) => console.error(e)));
    loadProducts().catch((e) => console.error(e));
});
