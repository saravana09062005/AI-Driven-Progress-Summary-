document.getElementById("summarizeBtn").addEventListener("click", async () => {
  const inputText = document.getElementById("inputText").value.trim();
  const summaryOutput = document.getElementById("summaryOutput");
  const chartError = document.getElementById("chartError");
  const ctx = document.getElementById("scoreChart").getContext("2d");

  if (!inputText) {
    alert("Please enter your weekly progress first!");
    return;
  }

  summaryOutput.textContent = "Generating summary... ⏳";
  chartError.textContent = "";

  try {
    const res = await fetch("http://127.0.0.1:5000/summarize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: inputText })
    });

    const data = await res.json();
    if (data.error) throw new Error(data.error);

    // 🧠 Show AI summary
    summaryOutput.innerHTML = data.summary?.replace(/\n/g, "<br>") || "No summary returned.";

    // 🧮 Check chart data
    const days = data.days || [];
    const scores = (data.scores || []).map(s => (isNaN(s) ? 0 : s));

    if (days.length === 0 || scores.length === 0) {
      chartError.textContent = "⚠️ No productivity data available to show the chart.";
      if (window.myChart) window.myChart.destroy();
      return;
    }

    // 🧹 Clear old chart if exists
    if (window.myChart) window.myChart.destroy();

    // 📊 Create chart
    window.myChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: days,
        datasets: [{
          label: "Productivity Level (1 = Low, 2 = Avg, 3 = Prod)",
          data: scores,
          backgroundColor: scores.map(v =>
            v === 1 ? "#ff4d4d" : v === 2 ? "#ffcc00" : "#4caf50"
          ),
          borderWidth: 1
        }]
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: true, max: 3, ticks: { stepSize: 1 } }
        },
        plugins: {
          legend: { display: true, position: "top" },
          title: { display: true, text: "Weekly Productivity Overview" }
        }
      }
    });

  } catch (err) {
    summaryOutput.textContent = "❌ Error: " + err.message;
    chartError.textContent = "Chart rendering failed. Check console.";
    console.error("Chart error:", err);
  }
});
