/* ============================================================
   OIBSIP INTELLIGENCE â€” app.js
   Router, theme, backend health, API integration, validation,
   and result rendering. No external dependencies.
   ============================================================ */

"use strict";

/* ------------------------------------------------------------
   0. CONFIGURATION
   ------------------------------------------------------------
   API base resolution order:
   1. window.OIBSIP_API_BASE  (optional global override)
   2. Same origin (frontend served by FastAPI itself)
   3. http://127.0.0.1:8000   (local uvicorn development server)

   The first base whose /health responds OK wins. */

const API_CANDIDATES = [
    "",
    "http://127.0.0.1:8000",
    "http://localhost:8000"
];

const HEALTH_POLL_MS = 30000;

const ENDPOINTS = {
    health: "/health",
    house: "/predict/house",
    wine: "/predict/wine",
    fraud: "/predict/fraud"
};

/* Canonical backend response contract (backend must match):
   GET  /health        -> { "status": "ok", "models_loaded": 3, "models": [...] }
   POST /predict/house -> { "success": true, "model": "...", "prediction": 528600.0 }
   POST /predict/wine  -> { "success": true, "model": "...", "prediction": 6,
                            "confidence": 0.82, "probabilities": { "5": 0.12, "6": 0.82, ... } }
   POST /predict/fraud -> { "success": true, "model": "...", "prediction": "Fraud" | "Normal",
                            "fraud_probability": 0.91 }
   The extractors below also tolerate common key variants so minor backend
   renames do not break the UI. */

/* ------------------------------------------------------------
   1. STATE
   ------------------------------------------------------------ */

const state = {
    apiBase: null,          // resolved API base, e.g. "" or "http://127.0.0.1:8000"
    healthTimer: null,
    healthChecked: false
};

const PAGE_TITLES = {
    overview: "Overview",
    house: "House Prediction",
    wine: "Wine Quality",
    fraud: "Fraud Detection"
};

/* ------------------------------------------------------------
   2. DOM HELPERS
   ------------------------------------------------------------ */

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

function escapeHTML(value) {
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function formatMoney(value) {
    const num = Number(value);
    if (!Number.isFinite(num)) return String(value);
    return num.toLocaleString("en-US", {
        style: "currency",
        currency: "USD",
        maximumFractionDigits: 0
    });
}

function formatPercent(value) {
    const num = Number(value);
    if (!Number.isFinite(num)) return String(value);
    return (num * 100).toFixed(1) + "%";
}

/* ------------------------------------------------------------
   3. TOASTS
   ------------------------------------------------------------ */

function showToast(message, kind = "info", duration = 4200) {
    const region = $("#toast-region");
    if (!region) return;

    const toast = document.createElement("div");
    toast.className = `toast ${kind}`;
    toast.setAttribute("role", "status");
    toast.textContent = message;
    region.appendChild(toast);

    window.setTimeout(() => {
        toast.classList.add("leaving");
        window.setTimeout(() => toast.remove(), 260);
    }, duration);
}

/* ------------------------------------------------------------
   4. THEME
   ------------------------------------------------------------ */

function initTheme() {
    const button = $("#theme-toggle");
    if (!button) return;

    button.addEventListener("click", () => {
        const root = document.documentElement;
        const next = root.dataset.theme === "dark" ? "light" : "dark";
        root.dataset.theme = next;
        try {
            localStorage.setItem("oibsip-theme", next);
        } catch (e) { /* storage unavailable â€” theme still applies for this session */ }
        button.title = next === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode";
    });
}

/* ------------------------------------------------------------
   5. ROUTER
   ------------------------------------------------------------ */

function showPage(pageName, { updateHash = true } = {}) {
    const valid = Object.prototype.hasOwnProperty.call(PAGE_TITLES, pageName);
    const name = valid ? pageName : "overview";

    $$(".page").forEach(page => {
        const isActive = page.id === name;
        page.classList.toggle("active", isActive);
        page.hidden = !isActive;
    });

    $$("[data-page]").forEach(link => {
        link.classList.toggle("active", link.dataset.page === name);
    });

    const breadcrumb = $("#breadcrumb-page");
    const heading = $("#page-heading");
    if (breadcrumb) breadcrumb.textContent = PAGE_TITLES[name];
    if (heading) heading.textContent = PAGE_TITLES[name];

    if (updateHash) {
        try {
            window.history.replaceState(null, "", `#${name}`);
        } catch (e) { /* ignore */ }
    }

    closeSidebar();
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function initRouter() {
    $$("[data-page]").forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();
            showPage(link.dataset.page);
        });
    });

    $$("[data-open]").forEach(button => {
        button.addEventListener("click", () => showPage(button.dataset.open));
    });

    // "Explore Projects" scrolls to the project cards inside the overview page.
    $$("[data-scroll-to]").forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();
            const target = document.getElementById(link.dataset.scrollTo);
            if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
        });
    });

    // Deep-linking: #house, #wine, #fraud, #overview
    const initial = (window.location.hash || "#overview").replace("#", "");
    showPage(initial, { updateHash: false });

    window.addEventListener("hashchange", () => {
        const name = (window.location.hash || "#overview").replace("#", "");
        showPage(name, { updateHash: false });
    });
}

