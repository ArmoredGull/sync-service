document.addEventListener('DOMContentLoaded', function() {
    loadDemoData();
    if (document.getElementById('logOutput')) {
        loadLogs();
        setInterval(loadLogs, 5000); // автообновление логов каждые 5 сек
    }

    document.getElementById('generateDemoBtn')?.addEventListener('click', function() {
        fetch('/api/generate_demo', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ count: 50 })
        })
        .then(response => response.json())
        .then(data => {
            alert(`Сгенерировано ${data.count} сотрудников`);
            loadDemoData();
        });
    });

    document.getElementById('clearDemoBtn')?.addEventListener('click', function() {
        fetch('/api/clear_demo', { method: 'POST' })
        .then(() => {
            alert('Демо-данные очищены');
            loadDemoData();
        });
    });

    document.getElementById('refreshDataBtn')?.addEventListener('click', loadDemoData);

    document.getElementById('sendBatchBtn')?.addEventListener('click', function() {
        const batchSize = document.getElementById('batchSize').value;
        // Получаем первые batchSize записей из демо-данных
        fetch('/api/demo_data')
        .then(res => res.json())
        .then(allData => {
            const batch = allData.slice(0, batchSize);
            if (batch.length === 0) {
                alert('Нет данных для отправки. Сначала сгенерируйте сотрудников.');
                return;
            }
            return fetch('/api/sync', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(batch)
            });
        })
        .then(res => res.json())
        .then(result => {
            document.getElementById('sendResult').innerText = 'Результат: AD - ' + result.ad + ', IPA - ' + result.ipa;
            loadDemoData(); // обновим данные, чтобы увидеть время синхронизации
        })
        .catch(err => {
            document.getElementById('sendResult').innerText = 'Ошибка: ' + err;
        });
    });
});

function loadDemoData() {
    fetch('/api/demo_data')
    .then(res => res.json())
    .then(data => {
        const tbody = document.querySelector('#employeeTable tbody');
        if (!tbody) return;
        tbody.innerHTML = '';
        data.forEach(emp => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${emp.tab_number || ''}</td>
                <td>${emp.fio || ''}</td>
                <td>${emp.department || ''}</td>
                <td>${emp.position || ''}</td>
                <td>${emp.login || ''}</td>
                <td>${emp.last_sync_ad ? new Date(emp.last_sync_ad).toLocaleString() : '-'}</td>
                <td>${emp.last_sync_ipa ? new Date(emp.last_sync_ipa).toLocaleString() : '-'}</td>
            `;
            tbody.appendChild(row);
        });
    });
}

function loadLogs() {
    fetch('/api/logs')
    .then(res => res.json())
    .then(data => {
        const logOutput = document.getElementById('logOutput');
        if (logOutput) {
            logOutput.innerText = data.logs.join('\n');
        }
    });
}