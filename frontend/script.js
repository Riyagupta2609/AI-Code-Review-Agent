document.addEventListener("DOMContentLoaded", () => {
    // Main dashboard elements
    const languageInput = document.getElementById("language");
    const codeInput = document.getElementById("code");
    const fileInput = document.getElementById("file");
    const validateBtn = document.getElementById("validateBtn");
    const analyzeBtn = document.getElementById("analyzeBtn");
    const result = document.getElementById("result");
    const dashboard = document.getElementById("dashboard");
    const findingsContainer = document.getElementById("findings");

    let validatedCode = "";
    let validatedLanguage = "";
    let isValidated = false;

    // The most recent successful analysis is sent with every chat question.
    let latestReviewContext = null;

    const downloadReportBtn = document.getElementById("downloadReportBtn");
    // Theme toggle
    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const themeLabel = document.getElementById("themeLabel");

    function applyTheme(theme) {
        document.documentElement.dataset.theme = theme;

        const isDark = theme === "dark";

        themeIcon.textContent = isDark ? "☀️" : "🌙";
        themeLabel.textContent = isDark ? "Light Mode" : "Dark Mode";

        themeToggle.setAttribute(
            "aria-label",
            isDark ? "Switch to light mode" : "Switch to dark mode"
        );

        localStorage.setItem("codeReviewTheme", theme);

        // Refresh existing charts to update their theme.
        if (typeof Chart !== "undefined") {
            Chart.defaults.color = isDark ? "#cbd5e1" : "#475569";
            Chart.defaults.borderColor = isDark ? "#334155" : "#e2e8f0";

            if (latestReviewContext) {
                renderCharts(latestReviewContext);
                render3DSecurityChart(latestReviewContext);
            }
        }
    }

    // Restore saved theme
    const savedTheme = localStorage.getItem("codeReviewTheme") || "light";
    applyTheme(savedTheme);

    themeToggle.addEventListener("click", () => {
        const currentTheme =
            document.documentElement.dataset.theme || "light";

        applyTheme(currentTheme === "light" ? "dark" : "light");
    });
    function createElement(tag, className, text = "") {
        const element = document.createElement(tag);
        if (className) element.className = className;
        if (text !== undefined && text !== null) {
            element.textContent = String(text);
        }
        return element;
    }

    function showResult(message, type = "") {
        result.textContent = message;
        result.className = "validation-result";
        if (type) result.classList.add(type);
    }

    function resetValidation() {
        isValidated = false;
        validatedCode = "";
        validatedLanguage = "";
        latestReviewContext = null;
        if (downloadReportBtn) downloadReportBtn.disabled = true;
        analyzeBtn.disabled = true;
        showResult("Code changed. Please validate it again.");
    }

    codeInput.addEventListener("input", resetValidation);
    languageInput.addEventListener("change", resetValidation);

    fileInput.addEventListener("change", () => {
        resetValidation();
        const file = fileInput.files[0];
        if (!file) return;

        const extension = file.name.split(".").pop().toLowerCase();
        if (extension === "py") languageInput.value = "Python";
        else if (extension === "java") languageInput.value = "Java";

        const reader = new FileReader();
        reader.onload = () => {
            codeInput.value = reader.result;
            resetValidation();
        };
        reader.onerror = () => showResult(
            "Unable to read the selected file.", "error"
        );
        reader.readAsText(file);
    });

    // Validate code
    validateBtn.addEventListener("click", async () => {
        const code = codeInput.value.trim();
        const file = fileInput.files[0];

        if (!code && !file) {
            showResult("Please paste code or upload a source file.", "error");
            return;
        }

        const formData = new FormData();
        formData.append("language", languageInput.value);
        formData.append("code", code);
        if (file) formData.append("file", file);

        validateBtn.disabled = true;
        showResult("Validating source code...");

        try {
            const response = await fetch("/validate", {
                method: "POST",
                body: formData
            });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Validation failed.");
            }
            if (!data.success) {
                resetValidation();
                showResult(data.message, "error");
                return;
            }

            validatedCode = data.code;
            validatedLanguage = data.language;
            languageInput.value = data.language;
            codeInput.value = data.code;
            isValidated = true;
            analyzeBtn.disabled = false;
            dashboard.hidden = true;
            latestReviewContext = null;
            if (downloadReportBtn) downloadReportBtn.disabled = true;
            showResult(data.message, "success");
        } catch (error) {
            resetValidation();
            showResult(error.message || "Unable to validate code.", "error");
        } finally {
            validateBtn.disabled = false;
        }
    });

    // Run multi-agent analysis
    analyzeBtn.addEventListener("click", async () => {
        if (!isValidated) {
            showResult("Please validate your code before analysis.", "error");
            return;
        }

        const formData = new FormData();
        formData.append("code", validatedCode);
        formData.append("language", validatedLanguage);

        analyzeBtn.disabled = true;
        validateBtn.disabled = true;
        analyzeBtn.textContent = "Analyzing...";

        try {
            const response = await fetch("/analyze", {
                method: "POST",
                body: formData
            });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Code analysis failed.");
            }

            // Save exactly the context returned by the current review.
            latestReviewContext = {
                code: validatedCode,
                filename: fileInput.files[0]?.name || "Pasted source code",
                language: data.language || validatedLanguage,
                findings: data.findings || [],
                pr_summary: data.pr_summary || {},
                health_score: data.health_score,
                health_status: data.health_status,
                severity_counts: data.severity_counts || {}
            };

            renderDashboard(data);
            if (downloadReportBtn) downloadReportBtn.disabled = false;
            dashboard.hidden = false;
            showResult("Analysis completed successfully.", "success");
            dashboard.scrollIntoView({ behavior: "smooth", block: "start" });
        } catch (error) {
            showResult(error.message || "Unable to analyze code.", "error");
        } finally {
            analyzeBtn.disabled = false;
            validateBtn.disabled = false;
            analyzeBtn.textContent = "Analyze Code";
        }
    });

    if (downloadReportBtn) {
        downloadReportBtn.addEventListener("click", async () => {
            if (!latestReviewContext || downloadReportBtn.disabled) return;

            const originalLabel = downloadReportBtn.textContent;
            downloadReportBtn.disabled = true;
            downloadReportBtn.textContent = "Preparing report...";

            try {
                const reportPayload = {
                    filename: latestReviewContext.filename,
                    language: latestReviewContext.language,
                    source_code: latestReviewContext.code,
                    findings: latestReviewContext.findings,
                    pr_summary: latestReviewContext.pr_summary,
                    health_score: latestReviewContext.health_score,
                    health_status: latestReviewContext.health_status,
                    severity_counts: latestReviewContext.severity_counts
                };
                const response = await fetch("/report", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(reportPayload)
                });

                if (!response.ok) {
                    let message = "Unable to generate the PDF report.";
                    try {
                        const errorData = await response.json();
                        message = errorData.detail || message;
                    } catch (_) {
                        // Keep the default message for non-JSON responses.
                    }
                    throw new Error(message);
                }

                const pdfBlob = await response.blob();
                const objectUrl = URL.createObjectURL(pdfBlob);
                const link = document.createElement("a");
                link.href = objectUrl;
                link.download = `code_review_report_${new Date().toISOString().slice(0, 10)}.pdf`;
                document.body.appendChild(link);
                link.click();
                link.remove();
                window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
                showResult("PDF report downloaded.", "success");
            } catch (error) {
                showResult(error.message || "Unable to generate the PDF report.", "error");
            } finally {
                downloadReportBtn.disabled = false;
                downloadReportBtn.textContent = originalLabel;
            }
        });
    }