/* ------------------------------------------------------------
   6. MOBILE SIDEBAR
   ------------------------------------------------------------ */

function closeSidebar() {
    const sidebar = $("#sidebar");
    const backdrop = $("#sidebar-backdrop");
    const menuButton = $("#menu-button");
    if (!sidebar) return;
    sidebar.classList.remove("open");
    if (backdrop) backdrop.hidden = true;
    if (menuButton) menuButton.setAttribute("aria-expanded", "false");
}

function initSidebar() {
    const sidebar = $("#sidebar");
    const backdrop = $("#sidebar-backdrop");
    const menuButton = $("#menu-button");
    if (!sidebar || !menuButton) return;

    menuButton.addEventListener("click", () => {
        const open = !sidebar.classList.contains("open");
        sidebar.classList.toggle("open", open);
        if (backdrop) backdrop.hidden = !open;
        menuButton.setAttribute("aria-expanded", String(open));
    });

    if (backdrop) {
        backdrop.addEventListener("click", closeSidebar);
    }

    document.addEventListener("keydown", event => {
        if (event.key === "Escape") closeSidebar();
    });
}

/* ------------------------------------------------------------
   7. BACKEND HEALTH
   ------------------------------------------------------------ */

function setBackendStatus(online, detail = "") {
    const dots = [$("#sidebar-status-dot"), $("#live-dot")].filter(Boolean);
    const texts = [$("#sidebar-status-text"), $("#live-text")].filter(Boolean);

    dots.forEach(dot => {
        dot.classList.toggle("online", online);
        dot.classList.toggle("offline", !online);
    });

    texts.forEach(el => {
        if (el.id === "live-text") {
            el.textContent = online ? "SYSTEM ONLINE" : "SYSTEM OFFLINE";
        } else {
            el.textContent = online
                ? (detail ? `Backend Online Â· ${detail}` : "Backend Online")
                : "Backend Offline";
        }
    });
}

async function tryFetchHealth(base) {
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 4000);

    try {
        const response = await fetch(`${base}${ENDPOINTS.health}`, {
            method: "GET",
            signal: controller.signal,
            headers: { "Accept": "application/json" }
        });
        if (!response.ok) return null;
        const data = await response.json();
        return data;
    } catch (e) {
        return null;
    } finally {
        window.clearTimeout(timeout);
    }
}

async function checkHealth({ allowBaseDiscovery = false } = {}) {
    let health = null;

    if (window.OIBSIP_API_BASE) {
        state.apiBase = String(window.OIBSIP_API_BASE).replace(/\/$/, "");
        health = await tryFetchHealth(state.apiBase);
    } else if (allowBaseDiscovery || !state.healthChecked) {
        for (const base of API_CANDIDATES) {
            health = await tryFetchHealth(base);
            if (health) {
                state.apiBase = base;
                break;
            }
        }
        state.healthChecked = true;
    } else if (state.apiBase !== null) {
        health = await tryFetchHealth(state.apiBase);
    }

    if (health && state.apiBase === null) {
        state.apiBase = "";
    }

    const online = Boolean(health);
    let detail = "";
    if (health) {
        const loaded = Number(health.models_loaded ?? (Array.isArray(health.models) ? health.models.length : NaN));
        detail = Number.isFinite(loaded) ? `${loaded}/3 models` : "";
    }

    setBackendStatus(online, detail);
    return online;
}

