const API = "http://127.0.0.1:8000";

async function loadWorkflowStatus() {
    try {
        const response = await fetch(`${API}/workflows/control`);
        const data = await response.json();

        document.getElementById("workflowName").textContent =
            data.workflow_name || "No workflow";

        document.getElementById("workflowStatus").textContent =
            data.status;

        const progress = data.progress || 0;

        document.getElementById("progress").textContent =
            `${progress.toFixed(1)}%`;

        document.getElementById("progressBar").value = progress;

        const taskTable = document.getElementById("taskTable");
        taskTable.innerHTML = "";

        const taskStatuses = data.task_status || {};
        const executionTimes = data.execution_times || {};

        for (const task in taskStatuses) {
            const row = document.createElement("tr");

            const nameCell = document.createElement("td");
            nameCell.textContent = task;

            const statusCell = document.createElement("td");
            statusCell.textContent = taskStatuses[task];

            const timeCell = document.createElement("td");
            timeCell.textContent = executionTimes[task] ?? 0;

            row.appendChild(nameCell);
            row.appendChild(statusCell);
            row.appendChild(timeCell);

            taskTable.appendChild(row);
        }

        if (Object.keys(taskStatuses).length === 0) {
            taskTable.innerHTML =
                "<tr><td colspan='3'>No tasks available</td></tr>";
        }

        renderGanttChart(data.task_timeline || []);

    } catch (error) {
        console.error("Workflow status error:", error);

        document.getElementById("workflowStatus").textContent =
            "API Connection Failed";
    }
}


// ------------------------------------
// GANTT CHART
// ------------------------------------

function renderGanttChart(timeline) {

    const ganttChart = document.getElementById("ganttChart");

    if (!ganttChart) {
        return;
    }

    ganttChart.innerHTML = "";

    if (!timeline || timeline.length === 0) {
        ganttChart.textContent =
            "Start a workflow to view task timeline.";
        return;
    }

    const totalDuration = Math.max(
        ...timeline.map(task =>
            task.start_offset + task.duration
        ),
        0.01
    );

    timeline.forEach(task => {

        const row = document.createElement("div");
        row.className = "gantt-row";

        const label = document.createElement("div");
        label.className = "gantt-label";
        label.textContent = task.task_id;

        const track = document.createElement("div");
        track.className = "gantt-track";

        const bar = document.createElement("div");
        bar.className = "gantt-bar";

        const status = (task.status || "").toLowerCase();

        if (status === "success") {
            bar.classList.add("gantt-success");
        } else if (status === "failed") {
            bar.classList.add("gantt-failed");
        } else if (status === "running") {
            bar.classList.add("gantt-running");
        } else {
            bar.classList.add("gantt-pending");
        }

        const left = Math.min(
            (task.start_offset / totalDuration) * 100,
            97
        );

        const width = Math.max(
            (task.duration / totalDuration) * 100,
            3
        );

        bar.style.left = `${left}%`;
        bar.style.width = `${Math.min(width, 100 - left)}%`;

        bar.title =
            `${task.task_id} | ${task.status} | ${task.duration.toFixed(4)} seconds`;

        track.appendChild(bar);

        const details = document.createElement("div");
        details.className = "gantt-details";

        details.textContent =
            `${task.status} | ${task.duration.toFixed(4)} seconds`;

        const timelineContainer = document.createElement("div");
        timelineContainer.appendChild(track);
        timelineContainer.appendChild(details);

        row.appendChild(label);
        row.appendChild(timelineContainer);

        ganttChart.appendChild(row);
    });
}


// ------------------------------------
// START WORKFLOW
// ------------------------------------

async function startWorkflow() {
    try {
        const response = await fetch(`${API}/workflows/run`, {
            method: "POST"
        });

        const data = await response.json();

        alert(data.message || data.detail);

        loadWorkflowStatus();

    } catch (error) {
        alert("Unable to start workflow.");
    }
}


// ------------------------------------
// PAUSE WORKFLOW
// ------------------------------------

async function pauseWorkflow() {
    try {
        const response = await fetch(`${API}/workflows/pause`, {
            method: "POST"
        });

        const data = await response.json();

        alert(data.message || data.detail);

        loadWorkflowStatus();

    } catch (error) {
        alert("Unable to pause workflow.");
    }
}


// ------------------------------------
// RESUME WORKFLOW
// ------------------------------------

async function resumeWorkflow() {
    try {
        const response = await fetch(`${API}/workflows/resume`, {
            method: "POST"
        });

        const data = await response.json();

        alert(data.message || data.detail);

        loadWorkflowStatus();

    } catch (error) {
        alert("Unable to resume workflow.");
    }
}


// ------------------------------------
// WORKFLOW HISTORY
// ------------------------------------

async function loadWorkflowHistory() {
    try {
        const response = await fetch(`${API}/workflows/history`);
        const data = await response.json();

        const historyDiv = document.getElementById("history");
        historyDiv.innerHTML = "";

        const records = data.workflow_history || [];

        if (records.length === 0) {
            historyDiv.textContent =
                "No workflow history available.";
            return;
        }

        records.slice(-5).reverse().forEach(record => {

            const item = document.createElement("p");

            item.textContent =
                `${record.workflow_name} | ${record.status}`;

            historyDiv.appendChild(item);
        });

    } catch (error) {
        document.getElementById("history").textContent =
            "Unable to load workflow history.";
    }
}
// ------------------------------------
// REAL-TIME WORKFLOW LOGS
// ------------------------------------

async function loadWorkflowLogs() {

    try {
        const response = await fetch(`${API}/workflows/logs`);
        const data = await response.json();

        const logsDiv = document.getElementById("workflowLogs");

        if (!logsDiv) {
            return;
        }

        logsDiv.innerHTML = "";

        const logs = data.logs || [];

        if (logs.length === 0) {
            logsDiv.textContent = "Waiting for workflow logs...";
            return;
        }

        logs.slice(-50).reverse().forEach(log => {

            const entry = document.createElement("div");
            entry.className = "log-entry";

            const eventClass = (log.event || "").toLowerCase();

            if (eventClass.includes("success")) {
                entry.classList.add("log-success");
            } else if (eventClass.includes("failed")) {
                entry.classList.add("log-failed");
            } else if (eventClass.includes("retry")) {
                entry.classList.add("log-retry");
            } else if (eventClass.includes("started")) {
                entry.classList.add("log-started");
            } else if (eventClass.includes("skipped")) {
                entry.classList.add("log-skipped");
            }

            const timestamp = new Date(log.timestamp).toLocaleTimeString();

            entry.textContent =
                `[${timestamp}] [${log.event}] ${log.message}`;

            logsDiv.appendChild(entry);
        });

    } catch (error) {
        console.error("Workflow logs error:", error);
    }
}

// ------------------------------------
// INITIAL LOAD AND AUTO REFRESH
// ------------------------------------

loadWorkflowStatus();
loadWorkflowHistory();
loadWorkflowLogs();

setInterval(loadWorkflowStatus, 2000);
setInterval(loadWorkflowHistory, 5000);
setInterval(loadWorkflowLogs, 2000);