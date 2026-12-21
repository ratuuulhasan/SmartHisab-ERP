const canvas = document.querySelector("#activity");
const daily = JSON.parse(document.querySelector("#daily-series").textContent);
const locale = document.documentElement.lang === "bn" ? "bn-BD" : "en-IN";
const format = new Intl.NumberFormat(locale, {maximumFractionDigits: 2});
const ink = getComputedStyle(document.body).color;
const activityChart = new Chart(canvas, {
    type: "bar",
    data: {
        labels: daily.map(row => row[0]),
        datasets: [
            {label: canvas.dataset.sales, data: daily.map(row => Number(row[1])), backgroundColor: "#bd3853"},
            {label: canvas.dataset.purchases, data: daily.map(row => Number(row[2])), backgroundColor: "#5584ae"}
        ]
    },
    options: {responsive:true, maintainAspectRatio:false, animation:false, color:ink,
        plugins:{tooltip:{callbacks:{label:item => item.dataset.label + " · ৳ " + format.format(item.parsed.y)}}},
        scales:{
            x:{ticks:{color:ink, maxTicksLimit:7}},
            y:{beginAtZero:true, ticks:{color:ink, callback:value => "৳ " + format.format(value)}}
        }}
});

document.querySelector("#theme")?.addEventListener("click", () => {
    const color = getComputedStyle(document.body).color;
    const options = activityChart.options;
    options.color = color;
    options.plugins.legend.labels.color = color;
    options.scales.x.ticks.color = color;
    options.scales.y.ticks.color = color;
    activityChart.update("none");
});
