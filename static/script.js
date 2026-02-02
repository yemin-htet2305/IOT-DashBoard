let chart;
// Initialize chart
function initChart() {
    const ctx = document.getElementById('sensorChart').getContext('2d');

    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],   // ✅ FIXED
            datasets: [
                {
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: '#FF6B6B',
                    backgroundColor: 'rgba(255, 107, 107, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y'
                },
                {
                    label: 'Humidity (%)',
                    data: [],
                    borderColor: '#4ECDC4',
                    backgroundColor: 'rgba(78, 205, 196, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { position: 'left' },
                y1: { position: 'right', grid: { drawOnChartArea: false } }
            }
        }
    });
}
async function fetchAndUpdateChart() {
    try {
        const response = await fetch('/api/sensor-data');
        const data = await response.json();

        const { timestamp, temperature, humidity,fire_status } = data;

        // Update sensor cards
        document.getElementById('tempValue').textContent =
            temperature.toFixed(2) + ' °C';

        document.getElementById('humidityValue').textContent =
            humidity.toFixed(2) + ' %';

        document.getElementById('FireStatus').textContent =
            fire_status? "🔥": "😁"


        // Push new data
        chart.data.labels.push(timestamp);
        chart.data.datasets[0].data.push(temperature);
        chart.data.datasets[1].data.push(humidity);

        // Optional: limit points (keep last 20)
        const MAX_POINTS = 11;
        if (chart.data.labels.length > MAX_POINTS) {
            chart.data.labels.shift();
            chart.data.datasets.forEach(ds => ds.data.shift());
        }

        chart.update('none'); // smooth update
    } catch (error) {
        console.error('Error fetching sensor data:', error);
    }
}


// Toggle button and submit form
function toggleAndSubmit(name) {
    const input = document.getElementById(name);
    const button = document.getElementById(name + '-btn');
    const form = document.getElementById('controlForm');

    // Disable buttons to prevent double-clicking
    document.getElementById('buzzer-btn').disabled = true;
    document.getElementById('fun-btn').disabled = true;

    // Toggle the value
    const newValue = input.value === 'true' ? 'false' : 'true';
    input.value = newValue;

    // Update button appearance immediately
    if (newValue === 'true') {
        button.classList.remove('btn-inactive');
        button.classList.add('btn-active');
        button.querySelector('.btn-status').textContent = 'ON';
    } else {
        button.classList.remove('btn-active');
        button.classList.add('btn-inactive');
        button.querySelector('.btn-status').textContent = 'OFF';
    }

    // Send form data via AJAX to prevent page reload
    const formData = new FormData();
    formData.append('buzzer', document.getElementById('buzzer').value);
    formData.append('fun', document.getElementById('fun').value);

    fetch('/', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        // Re-enable buttons after request completes
        document.getElementById('buzzer-btn').disabled = false;
        document.getElementById('fun-btn').disabled = false;
    })
    .catch(error => {
        console.error('Error submitting form:', error);
        // Re-enable buttons even if there's an error
        document.getElementById('buzzer-btn').disabled = false;
        document.getElementById('fun-btn').disabled = false;
    });
}

// Initialize chart on page load
window.addEventListener('load', function() {
    initChart();
    // Fetch new data every 1 second
    setInterval(fetchAndUpdateChart, 5000);
});