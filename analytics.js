let usageChart = null;

async function loadAnalytics() {

    const status = document.getElementById("analyticsStatus");

    try {

        const response = await fetch("/api/analytics");

        if (!response.ok) {
            throw new Error("Analytics API failed");
        }

        const data = await response.json();

        // Update statistics
        document.getElementById("totalRequests").textContent = data.total;
        document.getElementById("successfulRequests").textContent = data.successful;
        document.getElementById("failedRequests").textContent = data.failed;

        status.textContent = "DATABASE CONNECTED";

        // Weekly chart
        const dailyMap = {};

        data.daily.forEach(item => {
            dailyMap[item.day] = item.requests;
        });

        const labels = [];
        const values = [];

        for (let i = 6; i >= 0; i--) {

            const day = new Date();
            day.setDate(day.getDate() - i);

            const key = [
                day.getFullYear(),
                String(day.getMonth() + 1).padStart(2, "0"),
                String(day.getDate()).padStart(2, "0")
            ].join("-");

            labels.push(day.toLocaleDateString("en-IN", {
                weekday: "short"
            }));

            values.push(dailyMap[key] || 0);
        }

        if (usageChart) {
            usageChart.destroy();
        }

        const canvas = document.getElementById("usageChart");

        if (canvas && window.Chart) {
            usageChart = new Chart(canvas, {
                type: "line",

                data: {
                    labels: labels,
                    datasets: [{
                        label: "AI Requests",
                        data: values,
                        borderColor: "#00e5ff",
                        backgroundColor: "rgba(0,229,255,0.12)",
                        fill: true,
                        tension: 0.4,
                        pointRadius: 5
                    }]
                },

                options: {
                    responsive: true,
                    maintainAspectRatio: false,

                    plugins: {
                        legend: {
                            labels: {
                                color: "#ffffff"
                            }
                        }
                    },

                    scales: {
                        x: {
                            ticks: { color: "#929bb5" },
                            grid: { color: "rgba(255,255,255,0.05)" }
                        },

                        y: {
                            beginAtZero: true,
                            ticks: {
                                color: "#929bb5",
                                precision: 0
                            },
                            grid: { color: "rgba(255,255,255,0.05)" }
                        }
                    }
                }
            });
        }

        // Recent activity
        const table = document.getElementById("activityTable");

        table.innerHTML = "";

        if (data.recent.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="3">No activity recorded yet.</td>
                </tr>
            `;
        }

        data.recent.forEach(item => {

            const row = document.createElement("tr");

            const service = document.createElement("td");
            service.textContent = item.activity;

            const result = document.createElement("td");
            result.textContent = item.status.toUpperCase();
            result.className = item.status === "success"
                ? "success-status"
                : "failed-status";

            const date = document.createElement("td");
            date.textContent = new Date(item.created_at).toLocaleString();

            row.append(service, result, date);
            table.appendChild(row);
        });

    } catch (error) {

        console.error("Analytics error:", error);
        status.textContent = "CONNECTION ERROR";

    }
}

document.addEventListener("DOMContentLoaded", () => {
    loadAnalytics();
    setInterval(loadAnalytics, 30000);
});