function render3DSecurityChart(data) {
    const chartElement = document.getElementById("security3DChart");

    if (!chartElement || typeof Plotly === "undefined") return;

    const findings = Array.isArray(data.findings)
        ? data.findings
        : [];

    // Handle empty results
    if (findings.length === 0) {
        Plotly.purge(chartElement);
        chartElement.innerHTML =
            "<div class='chart-empty'>No findings available to visualize.</div>";
        return;
    }

    const severityValues = {
        LOW: 1,
        MEDIUM: 2,
        HIGH: 3
    };

    const severityColors = {
        HIGH: "#ef4444",
        MEDIUM: "#f59e0b",
        LOW: "#22c55e"
    };

    const categories = [
        ...new Set(
            findings.map(f =>
                f.category || f.type || f.rule || "Other"
            )
        )
    ];

    const x = [];
    const y = [];
    const z = [];
    const colors = [];
    const sizes = [];
    const hover = [];

    findings.forEach((finding, index) => {
        const category =
            finding.category ||
            finding.type ||
            finding.rule ||
            "Other";

        const severity =
            (finding.severity || "LOW").toUpperCase();

        const severityValue = severityValues[severity] || 1;

        x.push(categories.indexOf(category));
        y.push(severityValue);
        z.push(Number(finding.line) || index + 1);

        colors.push(severityColors[severity] || "#64748b");

        sizes.push(
            severity === "HIGH" ? 11 :
            severity === "MEDIUM" ? 9 : 7
        );

        hover.push(
            `<b>${category}</b><br>` +
            `Severity: ${severity}<br>` +
            `Line: ${finding.line ?? "N/A"}<br>` +
            `Description: ${finding.description || finding.message || "No description available"}`
        );
    });

    const trace = {
        type: "scatter3d",
        mode: "markers",
        x,
        y,
        z,
        text: hover,
        hoverinfo: "text",

        marker: {
            size: sizes,
            color: colors,
            opacity: 0.95,
            line: {
                color: "#ffffff",
                width: 0.8
            }
        }
    };

    const isDark =
        document.documentElement.dataset.theme === "dark";

    const textColor = isDark ? "#cbd5e1" : "#475569";
    const gridColor = isDark ? "#334155" : "#e2e8f0";
    const panelColor = isDark ? "#111827" : "#ffffff";

    const layout = {
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",

        margin: {
            l: 0,
            r: 0,
            b: 10,
            t: 10
        },

        scene: {
            bgcolor: panelColor,
            dragmode: "orbit",

            xaxis: {
                title: "Finding Category",
                tickvals: categories.map((_, i) => i),
                ticktext: categories.map(category =>
                    category.length > 16
                        ? category.substring(0, 14) + "..."
                        : category
                ),
                showgrid: true,
                gridcolor: gridColor,
                color: textColor,
                zeroline: false
            },

            yaxis: {
                title: "Severity",
                tickvals: [1, 2, 3],
                ticktext: ["LOW", "MEDIUM", "HIGH"],
                range: [0.5, 3.5],
                showgrid: true,
                gridcolor: gridColor,
                color: textColor,
                zeroline: false
            },

            zaxis: {
                title: "Source Line",
                showgrid: true,
                gridcolor: gridColor,
                color: textColor,
                zeroline: false
            },

            camera: {
                eye: {
                    x: 1.6,
                    y: 1.6,
                    z: 1.2
                }
            },

            aspectmode: "manual",
            aspectratio: {
                x: 1.3,
                y: 1,
                z: 0.9
            }
        },

        showlegend: false,

        font: {
            color: textColor,
            family: "Inter, sans-serif",
            size: 11
        }
    };

    Plotly.react(
        chartElement,
        [trace],
        layout,
        {
            responsive: true,
            displayModeBar: false,
            scrollZoom: false,
            doubleClick: false
        }
    );
}

    function renderDashboard(data) {
        const findings = data.findings || [];
        const summary = data.pr_summary || {};
        const counts = data.severity_counts || {
            HIGH: 0, MEDIUM: 0, LOW: 0
        };

        document.getElementById("healthScore").textContent =
            data.health_score ?? 100;
        document.getElementById("healthStatus").textContent =
            data.health_status || "Excellent";
        document.getElementById("totalFindings").textContent =
            data.total_findings ?? findings.length;
        document.getElementById("highCount").textContent = counts.HIGH ?? 0;
        document.getElementById("mediumCount").textContent = counts.MEDIUM ?? 0;
        document.getElementById("lowCount").textContent = counts.LOW ?? 0;
        document.getElementById("analysisLanguage").textContent =
            data.language || "";
        document.getElementById("findingCountLabel").textContent =
            `${findings.length} findings`;

        renderSummary(summary);
        renderFindings(findings);
        renderCharts(data);
        render3DSecurityChart(data);
    }

    function renderSummary(summary) {
        const overview = document.getElementById("executiveOverview");
        const conclusion = document.getElementById("reviewConclusion");
        const fixList = document.getElementById("fixList");

        overview.textContent = summary.executive_overview ||
            summary.executiveOverview || summary.overview ||
            "No executive overview available.";
        conclusion.textContent = summary.conclusion ||
            summary.review_conclusion || "Review completed.";

        fixList.replaceChildren();
        const fixes = summary.prioritized_fixes ||
            summary.prioritized_fix_list || summary.fix_list ||
            summary.prioritizedFixes || [];

        if (!Array.isArray(fixes) || fixes.length === 0) {
            fixList.textContent = "No prioritized fixes available.";
            return;
        }

        fixes.forEach((fix, index) => {
            const item = createElement("div", "fix-item");
            const title = createElement("div", "fix-item-title");
            const issueName = fix.type || fix.issue || fix.title ||
                `Fix ${index + 1}`;
            title.appendChild(createElement("span", "", issueName));
            if (fix.severity) title.appendChild(createSeverityBadge(fix.severity));
            item.appendChild(title);

            const description = fix.recommended_fix || fix.recommendedFix ||
                fix.recommendation || fix.issue || "";
            if (description) {
                item.appendChild(createElement(
                    "p", "fix-item-description", description
                ));
            }
            if (fix.line !== undefined && fix.line !== null) {
                item.appendChild(createElement(
                    "p", "fix-item-description", `Line: ${fix.line}`
                ));
            }
            fixList.appendChild(item);
        });
    }

    function createSeverityBadge(severity) {
        const normalized = String(severity || "LOW").toUpperCase();
        const safeSeverity = ["HIGH", "MEDIUM", "LOW"].includes(normalized)
            ? normalized : "LOW";
        return createElement(
            "span",
            `severity-badge ${safeSeverity.toLowerCase()}`,
            safeSeverity
        );
    }

    function renderFindings(findings) {
        findingsContainer.replaceChildren();

        if (!findings || findings.length === 0) {
            findingsContainer.appendChild(createElement(
                "div", "empty-state",
                "No vulnerabilities or code quality issues detected."
            ));
            return;
        }

        findings.forEach((finding) => {
            const card = createElement("article", "finding-card");
            const header = createElement("div", "finding-header");
            const titleGroup = createElement("div", "finding-title");

            titleGroup.appendChild(createElement(
                "h3", "", finding.type || "Code Finding"
            ));
            titleGroup.appendChild(createSeverityBadge(finding.severity));
            header.appendChild(titleGroup);

            const lineLabel = finding.line !== undefined &&
                finding.line !== null ? `Line ${finding.line}` :
                "Line not available";
            header.appendChild(createElement("span", "finding-line", lineLabel));
            card.appendChild(header);

            card.appendChild(createElement(
                "p", "finding-message",
                finding.message || "No description available."
            ));

            addFindingDetail(
                card, "Recommended fix",
                finding.fix_recommendation || finding.recommendation
            );
            addFindingDetail(card, "Explanation", finding.explanation);
            addFindingDetail(card, "Best practice", finding.best_practice);

            if (finding.corrected_code) {
                const detail = createElement("div", "finding-detail");
                detail.appendChild(createElement(
                    "h4", "", "Corrected code example"
                ));
                const code = createElement("pre", "corrected-code");
                code.textContent = finding.corrected_code;
                detail.appendChild(code);
                card.appendChild(detail);
            }
            findingsContainer.appendChild(card);
        });
    }

    function addFindingDetail(card, heading, content) {
        if (!content) return;
        const detail = createElement("div", "finding-detail");
        detail.appendChild(createElement("h4", "", heading));
        detail.appendChild(createElement("p", "", content));
        card.appendChild(detail);
    }

    // Chat assistant elements
    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");
    const chatStatus = document.getElementById("chatStatus");
    const sendButton = document.getElementById("sendChat");
    const clearButton = document.getElementById("clearChat");
    const sourcesContainer = document.getElementById("sourcesContainer");
    const chatSources = document.getElementById("chatSources");

    let conversationHistory = [];

    function renderMarkdownSafely(answer) {
        const fallback = answer || "I couldn't generate a response.";
        if (typeof marked === "undefined" ||
            typeof DOMPurify === "undefined") {
            return null;
        }
        const html = marked.parse(fallback, {
            gfm: true,
            breaks: true
        });
        return DOMPurify.sanitize(html);
    }

    function addChatMessage(role, content) {
        const welcome = chatMessages.querySelector(".chat-welcome");
        if (welcome) welcome.remove();

        const message = createElement(
            "div", `chat-message ${role}`
        );
        // Both classes are intentional: the first preserves existing layout
        // styles; message-content receives the Markdown typography rules.
        const messageContent = createElement(
            "div", "chat-message-content message-content"
        );

        if (role === "assistant") {
            const safeHtml = renderMarkdownSafely(String(content || ""));
            if (safeHtml !== null) {
                messageContent.innerHTML = safeHtml;
            } else {
                messageContent.textContent = String(content || "");
            }
        } else {
            // Never interpret user-supplied chat text as HTML.
            messageContent.textContent = String(content || "");
        }

        message.appendChild(messageContent);
        chatMessages.appendChild(message);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function displaySources(sources) {
        chatSources.replaceChildren();

        if (!sources || sources.length === 0) {
            sourcesContainer.hidden = true;
            return;
        }

        sources.forEach((source, index) => {
            const sourceCard = createElement("div", "chat-source");
            sourceCard.appendChild(createElement(
                "strong", "", `Reference ${index + 1}`
            ));
            sourceCard.appendChild(createElement("div", "", source));
            chatSources.appendChild(sourceCard);
        });

        sourcesContainer.hidden = false;
    }

    chatForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const question = chatInput.value.trim();
        if (!question || sendButton.disabled) return;

        addChatMessage("user", question);
        chatInput.value = "";
        chatStatus.textContent = "Generating response...";
        sendButton.disabled = true;

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    question,
                    history: conversationHistory,
                    code_context: latestReviewContext
                })
            });

            const data = await response.json();
            if (!response.ok) {
                throw new Error(
                    data.detail || "Unable to generate a response."
                );
            }

            const answer = data.answer || "No response received.";
            addChatMessage("assistant", answer);

            conversationHistory.push(
                { role: "user", content: question },
                { role: "assistant", content: answer }
            );
            conversationHistory = conversationHistory.slice(-8);

            displaySources(data.sources || []);
            chatStatus.textContent = "";
        } catch (error) {
            addChatMessage(
                "assistant",
                `Unable to generate a response: ${error.message}`
            );
            chatStatus.textContent = "Please try again.";
        } finally {
            sendButton.disabled = false;
            chatInput.focus();
        }
    });

    chatInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
            event.preventDefault();
            chatForm.requestSubmit();
        }
    });

    document.querySelectorAll(".suggestion").forEach((button) => {
        button.addEventListener("click", () => {
            chatInput.value = button.dataset.question || "";
            chatInput.focus();
            chatForm.requestSubmit();
        });
    });

    clearButton.addEventListener("click", () => {
        conversationHistory = [];
        chatMessages.replaceChildren();

        const welcome = createElement("div", "chat-welcome");
        const avatar = createElement("div", "assistant-avatar", "S");
        const content = createElement("div", "");
        content.appendChild(createElement(
            "strong", "", "Security Assistant"
        ));
        content.appendChild(createElement(
            "p", "",
            "How can I help? Ask about SQL injection, XSS, authentication or secure coding."
        ));
        welcome.append(avatar, content);
        chatMessages.appendChild(welcome);

        chatSources.replaceChildren();
        sourcesContainer.hidden = true;
        chatStatus.textContent = "";
        chatInput.value = "";
    });
});

