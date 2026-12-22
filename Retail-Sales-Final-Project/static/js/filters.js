/* Shared filter-bar behaviour: populate options, collect filters, re-render.
   Each analytics page calls initFilters(onApply) with its render function. */

const Filters = {
    state: { start: null, end: null, category: "all", gender: "all" },

    async initMeta() {
        try {
            const meta = await fetchJSON("/api/meta/");
            const catSel = document.getElementById("f-category");
            const genSel = document.getElementById("f-gender");
            if (catSel && meta.has_data) {
                catSel.innerHTML = '<option value="all" selected>All categories</option>';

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

            if (genSel && meta.has_data) {
                genSel.innerHTML = `
                    <option value="all" selected>All</option>
                    <option value="Female">Female</option>
                    <option value="Male">Male</option>
                `;
            }
            if (meta.has_data) {
                const startInput = document.getElementById("f-start");
                const endInput = document.getElementById("f-end");
                if (startInput) startInput.min = meta.date_min;
                if (startInput) startInput.max = meta.date_max;
                if (endInput) endInput.min = meta.date_min;
                if (endInput) endInput.max = meta.date_max;
                Filters._range = { min: meta.date_min, max: meta.date_max };
            }
        } catch (e) {
            console.error("Failed to load filter metadata", e);
        }
    },

    collect() {
        const v = (id) => (document.getElementById(id)?.value || "").trim();
        return {
            start: v("f-start") || null,
            end: v("f-end") || null,
            category: v("f-category") || "all",
            gender: v("f-gender") || "all",
        };
    },

    queryString(f) {
        const p = new URLSearchParams();
        if (f.start) p.set("start", f.start);
        if (f.end) p.set("end", f.end);
        if (f.category && f.category !== "all") p.set("category", f.category);
        if (f.gender && f.gender !== "all") p.set("gender", f.gender);
        const s = p.toString();
        return s ? `?${s}` : "";
    },

    reset() {
        document.getElementById("f-start").value = "";
        document.getElementById("f-end").value = "";
        document.getElementById("f-category").value = "all";
        document.getElementById("f-gender").value = "all";
    },

    /** Wire up events. onApply(filters) is called on Apply / Reset. */
    bind(onApply) {
        document.getElementById("f-apply")?.addEventListener("click", () => onApply(Filters.collect()));
        document.getElementById("f-reset")?.addEventListener("click", () => {
            Filters.reset();
            onApply(Filters.collect());
        });
    },
};
