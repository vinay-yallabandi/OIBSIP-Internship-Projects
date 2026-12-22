/* ============================================================
   data_explorer.js - Data Explorer page
   Server-side search / filter / sort / pagination against
   /api/transactions/, plus CSV export via /api/export/csv/.
   ============================================================ */

const state = {
    page: 1,
    pageSize: 25,
    sort: "transaction_id",
    order: "asc",
    total: 0,
    pages: 1,
    debounceTimer: null,
};

function queryString() {
    const v = (id) => (document.getElementById(id)?.value || "").trim();
    const p = new URLSearchParams();
    if (v("t-search")) p.set("search", v("t-search"));
    if (v("t-category") && v("t-category") !== "all") p.set("category", v("t-category"));
    if (v("t-gender") && v("t-gender") !== "all") p.set("gender", v("t-gender"));
    if (v("t-start")) p.set("start", v("t-start"));
    if (v("t-end")) p.set("end", v("t-end"));
    if (v("t-min")) p.set("min_amount", v("t-min"));
    if (v("t-max")) p.set("max_amount", v("t-max"));
    p.set("sort", state.sort);
    p.set("order", state.order);
    p.set("page", state.page);
    p.set("page_size", state.pageSize);
    return p.toString();
}

async function loadTable() {
    const data = await fetchJSON(`/api/transactions/?${queryString()}`);
    state.total = data.total;
    state.pages = data.pages;
    state.page = Math.min(data.page, data.pages);
    renderRows(data.rows);
    renderPager();
}

function renderRows(rows) {
    const body = document.getElementById("tx-body");
    if (!rows.length) {
        body.innerHTML = '<tr><td colspan="9" style="text-align:center; color:var(--text-muted); padding:28px">No transactions match the current filters.</td></tr>';
        return;
    }
    body.innerHTML = rows.map((r) => `<tr>
        <td>#${r.transaction_id}</td>
        <td>${r.date}</td>
        <td>${r.customer_id}</td>
        <td>${r.gender}</td>
        <td class="num">${r.age}</td>
        <td><span class="badge-cat">${r.product_category}</span></td>
        <td class="num">${r.quantity}</td>
        <td class="num">${fmt.money(r.price_per_unit)}</td>
        <td class="num" style="font-weight:650">${fmt.money(r.total_amount)}</td>
    </tr>`).join("");
}

function renderPager() {
    document.getElementById("t-count").textContent = `${fmt.int(state.total)} matching transactions`;
    document.getElementById("t-page-info").textContent = `Page ${state.page} of ${state.pages}`;
    document.getElementById("t-prev").disabled = state.page <= 1;
    document.getElementById("t-next").disabled = state.page >= state.pages;
}

/* ---------------- Events ---------------- */
function bindEvents() {
    document.getElementById("t-apply").addEventListener("click", () => { state.page = 1; loadTable().catch(console.error); });
    document.getElementById("t-reset").addEventListener("click", () => {
        ["t-search", "t-start", "t-end", "t-min", "t-max"].forEach((id) => (document.getElementById(id).value = ""));
        document.getElementById("t-category").value = "all";
        document.getElementById("t-gender").value = "all";
        state.page = 1; state.sort = "transaction_id"; state.order = "asc";
        loadTable().catch(console.error);
    });
    document.getElementById("t-search").addEventListener("input", () => {
        clearTimeout(state.debounceTimer);
        state.debounceTimer = setTimeout(() => { state.page = 1; loadTable().catch(console.error); }, 300);
    });
    document.getElementById("t-prev").addEventListener("click", () => { if (state.page > 1) { state.page--; loadTable().catch(console.error); } });
    document.getElementById("t-next").addEventListener("click", () => { if (state.page < state.pages) { state.page++; loadTable().catch(console.error); } });
    document.getElementById("t-page-size").addEventListener("change", (e) => {
        state.pageSize = parseInt(e.target.value, 10); state.page = 1; loadTable().catch(console.error);
    });
    document.querySelectorAll("#tx-table th.sortable").forEach((th) => {
        th.addEventListener("click", () => {
            const field = th.dataset.sort;
            if (state.sort === field) {
                state.order = state.order === "asc" ? "desc" : "asc";
            } else {
                state.sort = field; state.order = "asc";
            }
            loadTable().catch(console.error);
        });
    });
}

/* ---------------- Boot ---------------- */
document.addEventListener("DOMContentLoaded", async () => {
    try {
        const meta = await fetchJSON("/api/meta/");
        const catSel = document.getElementById("t-category");
        const genSel = document.getElementById("t-gender");
        if (meta.has_data) {
            // Category dropdown - remove duplicates
            if (catSel) {
                catSel.innerHTML = '<option value="all" selected>All</option>';

                const uniqueCategories = [
                    ...new Map(
                        meta.categories
                            .map(c => String(c).trim())
                            .filter(c => c !== "")
                            .map(c => [c.toLowerCase(), c])
                    ).values()
                ];

                uniqueCategories.forEach((category) => {
                    const o = document.createElement("option");
                    o.value = category;
                    o.textContent = category;
                    catSel.appendChild(o);
                });
            }

            // Gender dropdown - exactly three options
            if (genSel) {
                genSel.innerHTML = `
                    <option value="all" selected>All</option>
                    <option value="Female">Female</option>
                    <option value="Male">Male</option>
                `;
            }            ["t-start", "t-end"].forEach((id) => {
                const el = document.getElementById(id);
                el.min = meta.date_min; el.max = meta.date_max;
            });
        }
    } catch (e) {
        console.error("meta failed", e);
    }
    bindEvents();
    loadTable().catch(console.error);
});