function startHealthPolling() {
    checkHealth({ allowBaseDiscovery: true });
    state.healthTimer = window.setInterval(() => checkHealth(), HEALTH_POLL_MS);
    window.addEventListener("online", () => checkHealth());
}

/* ------------------------------------------------------------
   8. FRAUD V-FIELD GENERATION (V1â€“V28)
   ------------------------------------------------------------ */

function buildFraudFields() {
    const containers = {
        1: $("#fraud-v-fields-1"),   // V1â€“V14
        2: $("#fraud-v-fields-2")    // V15â€“V28
    };
    if (!containers[1] || !containers[2]) return;

    for (let i = 1; i <= 28; i++) {
        const wrapper = document.createElement("div");
        wrapper.className = "field";

        const label = document.createElement("label");
        label.setAttribute("for", `fraud-v${i}`);
        label.textContent = `V${i}`;

        const input = document.createElement("input");
        input.type = "number";
        input.id = `fraud-v${i}`;
        input.name = `v${i}`;
        input.step = "any";
        input.required = true;
        input.autocomplete = "off";
        input.placeholder = "0.0";

        wrapper.appendChild(label);
        wrapper.appendChild(input);
        containers[i <= 14 ? 1 : 2].appendChild(wrapper);
    }
}

/* ------------------------------------------------------------
   9. FORM VALIDATION
   ------------------------------------------------------------ */

function validateForm(form) {
    const errors = [];

    $$("input, select", form).forEach(input => {
        input.classList.remove("invalid");

        if (input.type === "number" && input.value.trim() === "" && input.required) {
            errors.push(`"${fieldLabel(input)}" is required.`);
            input.classList.add("invalid");
            return;
        }

        if (input.value.trim() === "") return;

        if (input.type === "number") {
            const value = Number(input.value);
            if (!Number.isFinite(value)) {
                errors.push(`"${fieldLabel(input)}" must be a number.`);
                input.classList.add("invalid");
                return;
            }
            const min = input.min !== "" ? Number(input.min) : null;
            const max = input.max !== "" ? Number(input.max) : null;
            if (min !== null && value < min) {
                errors.push(`"${fieldLabel(input)}" must be â‰¥ ${min}.`);
                input.classList.add("invalid");
            }
            if (max !== null && value > max) {
                errors.push(`"${fieldLabel(input)}" must be â‰¤ ${max}.`);
                input.classList.add("invalid");
            }
        }
    });

    return errors;
}

function fieldLabel(input) {
    const label = $(`label[for="${input.id}"]`);
    return label ? label.textContent.trim() : input.name;
}

function collectPayload(form, { includeEmptyOptional = false } = {}) {
    const payload = {};

    $$("input, select", form).forEach(input => {
        if (!input.name) return;

        const key = form.id === "fraud-form" ? (input.name === "time" ? "Time" : input.name === "amount" ? "Amount" : /^v\d+$/i.test(input.name) ? input.name.toUpperCase() : input.name) : input.name;
        const raw = input.value.trim();
        if (raw === "") {
            if (includeEmptyOptional) payload[key] = null;
            return;
        }

        payload[key] = input.type === "number" ? Number(raw) : raw;
    });

    return payload;
}

/* ------------------------------------------------------------
   10. RESPONSE EXTRACTION (tolerant to common key variants)
   ------------------------------------------------------------ */

function extractPrediction(data) {
    if (data === null || typeof data !== "object") return undefined;
    const candidates = ["prediction", "predicted_sale_price", "predicted_price", "predicted_quality",
        "predicted_class", "predicted_value", "result"];
    for (const key of candidates) {
        if (data[key] !== undefined && data[key] !== null) return data[key];
    }
    if (data.data && typeof data.data === "object") return extractPrediction(data.data);
    return undefined;
}

function extractNumber(data, keys) {
    if (data === null || typeof data !== "object") return undefined;
    for (const key of keys) {
        const value = Number(data[key]);
        if (Number.isFinite(value)) return value;
    }
    if (data.data && typeof data.data === "object") return extractNumber(data.data, keys);
    return undefined;
}

