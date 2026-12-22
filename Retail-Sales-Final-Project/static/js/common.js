/* ============================================================
   common.js - shared utilities for every dashboard page
   - light/dark theme handling
   - sidebar (mobile) behaviour
   - fetch helpers & formatters
   - Chart.js global defaults
   ============================================================ */

/* ---------------- Theme (light / dark mode) ---------------- */
const ThemeManager = (() => {
    const KEY = "retail-dashboard-theme";

    function current() {
        return document.documentElement.getAttribute("data-theme") || "light";
    }

    function apply(theme) {
        document.documentElement.setAttribute("data-theme", theme);
        const icon = document.getElementById("theme-icon");
        if (icon) {
            icon.className = theme === "dark" ? "bi bi-sun" : "bi bi-moon-stars";
        }
        localStorage.setItem(KEY, theme);
        document.dispatchEvent(new CustomEvent("themechange", { detail: { theme } }));
    }

    function toggle() {
        apply(current() === "dark" ? "light" : "dark");
    }

    function init() {
        const saved = localStorage.getItem(KEY);
        if (saved) {
            apply(saved);
        }
        const btn = document.getElementById("theme-toggle");
        if (btn) btn.addEventListener("click", toggle);
    }

    return { init, current, apply, toggle };
})();

/* ---------------- Sidebar (mobile) ---------------- */
function initSidebar() {
    const sidebar = document.getElementById("sidebar");
    const backdrop = document.getElementById("sidebar-backdrop");
    const toggle = document.getElementById("sidebar-toggle");
    if (!toggle) return;

    toggle.addEventListener("click", () => {
        sidebar.classList.add("open");
        backdrop.classList.add("show");
    });
    backdrop.addEventListener("click", () => {
        sidebar.classList.remove("open");
        backdrop.classList.remove("show");
    });
}

/* ---------------- Fetch helper ---------------- */
async function fetchJSON(url) {
    const res = await fetch(url, { headers: { Accept: "application/json" } });
    if (!res.ok) {
        throw new Error(`API request failed: ${url} (HTTP ${res.status})`);
    }
    return res.json();
}

/* ---------------- Formatters ---------------- */
const fmt = {
    int: (v) => (v ?? 0).toLocaleString("en-US"),
    money: (v) => (v ?? 0).toLocaleString("en-US", { maximumFractionDigits: 0 }),
    money2: (v) => (v ?? 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
    pct: (v) => `${(v ?? 0).toFixed(1)}%`,
    month: (m) => {
        // "2023-05" -> "May 2023"
        if (!m || !m.includes("-")) return m;
        const [y, mm] = m.split("-");
        const names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
        return `${names[parseInt(mm, 10) - 1]} ${y}`;
    },
    quarter: (q) => (q || "").replace("Q", " Q"),
};

function deltaHTML(value) {
    if (value === null || value === undefined) return '<span class="kpi-delta">—</span>';
    const cls = value >= 0 ? "up" : "down";
    const arrow = value >= 0 ? "▲" : "▼";
    return `<span class="kpi-delta ${cls}">${arrow} ${Math.abs(value).toFixed(1)}%</span>`;
}

/* ---------------- Chart palette (theme-aware) ---------------- */
const PALETTE = {
    primary: "#4f46e5",
    series: ["#4f46e5", "#0ea5e9", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#14b8a6"],
    gender: { Female: "#ec4899", Male: "#3b82f6" },
};

function chartTheme() {
    const dark = ThemeManager.current() === "dark";
    return {
        dark,
        text: dark ? "#cbd5e1" : "#475569",
        titleText: dark ? "#e6eaf2" : "#1e293b",
        grid: dark ? "rgba(148,163,184,0.12)" : "rgba(100,116,139,0.15)",
        tooltipBg: dark ? "#1e293b" : "#0f172a",
    };
}

function applyChartDefaults() {
    const t = chartTheme();
    Chart.defaults.font.family = '"Segoe UI", Inter, system-ui, sans-serif';
    Chart.defaults.font.size = 12;
    Chart.defaults.color = t.text;
    Chart.defaults.borderColor = t.grid;
    // No unnecessary animations - charts draw instantly (professional BI look)
    Chart.defaults.animation = false;
    Chart.defaults.plugins.legend.labels.usePointStyle = true;
    Chart.defaults.plugins.legend.labels.boxWidth = 8;
    Chart.defaults.plugins.tooltip.backgroundColor = t.tooltipBg;
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.plugins.tooltip.cornerRadius = 8;
    Chart.defaults.plugins.tooltip.titleFont = { weight: "600" };
}

/** Destroy and rebuild a chart when theme changes. */
function onThemeChange(handler) {
    document.addEventListener("themechange", () => setTimeout(handler, 60));
}

/* ---------------- Data status indicator (sidebar) ---------------- */
async function initDataStatus() {
    const dot = document.querySelector("#data-status .status-dot");
    const text = document.getElementById("data-status-text");
    try {
        const meta = await fetchJSON("/api/meta/");
        if (meta.has_data) {
            text.textContent = `${fmt.int(meta.total_rows)} records loaded`;
        } else {
            text.textContent = "Database empty";
            if (dot) dot.classList.add("off");
        }
    } catch {
        text.textContent = "API offline";
        if (dot) dot.classList.add("off");
    }
}

/* ---------------- Bootstrap for every page ---------------- */
document.addEventListener("DOMContentLoaded", () => {
    ThemeManager.init();
    applyChartDefaults();
    initSidebar();
    initDataStatus();
});