// =====================================
// CODE REVIEW ANALYTICS - CHARTS
// =====================================

let radarChartInstance = null;
let severityChartInstance = null;
let categoryChartInstance = null;
let healthGaugeInstance = null;


// Get severity counts
function getSeverityCounts(data) {
    const findings = data.findings || [];
    const counts = data.severity_counts || {};

    return {
        HIGH: counts.HIGH ?? counts.high ??
            findings.filter(f => String(f.severity).toUpperCase() === "HIGH").length,

        MEDIUM: counts.MEDIUM ?? counts.medium ??
            findings.filter(f => String(f.severity).toUpperCase() === "MEDIUM").length,

        LOW: counts.LOW ?? counts.low ??
            findings.filter(f => String(f.severity).toUpperCase() === "LOW").length
    };
}


// Extract vulnerability categories
function getCategoryCounts(data) {
    const findings = data.findings || {};
    const categories = {};

    findings.forEach(finding => {
        const category =
            finding.category ||
            finding.type ||
            finding.rule ||
            finding.title ||
            "Other";

        categories[category] = (categories[category] || 0) + 1;
    });

    return categories;
}


// Destroy old charts before refreshing
function destroyCharts() {
    [
        radarChartInstance,
        severityChartInstance,
        categoryChartInstance,
        healthGaugeInstance
    ].forEach(chart => {
        if (chart) chart.destroy();
    });
}


