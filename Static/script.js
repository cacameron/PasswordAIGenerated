document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("analyzeForm");
    const passwordInput = document.getElementById("password");
    const togglePasswordButton = document.getElementById("togglePassword");
    const analyzeButton = document.getElementById("analyzeButton");
    const analyzeButtonText = document.getElementById("analyzeButtonText");
    const analyzeSpinner = document.getElementById("analyzeSpinner");
    const formMessage = document.getElementById("formMessage");
    const resultsSection = document.getElementById("results");
    const passwordLength = document.getElementById("passwordLength");
    const refreshDashboardButton = document.getElementById("refreshDashboard");
    const navToggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");

    // Show or hide the password entered in the analyzer.
    togglePasswordButton.addEventListener("click", () => {
        const shouldShow = passwordInput.type === "password";
        passwordInput.type = shouldShow ? "text" : "password";
        togglePasswordButton.textContent = shouldShow ? "Hide" : "Show";
        togglePasswordButton.setAttribute("aria-label", shouldShow ? "Hide password" : "Show password");
        togglePasswordButton.setAttribute("aria-pressed", String(shouldShow));
    });

    // Keep the character counter synchronized with the input.
    passwordInput.addEventListener("input", () => {
        passwordLength.textContent = `${passwordInput.value.length} / 256`;
    });

    // Mobile navigation.
    navToggle.addEventListener("click", () => {
        const isExpanded = navToggle.getAttribute("aria-expanded") === "true";
        navToggle.setAttribute("aria-expanded", String(!isExpanded));
        navLinks.classList.toggle("is-open", !isExpanded);
    });
    navLinks.querySelectorAll("a").forEach(link => {
        link.addEventListener("click", () => {
            navLinks.classList.remove("is-open");
            navToggle.setAttribute("aria-expanded", "false");
        });
    });

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const password = passwordInput.value;

        if (!password) {
            showMessage(formMessage, "Please enter a sample password to analyze.", "error");
            passwordInput.focus();
            return;
        }

        setAnalyzing(true);
        showMessage(formMessage, "Analyzing your sample password...", "info");
        resultsSection.hidden = true;

        try {
            const response = await fetch("/api/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ password })
            });
            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.error || "The password could not be analyzed.");
            }

            displayAnalysis(data);
            resultsSection.hidden = false;
            showMessage(formMessage, "Analysis complete.", "success");
            resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
        } catch (error) {
            showMessage(formMessage, error.message || "Unable to connect to the PasswordGuard server. Make sure Flask is running.", "error");
        } finally {
            setAnalyzing(false);
        }
    });

    function setAnalyzing(isAnalyzing) {
        analyzeButton.disabled = isAnalyzing;
        analyzeButtonText.textContent = isAnalyzing ? "Analyzing..." : "Analyze password";
        analyzeSpinner.hidden = !isAnalyzing;
    }

    function showMessage(element, message, type) {
        element.textContent = message;
        element.className = `form-message ${type || ""}`;
    }

    function displayAnalysis(data) {
        document.getElementById("strengthResult").textContent = data.strength || "Not evaluated";
        document.getElementById("strengthResult").className = `strength-value strength-${classify(data.strength)}`;
        document.getElementById("riskResult").textContent = `Risk: ${data.risk || "Unknown"}`;
        document.getElementById("riskResult").className = `risk-pill risk-${classify(data.risk)}`;

        document.getElementById("commonPasswordResult").textContent =
            data.common_password_match ? "Found in list" : "Not found in list";
        document.getElementById("commonPasswordResult").className =
            `large-result ${data.common_password_match ? "text-danger" : "text-success"}`;

        renderList("vulnerabilityList", data.vulnerabilities, "No listed vulnerabilities were detected.");
        renderList("recommendationList", data.recommendations, "No recommendations available.");

        document.getElementById("randomForestPrediction").textContent =
            data.random_forest?.prediction || "Model unavailable";
        document.getElementById("decisionTreePrediction").textContent =
            data.decision_tree?.prediction || "Model unavailable";

        const features = data.features || {};
        const featureGrid = document.getElementById("featureGrid");
        featureGrid.replaceChildren();
        Object.entries(features).forEach(([name, value]) => {
            const item = document.createElement("div");
            item.className = "feature-item";
            const label = document.createElement("span");
            label.textContent = formatFeatureName(name);
            const result = document.createElement("strong");
            result.textContent = String(value);
            item.append(label, result);
            featureGrid.appendChild(item);
        });

        document.getElementById("limitations").textContent = data.limitations || "";
    }

    function renderList(elementId, items, emptyMessage) {
        const list = document.getElementById(elementId);
        list.replaceChildren();
        const values = Array.isArray(items) ? items : [];
        if (values.length === 0) {
            const item = document.createElement("li");
            item.textContent = emptyMessage;
            list.appendChild(item);
            return;
        }
        values.forEach(value => {
            const item = document.createElement("li");
            item.textContent = value;
            list.appendChild(item);
        });
    }

    function classify(value) {
        const normalized = String(value || "").toLowerCase();
        if (normalized.includes("weak") || normalized.includes("high")) return "weak";
        if (normalized.includes("strong") || normalized.includes("low") || normalized.includes("no listed")) return "strong";
        if (normalized.includes("medium") || normalized.includes("review")) return "medium";
        return "neutral";
    }

    function formatFeatureName(name) {
        return name.replaceAll("_", " ").replace(/\b\w/g, character => character.toUpperCase());
    }

    // Retrieve dataset statistics and saved model metrics from Flask.
    async function loadDashboard() {
        showMessage(document.getElementById("dashboardMessage"), "Loading dashboard data...", "info");
        refreshDashboardButton.disabled = true;
        try {
            const response = await fetch("/api/dashboard");
            const data = await response.json();
            if (!response.ok || !data.success) {
                throw new Error(data.error || "Dashboard data could not be loaded.");
            }

            const dataset = data.dataset || {};
            document.getElementById("datasetSize").textContent =
                dataset.available && Number.isFinite(dataset.rows) ? Number(dataset.rows).toLocaleString() : "Unavailable";
            document.getElementById("datasetStatus").textContent =
                dataset.available ? `${dataset.feature_count ?? "—"} features · ${dataset.columns ?? "—"} columns` : (dataset.message || "Dataset unavailable");

            updateModelCard("randomForestAccuracy", "randomForestStatus", data.random_forest);
            updateModelCard("decisionTreeAccuracy", "decisionTreeStatus", data.decision_tree);
            renderDistribution(dataset.strength_distribution || {});
            showMessage(document.getElementById("dashboardMessage"), "Dashboard updated.", "success");
        } catch (error) {
            showMessage(document.getElementById("dashboardMessage"),
                `${error.message} Make sure the Flask server is running and the dashboard endpoint is available.`, "error");
            document.getElementById("datasetSize").textContent = "Unavailable";
            document.getElementById("randomForestAccuracy").textContent = "Unavailable";
            document.getElementById("decisionTreeAccuracy").textContent = "Unavailable";
        } finally {
            refreshDashboardButton.disabled = false;
        }
    }

    function updateModelCard(valueId, statusId, model) {
        const valueElement = document.getElementById(valueId);
        const statusElement = document.getElementById(statusId);
        if (!model || model.accuracy_percent === null || model.accuracy_percent === undefined) {
            valueElement.textContent = "Unavailable";
            statusElement.textContent = "Train or load this model to see metrics.";
            return;
        }
        valueElement.textContent = `${Number(model.accuracy_percent).toFixed(2)}%`;
        statusElement.textContent =
            `${Number(model.train_rows || 0).toLocaleString()} training · ${Number(model.test_rows || 0).toLocaleString()} testing`;
    }

    function renderDistribution(distribution) {
        const container = document.getElementById("strengthDistribution");
        container.replaceChildren();
        const entries = Object.entries(distribution);
        if (entries.length === 0) {
            const message = document.createElement("p");
            message.className = "muted";
            message.textContent = "No strength distribution is available. Check that the processed feature dataset exists.";
            container.appendChild(message);
            return;
        }

        const total = entries.reduce((sum, [, count]) => sum + Number(count), 0);
        entries.forEach(([label, count]) => {
            const row = document.createElement("div");
            row.className = "distribution-row";
            const top = document.createElement("div");
            top.className = "distribution-label";
            const name = document.createElement("span");
            name.textContent = label;
            const amount = document.createElement("strong");
            amount.textContent = Number(count).toLocaleString();
            top.append(name, amount);

            const track = document.createElement("div");
            track.className = "bar-track";
            const bar = document.createElement("div");
            bar.className = `bar-fill bar-${classify(label)}`;
            bar.style.width = `${total ? (Number(count) / total) * 100 : 0}%`;
            track.appendChild(bar);
            row.append(top, track);
            container.appendChild(row);
        });
    }

    refreshDashboardButton.addEventListener("click", loadDashboard);
    loadDashboard();
});