function extractProbabilities(data) {
    if (data === null || typeof data !== "object") return null;
    for (const key of ["probabilities", "class_probabilities", "proba", "probability_map"]) {
        const value = data[key];
        if (value && typeof value === "object" && !Array.isArray(value)) return value;
    }
    if (data.data && typeof data.data === "object") return extractProbabilities(data.data);
    return null;
}

/* ------------------------------------------------------------
   11. RESULT RENDERING
   ------------------------------------------------------------ */

function clearResult(project) {
    const body = $(`#${project}-result`);
    const badge = $(`#${project}-result-badge`);
    const meta = $(`#${project}-result-meta`);
    if (badge) { badge.hidden = true; badge.textContent = "\u00A0"; }
    if (meta) { meta.hidden = true; meta.innerHTML = ""; }
    if (!body) return;
    body.innerHTML = `
        <div class="result-empty">
            <span class="result-empty-icon" aria-hidden="true">${project === "house" ? "âŒ‚" : project === "wine" ? "â—‰" : "â—‡"}</span>
            <p>${project === "house"
                ? "Fill in the property details and run the model to see the estimated price here."
                : project === "wine"
                    ? "Enter the wine test results and run the model to see the predicted quality here."
                    : "Submit the transaction features to see the fraud verdict and probability here."}</p>
        </div>`;
}

function showBusyResult(project) {
    const body = $(`#${project}-result`);
    if (!body) return;
    body.innerHTML = `
        <div class="result-empty busy">
            <span class="result-empty-icon" aria-hidden="true">â—Œ</span>
            <p>Running the model&hellip; your request is being processed by the backend.</p>
        </div>`;
}

function showResultError(project, message) {
    const body = $(`#${project}-result`);
    if (!body) return;
    body.innerHTML = `
        <div class="result-empty">
            <span class="result-empty-icon" aria-hidden="true">âš </span>
            <p><strong>Prediction failed.</strong> ${escapeHTML(message)}</p>
        </div>`;
}

function renderMeta(project, { model, elapsedMs }) {
    const meta = $(`#${project}-result-meta`);
    if (!meta) return;
    const rows = [];
    if (model) rows.push(["Model", escapeHTML(String(model))]);
    rows.push(["Endpoint", `POST ${ENDPOINTS[project]}`]);
    rows.push(["Response time", `${elapsedMs} ms`]);
    rows.push(["Generated", new Date().toLocaleString()]);
    meta.innerHTML = rows
        .map(([k, v]) => `<div class="meta-row"><span>${k}</span><strong>${v}</strong></div>`)
        .join("");
    meta.hidden = false;
}

function renderProbabilityBlock(label, value, tone = "") {
    const pct = Math.max(0, Math.min(1, Number(value) || 0)) * 100;
    return `
        <div class="probability-row">
            <header><span>${escapeHTML(label)}</span><span>${formatPercent(value)}</span></header>
            <div class="probability-bar">
                <div class="probability-fill ${tone}" style="width: ${pct.toFixed(1)}%"></div>
            </div>
        </div>`;
}

function renderHouseResult(data, elapsedMs) {
    const body = $("#house-result");
    const badge = $("#house-result-badge");
    const prediction = extractPrediction(data);

    if (prediction === undefined) {
        showResultError("house", "The backend response did not contain a recognizable prediction field.");
        return;
    }

    if (badge) {
        badge.textContent = "REGRESSION RESULT";
        badge.hidden = false;
    }

    body.innerHTML = `
        <div class="result-value">${formatMoney(prediction)}
            <small>ESTIMATED SALE PRICE (USD)</small>
        </div>
        <p class="result-caption">Predicted by the trained King County regression model from the submitted property features.</p>`;

    renderMeta("house", { model: data.model, elapsedMs });
}

