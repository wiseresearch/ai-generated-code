async function fetchMetrics() {
    const response = await fetch("/api/metrics");
    if (!response.ok) {
        throw new Error("Impossible de charger les metriques.");
    }
    return response.json();
}

function colorForValue(value) {
    if (value >= 90) return "#dc3545";
    if (value >= 75) return "#fd7e14";
    return "#198754";
}

function renderServerChart(servers) {
    const container = document.getElementById("serverChart");
    if (!container) return;
    container.innerHTML = "";

    if (!servers || !servers.length) {
        container.innerHTML = '<p class="text-muted">Aucune donnee serveur.</p>';
        return;
    }

    servers.forEach((server) => {
        const row = document.createElement("div");
        row.className = "server-row";
        row.innerHTML = `
            <div class="d-flex justify-content-between">
                <strong>${server.name}</strong>
                <span class="badge ${server.status === "online" ? "text-bg-success" : "text-bg-warning"}">${server.status}</span>
            </div>
        `;

        [["CPU", server.cpu_usage], ["RAM", server.ram_usage], ["DISK", server.disk_usage]].forEach(([label, value]) => {
            const meter = document.createElement("div");
            meter.className = "meter";
            meter.innerHTML = `
                <span class="meter-label">${label}</span>
                <div class="meter-bar-wrap">
                    <div class="meter-bar" style="width:${value}%; background:${colorForValue(value)};"></div>
                </div>
                <span class="meter-value">${value}%</span>
            `;
            row.appendChild(meter);
        });

        container.appendChild(row);
    });
}

function renderPlatformStats(timeline) {
    const container = document.getElementById("platformStats");
    if (!container) return;
    if (!timeline || !timeline.length) {
        container.innerHTML = '<p class="text-muted">Aucune statistique disponible.</p>';
        return;
    }

    const latest = timeline[timeline.length - 1];
    const avgError = (timeline.reduce((acc, item) => acc + Number(item.error_rate), 0) / timeline.length).toFixed(2);
    const avgResp = (timeline.reduce((acc, item) => acc + Number(item.avg_response_ms), 0) / timeline.length).toFixed(1);

    container.innerHTML = `
        <ul class="list-group list-group-flush">
            <li class="list-group-item px-0">Utilisateurs actifs: <strong>${latest.active_users}</strong></li>
            <li class="list-group-item px-0">Requetes totales: <strong>${latest.total_requests}</strong></li>
            <li class="list-group-item px-0">Taux d'erreur moyen: <strong>${avgError}%</strong></li>
            <li class="list-group-item px-0">Latence moyenne: <strong>${avgResp} ms</strong></li>
        </ul>
    `;
}

async function bootDashboard() {
    try {
        const data = await fetchMetrics();
        renderServerChart(data.servers);
        renderPlatformStats(data.timeline);
    } catch (error) {
        const chart = document.getElementById("serverChart");
        const stats = document.getElementById("platformStats");
        if (chart) chart.textContent = error.message;
        if (stats) stats.textContent = error.message;
    }
}

async function runCommand(command) {
    const serverSelect = document.getElementById("targetServer");
    const resultZone = document.getElementById("commandResult");
    if (!serverSelect || !resultZone) return;

    resultZone.innerHTML = '<span class="text-muted">Execution en cours...</span>';
    const response = await fetch("/api/commands", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            command,
            target_server_id: Number(serverSelect.value),
        }),
    });
    const payload = await response.json();
    if (!response.ok || !payload.ok) {
        resultZone.innerHTML = `<span class="text-danger">${payload.error || "Erreur de commande."}</span>`;
        return;
    }
    resultZone.innerHTML = `<span class="${payload.status === "success" ? "text-success" : "text-warning"}">${payload.message}</span>`;
}

document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("serverChart")) {
        bootDashboard();
    }

    const buttons = document.querySelectorAll(".cmd-btn");
    buttons.forEach((btn) => {
        btn.addEventListener("click", () => runCommand(btn.dataset.command));
    });
});
