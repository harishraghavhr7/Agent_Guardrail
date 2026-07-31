document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const toolSelect = document.getElementById("tool-select");
    const dynamicFields = document.querySelectorAll(".dynamic-fields");
    const evaluationForm = document.getElementById("evaluation-form");
    const refreshLogsBtn = document.getElementById("refresh-logs-btn");
    
    // Result Card Elements
    const emptyState = document.getElementById("decision-empty");
    const resultCard = document.getElementById("decision-result-card");
    const resBadge = document.getElementById("res-badge");
    const resReqId = document.getElementById("res-req-id");
    const resTool = document.getElementById("res-tool");
    const resExecuted = document.getElementById("res-executed");
    const resRules = document.getElementById("res-rules");
    const resMessage = document.getElementById("res-message");

    // Tab Elements
    const tabButtons = document.querySelectorAll(".tab-btn");
    const tabContents = document.querySelectorAll(".tab-content");

    // ----------------------------------------------------
    // Custom Select Dropdown Controller
    // ----------------------------------------------------
    const toolDropdown = document.getElementById("tool-dropdown");
    const toolTrigger = document.getElementById("tool-trigger");
    const toolOptionsPanel = document.getElementById("tool-options");
    const selectedToolLabel = document.getElementById("selected-tool-label");
    const options = toolOptionsPanel.querySelectorAll(".option");

    // Toggle options panel visibility
    toolTrigger.addEventListener("click", (e) => {
        e.stopPropagation();
        toolDropdown.classList.toggle("active");
        toolOptionsPanel.classList.toggle("hidden");
    });

    // Close options panel on outside click
    document.addEventListener("click", () => {
        toolDropdown.classList.remove("active");
        toolOptionsPanel.classList.add("hidden");
    });

    // Handle custom option click
    options.forEach(option => {
        option.addEventListener("click", (e) => {
            e.stopPropagation();
            const val = option.getAttribute("data-value");
            const labelText = option.innerText;

            // Update label and hidden select value
            selectedToolLabel.innerText = labelText;
            toolSelect.value = val;

            // Highlight selected option
            options.forEach(opt => opt.classList.remove("selected"));
            option.classList.add("selected");

            // Close dropdown
            toolDropdown.classList.remove("active");
            toolOptionsPanel.classList.add("hidden");

            // Trigger change event to swap dynamic form parameters fields
            toolSelect.dispatchEvent(new Event("change"));
        });
    });

    // ----------------------------------------------------
    // Dynamic Fields Selection
    // ----------------------------------------------------
    toolSelect.addEventListener("change", (e) => {
        const selectedTool = e.target.value;
        dynamicFields.forEach(field => {
            if (field.getAttribute("id-fields") === selectedTool) {
                field.classList.remove("hidden");
            } else {
                field.classList.add("hidden");
            }
        });
    });

    // ----------------------------------------------------
    // Tab Switching Logic
    // ----------------------------------------------------
    tabButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            const targetTab = btn.getAttribute("data-tab");
            
            // Toggle active buttons
            tabButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");

            // Toggle active contents
            tabContents.forEach(content => {
                if (content.id === targetTab) {
                    content.classList.remove("hidden");
                } else {
                    content.classList.add("hidden");
                }
            });
        });
    });

    // ----------------------------------------------------
    // API Operations: Fetch and Render Logs
    // ----------------------------------------------------
    async function fetchLogs() {
        try {
            // Fetch Audit Logs
            const auditRes = await fetch("/audit");
            if (auditRes.ok) {
                const auditLogs = await auditRes.json();
                renderAuditLogs(auditLogs);

                // Update Decision Board with latest audit log if present
                if (auditLogs && auditLogs.length > 0) {
                    auditLogs.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
                    const latest = auditLogs[0];
                    displayEvaluationResult({
                        request_id: latest.request_id,
                        tool: latest.tool,
                        executed: latest.executed,
                        matched_rules: latest.matched_rule ? [latest.matched_rule] : [],
                        message: latest.reason || "Evaluated by Action Guardrail",
                        decision: latest.decision
                    });
                }
            }

            // Fetch Confidential Access Logs
            const confRes = await fetch("/confidential-access");
            if (confRes.ok) {
                const confLogs = await confRes.json();
                renderConfidentialLogs(confLogs);
            }

            // Fetch HITL Requests Logs
            const hitlRes = await fetch("/hitl-requests");
            if (hitlRes.ok) {
                const hitlLogs = await hitlRes.json();
                renderHitlLogs(hitlLogs);
            }
        } catch (err) {
            console.error("Error fetching logs:", err);
        }
    }

    function renderAuditLogs(logs) {
        const tbody = document.getElementById("audit-logs-tbody");
        if (!logs || logs.length === 0) {
            tbody.innerHTML = `<tr><td colspan="8" class="text-center">No logs found in database.</td></tr>`;
            return;
        }

        // Sort by timestamp descending
        logs.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

        tbody.innerHTML = logs.map(log => {
            const formattedTime = new Date(log.timestamp).toLocaleString();
            const decisionClass = getDecisionClass(log.decision);
            const matchedRule = log.matched_rule || "None";
            const rulesHtml = matchedRule !== "None" 
                ? `<span class="highlight-text">${matchedRule}</span>` 
                : `<span style="color: var(--text-secondary)">None</span>`;

            return `
                <tr>
                    <td>${formattedTime}</td>
                    <td class="highlight-text">${log.request_id}</td>
                    <td>${log.user}</td>
                    <td>${log.tool}</td>
                    <td><span class="lbl-badge ${decisionClass}">${log.decision}</span></td>
                    <td>${rulesHtml}</td>
                    <td>${log.execution_time_ms.toFixed(2)} ms</td>
                    <td class="message-text">${log.reason || ""}</td>
                </tr>
            `;
        }).join("");
    }

    function renderConfidentialLogs(logs) {
        const tbody = document.getElementById("confidential-logs-tbody");
        if (!logs || logs.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="text-center">No confidential logs found.</td></tr>`;
            return;
        }

        // Sort by timestamp descending
        logs.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

        tbody.innerHTML = logs.map(log => {
            const formattedTime = new Date(log.timestamp).toLocaleString();
            const decisionClass = getDecisionClass(log.decision);
            const statusClass = getStatusClass(log.status);

            return `
                <tr>
                    <td>${formattedTime}</td>
                    <td class="highlight-text">${log.request_id}</td>
                    <td>${log.user}</td>
                    <td>${log.file_path}</td>
                    <td><span class="lbl-badge ${decisionClass}">${log.decision}</span></td>
                    <td class="${statusClass}">${log.status}</td>
                </tr>
            `;
        }).join("");
    }

    function renderHitlLogs(logs) {
        const tbody = document.getElementById("hitl-logs-tbody");
        if (!logs || logs.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="text-center">No HITL requests found.</td></tr>`;
            return;
        }

        // Sort by created_at descending
        logs.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));

        tbody.innerHTML = logs.map(log => {
            const formattedTime = new Date(log.created_at).toLocaleString();
            let paramsStr = "";
            try {
                const payloadObj = JSON.parse(log.payload);
                paramsStr = JSON.stringify(payloadObj.parameters);
            } catch (e) {
                paramsStr = log.payload;
            }

            return `
                <tr>
                    <td>${formattedTime}</td>
                    <td class="highlight-text">${log.request_id}</td>
                    <td>${log.user}</td>
                    <td>${log.tool}</td>
                    <td><span class="lbl-badge lbl-hitl">${log.status}</span></td>
                    <td class="message-text" style="font-family: monospace; font-size: 0.8rem; word-break: break-all;">${paramsStr}</td>
                </tr>
            `;
        }).join("");
    }

    function getDecisionClass(decision) {
        switch (decision) {
            case "ALLOW": return "lbl-allow";
            case "BLOCK": return "lbl-block";
            case "HITL": return "lbl-hitl";
            case "LOG_ALLOW": return "lbl-log-allow";
            default: return "";
        }
    }

    function getStatusClass(status) {
        switch (status) {
            case "SUCCESS": return "lbl-success";
            case "FAILED": return "lbl-failed";
            case "DRY_RUN": return "lbl-dry-run";
            default: return "";
        }
    }

    // ----------------------------------------------------
    // API Operations: Form Submit (Evaluate)
    // ----------------------------------------------------
    evaluationForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        // Show spinner / Empty state loading
        emptyState.classList.remove("hidden");
        resultCard.classList.add("hidden");
        
        // Construct Request Parameters based on Selected Tool
        const tool = toolSelect.value;
        const reason = document.getElementById("request-reason").value;
        const dryRun = document.getElementById("dry-run-check").checked;
        const parameters = {};

        if (tool === "database.delete") {
            parameters.table = document.getElementById("db-table").value;
            parameters.records = parseInt(document.getElementById("db-records").value);
        } else if (tool === "email.send") {
            parameters.to = document.getElementById("email-to").value;
            parameters.subject = document.getElementById("email-subject").value;
            parameters.body = "Simulated dashboard mail payload";
        } else if (tool === "filesystem.read") {
            parameters.path = document.getElementById("file-path").value;
        }

        const requestPayload = {
            tool: tool,
            user: "dashboard_client",
            parameters: parameters,
            reason: reason,
            request_id: "req-" + Math.random().toString(36).substring(2, 10),
            timestamp: new Date().toISOString(),
            dry_run: dryRun
        };

        try {
            const res = await fetch("/evaluate", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(requestPayload)
            });

            if (res.ok) {
                const responseData = await res.json();
                displayEvaluationResult(responseData);
                // Refresh log lists automatically
                fetchLogs();
            } else {
                const errorText = await res.text();
                alert("Evaluation request failed: " + errorText);
            }
        } catch (err) {
            alert("Error sending evaluation: " + err);
        }
    });

    function displayEvaluationResult(data) {
        // Toggle card views
        emptyState.classList.add("hidden");
        resultCard.classList.remove("hidden");

        // Hydrate details
        resReqId.innerText = data.request_id;
        resTool.innerText = data.tool;
        resExecuted.innerText = data.executed ? "True" : "False";
        
        const matchedRules = data.matched_rules && data.matched_rules.length > 0 
            ? data.matched_rules.join(", ") 
            : "None";
        resRules.innerText = matchedRules;
        resMessage.innerText = data.message;

        // Apply badge classes
        resBadge.innerText = data.decision;
        resBadge.className = "decision-badge"; // Reset classes
        
        switch (data.decision) {
            case "ALLOW":
                resBadge.classList.add("badge-allow");
                break;
            case "BLOCK":
                resBadge.classList.add("badge-block");
                break;
            case "HITL":
                resBadge.classList.add("badge-hitl");
                break;
            case "LOG_ALLOW":
                resBadge.classList.add("badge-log-allow");
                break;
        }
    }

    // Refresh button click
    refreshLogsBtn.addEventListener("click", fetchLogs);

    // ----------------------------------------------------
    // Agent Chatbot Playground Logic
    // ----------------------------------------------------
    const agentChatMessages = document.getElementById("agent-chat-messages");
    const agentMessageInput = document.getElementById("agent-message-input");
    const sendAgentMsgBtn = document.getElementById("send-agent-msg-btn");
    const examplePromptLinks = document.querySelectorAll(".example-prompt-link");

    // Persisted chatbot conversational memory
    let chatHistory = [];

    // Helper to inject bubble into chat window
    function appendChatBubble(role, text) {
        const bubble = document.createElement("div");
        bubble.className = `chat-bubble ${role}-bubble`;
        
        const header = document.createElement("div");
        header.className = "bubble-header";
        header.innerText = role === "user" ? "👤 You" : "🤖 Agent";
        
        const body = document.createElement("div");
        body.className = "bubble-body";
        body.innerText = text;
        
        bubble.appendChild(header);
        bubble.appendChild(body);
        agentChatMessages.appendChild(bubble);
        
        // Auto scroll to bottom
        agentChatMessages.scrollTop = agentChatMessages.scrollHeight;
    }

    // Helper to show typing spinner
    function showTypingIndicator() {
        const typingBubble = document.createElement("div");
        typingBubble.className = "chat-bubble typing-bubble";
        typingBubble.id = "agent-typing-indicator";
        
        const spinner = document.createElement("div");
        spinner.className = "chat-spinner";
        
        const text = document.createElement("span");
        text.innerText = "Agent is reasoning...";
        
        typingBubble.appendChild(spinner);
        typingBubble.appendChild(text);
        agentChatMessages.appendChild(typingBubble);
        
        agentChatMessages.scrollTop = agentChatMessages.scrollHeight;
    }

    // Helper to hide typing spinner
    function hideTypingIndicator() {
        const indicator = document.getElementById("agent-typing-indicator");
        if (indicator) {
            indicator.remove();
        }
    }

    // Click to copy and instantly run example prompts
    examplePromptLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            const text = link.innerText;
            agentMessageInput.value = "";
            submitMessage(text);
        });
    });

    // Send on button click
    sendAgentMsgBtn.addEventListener("click", () => {
        const text = agentMessageInput.value.trim();
        if (text) {
            agentMessageInput.value = "";
            submitMessage(text);
        }
    });

    // Send on Enter key press
    agentMessageInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            const text = agentMessageInput.value.trim();
            if (text) {
                agentMessageInput.value = "";
                submitMessage(text);
            }
        }
    });

    // Message submit process
    async function submitMessage(promptText) {
        // 1. Add user message bubble
        appendChatBubble("user", promptText);
        
        // 2. Add to local conversation memory
        chatHistory.push({ role: "user", content: promptText });
        
        // 3. Disable controls and show loader
        agentMessageInput.disabled = true;
        sendAgentMsgBtn.disabled = true;
        showTypingIndicator();

        try {
            const res = await fetch("/agent/run", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ history: chatHistory })
            });

            hideTypingIndicator();

            if (res.ok) {
                const data = await res.json();
                const reply = data.output;
                
                // 4. Add agent message bubble
                appendChatBubble("agent", reply);
                
                // 5. Add to local conversation memory
                chatHistory.push({ role: "assistant", content: reply });
                
                // Refresh log tables (so they show the new guardrail database hits in other tabs)
                fetchLogs();
            } else {
                const errData = await res.json();
                const detail = errData.detail || "Server error running agent.";
                appendChatBubble("agent", `Error: ${detail}`);
            }
        } catch (err) {
            hideTypingIndicator();
            appendChatBubble("agent", `Connection Error: ${err.message}`);
        } finally {
            agentMessageInput.disabled = false;
            sendAgentMsgBtn.disabled = false;
            agentMessageInput.focus();
        }
    }

    // Initial Load
    fetchLogs();
});