function renderWineResult(data, elapsedMs) {
    const body = $("#wine-result");
    const badge = $("#wine-result-badge");
    const prediction = extractPrediction(data);

    if (prediction === undefined) {
        showResultError("wine", "The backend response did not contain a recognizable prediction field.");
        return;
    }

    const confidence = extractNumber(data, ["confidence", "probability", "score"]);
    const probabilities = extractProbabilities(data);

    if (badge) {
        badge.textContent = "QUALITY CLASS";
        badge.hidden = false;
    }

    const qualityRows = probabilities
        ? Object.entries(probabilities)
              .sort((a, b) => Number(b[1]) - Number(a[1]))
              .slice(0, 4)
              .map(([label, prob]) =>
                  renderProbabilityBlock(`Quality ${label}`, prob, Number(label) === Number(prediction) ? "success" : ""))
              .join("")
        : "";

    body.innerHTML = `
        <div class="result-value">Quality ${escapeHTML(String(prediction))}<small>PREDICTED WINE QUALITY SCORE</small></div>
        ${confidence !== undefined ? renderProbabilityBlock("Model confidence", confidence, "success") : ""}
        ${qualityRows}
        <p class="result-caption">Higher scores indicate better sensory quality. ${probabilities ? "Showing the most probable quality classes." : ""}</p>`;

    renderMeta("wine", { model: data.model, elapsedMs });
}

function renderFraudResult(data, elapsedMs) {
    const body = $("#fraud-result");
    const badge = $("#fraud-result-badge");
    const prediction = extractPrediction(data);

    if (prediction === undefined) {
        showResultError("fraud", "The backend response did not contain a recognizable prediction field.");
        return;
    }

    const text = String(prediction).toLowerCase();
    const isFraud = text.includes("fraud") || text === "1" || Number(prediction) === 1;
    const fraudProbability = extractNumber(data, ["fraud_probability", "fraud_prob", "probability", "confidence", "proba"]);

    if (badge) {
        badge.textContent = isFraud ? "FRAUD DETECTED" : "NORMAL TRANSACTION";
        badge.classList.toggle("danger", isFraud);
        badge.classList.toggle("success", !isFraud);
        badge.hidden = false;
    }

    body.innerHTML = `
        <div class="result-value">${isFraud ? "Fraud" : "Normal"}
            <small>${isFraud ? "THIS TRANSACTION WAS FLAGGED AS FRAUDULENT" : "NO FRAUD SIGNAL DETECTED"}</small>
        </div>
        ${fraudProbability !== undefined
            ? renderProbabilityBlock("Fraud probability", fraudProbability, "danger")
            : ""}
        <p class="result-caption">Classification produced by the trained fraud detection model from the submitted transaction features.</p>`;

    renderMeta("fraud", { model: data.model, elapsedMs });
}

/* ------------------------------------------------------------
   12. API REQUESTS
   ------------------------------------------------------------ */

async function requestPrediction(project, payload) {
    const started = performance.now();

    let response;
    try {
        response = await fetch(`${state.apiBase ?? ""}${ENDPOINTS[project]}`, {
            method: "POST",
            headers: { "Content-Type": "application/json", "Accept": "application/json" },
            body: JSON.stringify(payload)
        });
    } catch (networkError) {
        setBackendStatus(false);
        throw new Error("Cannot reach the backend server. Confirm that the FastAPI server is running (uvicorn) and try again.");
    }

    let data = null;
    try {
        data = await response.json();
    } catch (parseError) {
        throw new Error(`The backend returned a non-JSON response (HTTP ${response.status}).`);
    }

    const elapsedMs = Math.round(performance.now() - started);

    if (!response.ok) {
        const detail = extractErrorDetail(data, response.status);
        throw new Error(detail);
    }

    return { data, elapsedMs };
}

function extractErrorDetail(data, status) {
    if (data && typeof data === "object") {
        const detail = data.detail ?? data.message ?? data.error;
        if (typeof detail === "string" && detail.trim() !== "") return detail;

        // FastAPI 422 validation errors: detail: [{loc, msg, type}, ...]
        if (Array.isArray(detail) && detail.length > 0) {
            return detail
                .slice(0, 4)
                .map(item => {
                    const loc = Array.isArray(item.loc) ? item.loc.filter(p => p !== "body").join(".") : "";
                    return `${loc ? `"${loc}" ` : ""}${item.msg ?? "invalid value"}`;
                })
                .join("; ");
        }
    }
    return `The backend rejected the request (HTTP ${status}).`;
}

/* ------------------------------------------------------------
   13. FORM SUBMISSION
   ------------------------------------------------------------ */

const RENDERERS = {
    house: renderHouseResult,
    wine: renderWineResult,
    fraud: renderFraudResult
};

function setSubmitting(project, busy) {
    const button = $(`#${project}-submit`);
    if (!button) return;
    button.classList.toggle("loading", busy);
    button.disabled = busy;
}

