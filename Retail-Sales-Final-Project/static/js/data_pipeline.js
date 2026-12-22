/* ============================================================
   data_pipeline.js - renders the live data-quality report from
   /api/data-quality/ on the Data Pipeline page.
   ============================================================ */

async function loadQuality() {
    try {
        const report = await fetchJSON("/api/data-quality/");
        renderQuality(report);
    } catch (e) {
        document.getElementById("quality-report").innerHTML =
            '<div class="note-box"><i class="bi bi-exclamation-triangle me-2"></i>Could not run validation - is the server running?</div>';
    }
}

function row(label, value, cls) {
    return `<div class="qcheck-row"><span>${label}</span><strong class="${cls || ""}">${value}</strong></div>`;
}

function renderQuality(r) {
    const checks = r.checks || {};
    const missing = checks.missing_values_total ?? 0;
    const dupes = checks.duplicate_rows ?? 0;
    const invalidDates = checks.invalid_dates ?? 0;
    const mismatches = checks.total_amount_mismatches ?? 0;
    const negatives = checks.negative_amount_rows ?? 0;

    const ok = (v) => (v ? "qcheck-warn" : "qcheck-ok");
    const yesNo = (v) => (v ? `<span class="qcheck-warn">Yes</span>` : `<span class="qcheck-ok">None</span>`);

    let html = "";
    html += row("Rows read", (r.rows_read ?? 0).toLocaleString("en-US"));
    if (r.date_range) {
        html += row("Date range", `${r.date_range.min} → ${r.date_range.max}`);
        html += row("Months covered", r.date_range.months_covered);
    }
    html += row("Required columns present", checks.required_columns_present ? "Yes" : "No",
        checks.required_columns_present ? "qcheck-ok" : "qcheck-warn");
    html += row("Missing values", yesNo(missing), ok(missing));
    html += row("Duplicate transaction IDs", yesNo(dupes), ok(dupes));
    html += row("Invalid dates", yesNo(invalidDates), ok(invalidDates));
    html += row("Negative amounts", yesNo(negatives), ok(negatives));
    html += row("Total = Qty × Price mismatches", yesNo(mismatches), ok(mismatches));
    html += row("Validation result", r.is_valid ? "PASSED" : "FAILED",
        r.is_valid ? "qcheck-ok" : "qcheck-warn");

    (r.warnings || []).forEach((w) => {
        html += `<div class="note-box" style="margin-top:8px"><i class="bi bi-info-circle me-2"></i>${w}</div>`;
    });

    document.getElementById("quality-report").innerHTML = html;
}

document.addEventListener("DOMContentLoaded", loadQuality);