// Main chart rendering function
function renderCharts(data) {

    if (typeof Chart === "undefined") {
        console.error("Chart.js has not loaded.");
        return;
    }

    destroyCharts();

    const severity = getSeverityCounts(data);
    const categories = getCategoryCounts(data);

    const categoryLabels = Object.keys(categories);
    const categoryValues = Object.values(categories);

    const healthScore = Math.max(
        0,
        Math.min(100, Number(data.health_score ?? 0))
    );

    // 1. RADAR CHART
    const radarCanvas = document.getElementById("radarChart");

    if (radarCanvas) {
        radarChartInstance = new Chart(radarCanvas, {
            type: "radar",

            data: {
                labels: categoryLabels.length
                    ? categoryLabels
                    : ["No findings"],

                datasets: [{
                    label: "Detected Findings",
                    data: categoryValues.length
                        ? categoryValues
                        : [0],

                    backgroundColor: "rgba(59, 130, 246, 0.2)",
                    borderColor: "#3b82f6",
                    pointBackgroundColor: "#3b82f6",
                    borderWidth: 2
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    r: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });
    }


    // 2. SEVERITY PIE / DOUGHNUT CHART
    const severityCanvas = document.getElementById("severityChart");

    if (severityCanvas) {
        severityChartInstance = new Chart(severityCanvas, {
            type: "doughnut",

            data: {
                labels: ["High", "Medium", "Low"],

                datasets: [{
                    data: [
                        severity.HIGH,
                        severity.MEDIUM,
                        severity.LOW
                    ],

                    backgroundColor: [
                        "#ef4444",
                        "#f59e0b",
                        "#22c55e"
                    ],

                    borderWidth: 0
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "65%",

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }


    // 3. CATEGORY BAR CHART
    const categoryCanvas = document.getElementById("categoryChart");

    if (categoryCanvas) {
        categoryChartInstance = new Chart(categoryCanvas, {
            type: "bar",

            data: {
                labels: categoryLabels.length
                    ? categoryLabels
                    : ["No findings"],

                datasets: [{
                    label: "Number of Findings",

                    data: categoryValues.length
                        ? categoryValues
                        : [0],

                    backgroundColor: "#6366f1",
                    borderRadius: 6
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }


    // 4. CODE HEALTH GAUGE
    const gaugeCanvas = document.getElementById("healthGauge");

    if (gaugeCanvas) {

        const centerTextPlugin = {
            id: "centerText",

            afterDraw(chart) {
                const { ctx, chartArea } = chart;

                if (!chartArea) return;

                const x = (chartArea.left + chartArea.right) / 2;
                const y = (chartArea.top + chartArea.bottom) / 2;

                ctx.save();
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";

                ctx.font = "bold 30px sans-serif";
                ctx.fillStyle = "#64748b";

                ctx.fillText(
                    `${healthScore}/100`,
                    x,
                    y
                );

                ctx.restore();
            }
        };

        healthGaugeInstance = new Chart(gaugeCanvas, {
            type: "doughnut",

            data: {
                labels: ["Health Score", "Remaining"],

                datasets: [{
                    data: [
                        healthScore,
                        100 - healthScore
                    ],

                    backgroundColor: [
                        healthScore >= 75 ? "#22c55e" :
                        healthScore >= 50 ? "#f59e0b" :
                        "#ef4444",

                        "#e2e8f0"
                    ],

                    borderWidth: 0
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                cutout: "78%",
                rotation: -90,
                circumference: 180,

                plugins: {
                    legend: {
                        display: false
                    }
                }
            },

            plugins: [centerTextPlugin]
        });
    }
}