function handleFormError(project, message) {
    const errorBox = $(`#${project}-error`);
    if (errorBox) {
        errorBox.textContent = message;
        errorBox.hidden = false;
    }
    showResultError(project, message);
    showToast(message, "error", 5200);
}

function initForm(project) {
    const form = $(`#${project}-form`);
    if (!form) return;

    form.addEventListener("submit", async event => {
        event.preventDefault();

        const errorBox = $(`#${project}-error`);
        if (errorBox) errorBox.hidden = true;

        const errors = validateForm(form);
        if (errors.length > 0) {
            handleFormError(project, errors[0] + (errors.length > 1 ? ` (+${errors.length - 1} more)` : ""));
            return;
        }

        const payload = collectPayload(form);
        setSubmitting(project, true);
        showBusyResult(project);

        try {
            const { data, elapsedMs } = await requestPrediction(project, payload);
            RENDERERS[project](data, elapsedMs);
            showToast(`${PAGE_TITLES[project]} prediction received from the backend.`, "success");
        } catch (requestError) {
            handleFormError(project, requestError.message);
        } finally {
            setSubmitting(project, false);
        }
    });
}

/* ------------------------------------------------------------
   14. SAMPLE VALUES & RESET
   ------------------------------------------------------------ */

const SAMPLES = {
    house: {
        OverallQual: 7, GrLivArea: 1710, GarageCars: 2, GarageArea: 548,
        TotalBsmtSF: 856, "1stFlrSF": 856, FullBath: 2, TotRmsAbvGrd: 7,
        YearBuilt: 2003, YearRemodAdd: 2003, LotArea: 8450, LotFrontage: 65,
        BedroomAbvGr: 3, Neighborhood: "CollgCr", MSZoning: "RL",
        HouseStyle: "2Story", KitchenQual: "Gd", ExterQual: "Gd",
        Foundation: "PConc", GarageType: "Attchd", SaleCondition: "Normal"
    },
    wine: {
        wine_type: "red", fixed_acidity: 7.4, volatile_acidity: 0.66,
        citric_acid: 0.3, residual_sugar: 2.3, chlorides: 0.075,
        free_sulfur_dioxide: 25, total_sulfur_dioxide: 55,
        density: 0.997, pH: 3.35, sulphates: 0.62, alcohol: 10.5
    },
    fraud: {
        time: 406, amount: 149.75,
        v1: -1.36, v2: -0.07, v3: 1.13, v4: 0.61, v5: -0.28, v6: 0.26,
        v7: -0.17, v8: 0.03, v9: -0.47, v10: -0.24, v11: -0.06, v12: -0.43,
        v13: 0.31, v14: -0.62, v15: -0.15, v16: -0.05, v17: 0.06, v18: -0.06,
        v19: -0.02, v20: 0.02, v21: -0.03, v22: 0.05, v23: -0.05, v24: 0.03,
        v25: 0.08, v26: -0.03, v27: 0.02, v28: 0.01
    }
};

function applySample(project) {
    const form = $(`#${project}-form`);
    const sample = SAMPLES[project];
    if (!form || !sample) return;

    Object.entries(sample).forEach(([name, value]) => {
        const input = form.elements[name];
        if (input) input.value = String(value);
    });

    showToast(`Sample ${project} values loaded. Press the predict button to get a real prediction.`, "info");
}

function resetForm(project) {
    const form = $(`#${project}-form`);
    if (!form) return;
    form.reset();
    $$("input, select", form).forEach(el => el.classList.remove("invalid"));
    const errorBox = $(`#${project}-error`);
    if (errorBox) errorBox.hidden = true;
    clearResult(project);
}

function initSampleAndReset() {
    $$("[data-sample]").forEach(button => {
        button.addEventListener("click", () => applySample(button.dataset.sample));
    });
    $$("[data-reset]").forEach(button => {
        button.addEventListener("click", () => resetForm(button.dataset.reset));
    });
}

/* ------------------------------------------------------------
   15. INITIALIZATION
   ------------------------------------------------------------ */

document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initRouter();
    initSidebar();
    buildFraudFields();

    ["house", "wine", "fraud"].forEach(initForm);
    initSampleAndReset();
    startHealthPolling();

    console.log("OIBSIP Intelligence frontend loaded successfully.");
});

