document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const queryForm = document.getElementById("query-form");
    const queryInput = document.getElementById("query-input");
    const submitBtn = document.getElementById("submit-btn");
    const btnSpinner = document.getElementById("btn-spinner");
    const btnText = submitBtn.querySelector(".btn-text");
    
    const welcomePlaceholder = document.getElementById("welcome-placeholder");
    const resultsSection = document.getElementById("results-section");
    
    // Result details elements
    const chartTypeBadge = document.getElementById("chart-type-badge");
    const chartImg = document.getElementById("chart-img");
    const chartPlaceholder = document.getElementById("chart-placeholder");
    const chartOverlay = document.getElementById("chart-loading");
    
    const reasoningText = document.getElementById("reasoning-text");
    const sqlCode = document.getElementById("sql-code");
    const copySqlBtn = document.getElementById("copy-sql-btn");
    
    const rowCountBadge = document.getElementById("row-count-badge");
    const tableHeaders = document.getElementById("table-headers");
    const tableBody = document.getElementById("table-body");
    
    const errorBanner = document.getElementById("error-banner");
    const errorMessage = document.getElementById("error-message");
    const closeErrorBtn = document.getElementById("close-error-btn");

    // Copy SQL Logic
    copySqlBtn.addEventListener("click", () => {
        const sqlText = sqlCode.textContent;
        navigator.clipboard.writeText(sqlText).then(() => {
            const copyText = copySqlBtn.querySelector(".copy-text");
            copyText.textContent = "Copied!";
            setTimeout(() => {
                copyText.textContent = "Copy";
            }, 1500);
        }).catch(err => {
            console.error("Failed to copy text: ", err);
        });
    });

    // Close Error Banner
    closeErrorBtn.addEventListener("click", () => {
        errorBanner.classList.add("hidden");
    });

    // Setup preset cards click actions
    const presetCards = document.querySelectorAll(".preset-card");
    presetCards.forEach(card => {
        card.addEventListener("click", () => {
            const prompt = card.getAttribute("data-prompt");
            queryInput.value = prompt;
            executeQuery(prompt);
        });
    });

    // Handle Form Submit
    queryForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const prompt = queryInput.value.trim();
        if (prompt) {
            executeQuery(prompt);
        }
    });

    // Execute API Query function
    async function executeQuery(prompt) {
        // Clear previous state and show loader
        setLoadingState(true);
        errorBanner.classList.add("hidden");

        try {
            const response = await fetch("/api/ai/query", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ prompt: prompt })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Error querying database. Check generated SQL.");
            }

            renderResults(data);
        } catch (error) {
            console.error("Query Execution Failed:", error);
            showError(error.message);
        } finally {
            setLoadingState(false);
        }
    }

    // Set UI loading states
    function setLoadingState(isLoading) {
        if (isLoading) {
            submitBtn.disabled = true;
            btnSpinner.style.display = "block";
            btnText.style.opacity = "0.7";
            chartOverlay.classList.remove("hidden");
        } else {
            submitBtn.disabled = false;
            btnSpinner.style.display = "none";
            btnText.style.opacity = "1";
            chartOverlay.classList.add("hidden");
        }
    }

    // Render results from API response
    function renderResults(data) {
        // Toggle view containers
        welcomePlaceholder.classList.add("hidden");
        resultsSection.classList.remove("hidden");

        const rows = data.data || [];

        // 1. Chart Render
        chartTypeBadge.textContent = data.chart_type;
        if (data.chart_image && data.chart_type !== "Table") {
            chartImg.src = `data:image/png;base64,${data.chart_image}`;
            chartImg.classList.remove("hidden");
            chartPlaceholder.classList.add("hidden");
        } else {
            chartImg.src = "";
            chartImg.classList.add("hidden");
            chartPlaceholder.classList.remove("hidden");
            
            // Adjust message if it's Table type vs failed plot
            if (data.chart_type === "Table") {
                if (rows.length === 1 && Object.keys(rows[0]).length === 1) {
                    // Render single-metric KPI card
                    const key = Object.keys(rows[0])[0];
                    const rawVal = rows[0][key];
                    let displayVal = rawVal;
                    const parsedNum = parseFloat(rawVal);
                    if (!isNaN(parsedNum)) {
                        displayVal = Number.isInteger(parsedNum) ? parsedNum : parsedNum.toFixed(2);
                        if (key.toLowerCase().includes("amount") || key.toLowerCase().includes("revenue") || key.toLowerCase().includes("price") || key.toLowerCase().includes("value") || key.toLowerCase().includes("spent")) {
                            displayVal = "₹" + displayVal;
                        }
                    }
                    const displayTitle = key.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
                    chartPlaceholder.innerHTML = `
                        <div class="kpi-metric-card">
                            <div class="kpi-metric-title">${displayTitle}</div>
                            <div class="kpi-metric-value">${displayVal}</div>
                            <div class="kpi-metric-subtitle">Single Key Performance Indicator (KPI)</div>
                        </div>
                    `;
                } else if (rows.length > 0) {
                    // Render a compact table inside the visualization card
                    const cols = Object.keys(rows[0]);
                    chartPlaceholder.innerHTML = `
                        <div class="compact-table-container">
                            <table class="compact-table">
                                <thead>
                                    <tr>
                                        ${cols.map(col => `<th>${col.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase())}</th>`).join("")}
                                    </tr>
                                </thead>
                                <tbody>
                                    ${rows.map(row => `
                                        <tr>
                                            ${cols.map(col => {
                                                const val = row[col];
                                                if (val === null || val === undefined) {
                                                    return `<td><em class="text-null">null</em></td>`;
                                                } else if (typeof val === "number" && !Number.isInteger(val)) {
                                                    return `<td>${val.toFixed(2)}</td>`;
                                                } else {
                                                    return `<td>${val}</td>`;
                                                }
                                            }).join("")}
                                        </tr>
                                    `).join("")}
                                </tbody>
                            </table>
                        </div>
                    `;
                } else {
                    chartPlaceholder.innerHTML = `<span>📋 Tabular representation is best suited for this detail view. No rows returned.</span>`;
                }
            } else {
                chartPlaceholder.innerHTML = `<span>⚠️ No numerical metrics could be extracted to compile a ${data.chart_type}.</span>`;
            }
        }

        // 2. Reasoning & SQL Code
        reasoningText.textContent = data.reasoning || "No explanation provided.";
        sqlCode.textContent = data.sql_query;

        // 3. Raw Data Table Render
        rowCountBadge.textContent = `${rows.length} row${rows.length === 1 ? "" : "s"}`;

        // Clear table
        tableHeaders.innerHTML = "";
        tableBody.innerHTML = "";

        if (rows.length === 0) {
            tableHeaders.innerHTML = "<th>Result</th>";
            tableBody.innerHTML = "<tr><td style='text-align: center;'>No rows returned from query.</td></tr>";
            return;
        }

        // Generate Headers
        const cols = Object.keys(rows[0]);
        cols.forEach(col => {
            const th = document.createElement("th");
            // Humanize headers e.g. customer_name -> Customer Name
            th.textContent = col.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
            tableHeaders.appendChild(th);
        });

        // Generate Rows
        rows.forEach(row => {
            const tr = document.createElement("tr");
            cols.forEach(col => {
                const td = document.createElement("td");
                const val = row[col];
                
                // Format different data types nicely
                if (val === null || val === undefined) {
                    td.innerHTML = `<em style="color: var(--text-muted);">null</em>`;
                } else if (typeof val === "object") {
                    td.textContent = JSON.stringify(val);
                } else if (typeof val === "number" && !Number.isInteger(val)) {
                    // limit decimal places to 2
                    td.textContent = val.toFixed(2);
                } else {
                    td.textContent = val;
                }
                tr.appendChild(td);
            });
            tableBody.appendChild(tr);
        });
    }

    // Display Error Banner
    function showError(message) {
        errorMessage.textContent = message;
        errorBanner.classList.remove("hidden");
        
        // Auto-dismiss after 8 seconds
        setTimeout(() => {
            errorBanner.classList.add("hidden");
        }, 8000);
    }
});
