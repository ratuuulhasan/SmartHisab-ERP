const canvas = document.querySelector("#activity");
const daily = JSON.parse(document.querySelector("#daily-series").textContent);
new Chart(canvas, {
    type: "bar",
    data: {
        labels: daily.map(row => row[0]),
        datasets: [
            {label: canvas.dataset.sales, data: daily.map(row => Number(row[1])), backgroundColor: "#bd3853"},
            {label: canvas.dataset.purchases, data: daily.map(row => Number(row[2])), backgroundColor: "#5584ae"}
        ]
    },
    options: {responsive:true, maintainAspectRatio:false, animation:false, scales:{y:{beginAtZero:true}}}
});
