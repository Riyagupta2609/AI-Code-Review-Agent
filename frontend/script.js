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
                language: data.language || validatedLanguage,
                findings: data.findings || [],
                pr_summary: data.pr_summary || {},
                health_score: data.health_score,
                health_status: data.health_status,
                severity_counts: data.severity_counts || {}
            };

            renderDashboard(data);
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

    if (welcome) {
        welcome.remove();
    }

    const message = createElement(
        "div",
        `chat-message ${role}`
    );

    const messageContent = createElement(
        "div",
        "chat-message-content"
    );

    if (role === "assistant") {
        const answer = content ||
            "I couldn't generate a response. Please try again.";

        // Convert Markdown into HTML and sanitize it.
        const html = marked.parse(answer, {
            gfm: true,
            breaks: true
        });

        messageContent.innerHTML = DOMPurify.sanitize(html);
    } else {
        // Keep user messages as plain text.
        messageContent.textContent = content;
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
