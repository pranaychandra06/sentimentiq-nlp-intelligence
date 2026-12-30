
const $ = (id) => document.getElementById(id);

let sentimentChart = null;
let comparisonChart = null;
let historyRecords = [];

if (window.lucide) {
    lucide.createIcons();
}

async function api(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed.");
    }

    return data;
}

function openPage(pageName) {

    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    document.querySelectorAll(".nav-item").forEach(item => {
        item.classList.toggle(
            "active",
            item.dataset.page === pageName
        );
    });

    $(pageName).classList.add("active");

    if (pageName === "overview") {
        loadStatistics();
    }

    if (pageName === "history") {
        loadHistory();
    }
}

document.querySelectorAll(".nav-item").forEach(button => {

    button.addEventListener("click", () => {
        openPage(button.dataset.page);
    });

});

document.querySelectorAll("[data-go]").forEach(button => {

    button.addEventListener("click", () => {
        openPage(button.dataset.go);
    });

});

async function checkHealth() {

    try {

        await api("/api/health");

        $("systemStatus").textContent = "System Online";

    } catch {

        $("systemStatus").textContent = "System Offline";

    }
}

async function loadStatistics() {

    try {

        const data = await api("/api/statistics");

        $("totalCount").textContent = data.total;
        $("positiveCount").textContent = data.positive;
        $("negativeCount").textContent = data.negative;
        $("neutralCount").textContent = data.neutral;

        $("avgPolarity").textContent =
            data.average_polarity.toFixed(2);

        $("avgSubjectivity").textContent =
            data.average_subjectivity.toFixed(2);

        renderCharts(data);

    } catch (error) {

        console.error(error);

    }
}

function renderCharts(data) {

    if (!window.Chart) {
        return;
    }

    Chart.defaults.color = "#94a3b8";
    Chart.defaults.borderColor = "#24324a";

    const labels = [
        "Positive",
        "Negative",
        "Neutral"
    ];

    const values = [
        data.positive,
        data.negative,
        data.neutral
    ];

    const colors = [
        "#34d399",
        "#fb7185",
        "#94a3b8"
    ];

    if (sentimentChart) {
        sentimentChart.destroy();
    }

    if (comparisonChart) {
        comparisonChart.destroy();
    }

    sentimentChart = new Chart(
        $("sentimentChart"),
        {
            type: "doughnut",

            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderWidth: 0
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "70%",

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        }
    );

    comparisonChart = new Chart(
        $("comparisonChart"),
        {
            type: "bar",

            data: {
                labels: labels,

                datasets: [{
                    label: "Analyses",
                    data: values,
                    backgroundColor: colors,
                    borderRadius: 8
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        display: false
                    }
                },

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        }
    );
}

function updateCharacterCount() {

    $("charCount").textContent =
        `${$("textInput").value.length} / 10000 characters`;

}

$("textInput").addEventListener(
    "input",
    updateCharacterCount
);

document.querySelectorAll(".sample").forEach(button => {

    button.addEventListener("click", () => {

        $("textInput").value = button.dataset.text;

        updateCharacterCount();

    });

});

$("analyzeButton").addEventListener("click", async () => {

    const text = $("textInput").value.trim();

    const button = $("analyzeButton");

    $("analysisError").textContent = "";

    $("resultPanel").hidden = true;

    if (!text) {

        $("analysisError").textContent =
            "Please enter text to analyze.";

        return;
    }

    button.disabled = true;
    button.textContent = "Analyzing...";

    try {

        const result = await api("/api/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({ text })

        });

        $("resultSentiment").textContent =
            result.sentiment;

        $("resultSentiment").className =
            `${result.sentiment.toLowerCase()}-text`;

        $("resultPolarity").textContent =
            result.polarity.toFixed(4);

        $("resultSubjectivity").textContent =
            result.subjectivity.toFixed(4);

        $("resultIntensity").textContent =
            result.intensity;

        $("polarityMarker").style.left =
            `${(result.polarity + 1) * 50}%`;

        $("resultWords").textContent =
            `${result.word_count} words | ` +
            `${result.character_count} characters`;

        $("resultPanel").hidden = false;

    } catch (error) {

        $("analysisError").textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Analyze Sentiment";

    }

});

function addTableRow(table, values, sentimentIndex) {

    const row = document.createElement("tr");

    values.forEach((value, index) => {

        const cell = document.createElement("td");

        cell.textContent = value;

        if (index === sentimentIndex) {

            cell.className =
                `${String(value).toLowerCase()}-text`;

        }

        row.appendChild(cell);

    });

    table.appendChild(row);
}

$("bulkButton").addEventListener("click", async () => {

    const file = $("csvFile").files[0];

    const button = $("bulkButton");

    $("bulkError").textContent = "";
    $("bulkResult").hidden = true;

    if (!file) {

        $("bulkError").textContent =
            "Please select a CSV file.";

        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    button.disabled = true;
    button.textContent = "Analyzing dataset...";

    try {

        const data = await api("/api/bulk", {

            method: "POST",
            body: formData

        });

        $("bulkSummary").textContent =
            `Total: ${data.total} | ` +
            `Positive: ${data.positive} | ` +
            `Negative: ${data.negative} | ` +
            `Neutral: ${data.neutral}`;

        const table = $("bulkTable");

        table.replaceChildren();

        data.results.forEach(result => {

            addTableRow(table, [
                result.text,
                result.sentiment,
                result.polarity,
                result.subjectivity
            ], 1);

        });

        $("bulkResult").hidden = false;

    } catch (error) {

        $("bulkError").textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Analyze Dataset";

    }

});

async function loadHistory() {

    try {

        historyRecords = await api("/api/history");

        renderHistory();

    } catch (error) {

        alert(error.message);

    }
}

function renderHistory() {

    const table = $("historyTable");

    table.replaceChildren();

    const search =
        $("historySearch").value.toLowerCase();

    const filter = $("historyFilter").value;

    const records = historyRecords.filter(record => {

        const matchesSearch =
            record.text.toLowerCase().includes(search);

        const matchesFilter =
            filter === "All" ||
            record.sentiment === filter;

        return matchesSearch && matchesFilter;

    });

    if (!records.length) {

        const row = document.createElement("tr");

        const cell = document.createElement("td");

        cell.colSpan = 6;
        cell.textContent = "No analysis records found.";

        row.appendChild(cell);
        table.appendChild(row);

        return;
    }

    records.forEach(record => {

        addTableRow(table, [
            record.id,
            record.text,
            record.sentiment,
            record.polarity,
            record.subjectivity,
            record.created_at
        ], 2);

    });
}

$("historySearch").addEventListener(
    "input",
    renderHistory
);

$("historyFilter").addEventListener(
    "change",
    renderHistory
);

$("exportButton").addEventListener("click", () => {

    if (!historyRecords.length) {

        alert("No records available to export.");

        return;
    }

    window.location.href = "/api/export";

});

$("clearButton").addEventListener("click", async () => {

    const confirmed = confirm(
        "Permanently delete all analysis history?"
    );

    if (!confirmed) {
        return;
    }

    try {

        await api("/api/history", {
            method: "DELETE"
        });

        await loadHistory();

    } catch (error) {

        alert(error.message);

    }
});

checkHealth();
loadStatistics();
