const progressData = JSON.parse(
            document.getElementById('progressData').textContent
        );

        const dates = progressData.map(record => record.date);
        const weights = progressData.map(record => record.max_weight);
        
        const canvas = document.getElementById('progressChart');

        new Chart(canvas, {
            type:'line',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Maximum Weight (kg)',
                    data: weights,
                    borderColor: '#38bdf8',
                    backgroundColor: '#38bdf8',
                    tension: 0,
                    pointRadius: 5
                }]
            }
        })