const runButton = document.getElementById("runButton");
const statusBox = document.getElementById("status");

function updateStatus(message, statusType = "") {
  statusBox.textContent = message;
  statusBox.className = `status ${statusType}`.trim();
}

async function sendDailyNews() {
  updateStatus("Sending request...", "");
  runButton.disabled = true;

  try {
    const response = await fetch("/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });

    const result = await response.json();
    if (response.ok && result.status === "success") {
      updateStatus("Email sent successfully.", "success");
    } else {
      updateStatus(`Error: ${result.message || "Unexpected response."}", "error");
    }
  } catch (error) {
    updateStatus(`Error: ${error.message}", "error");
  } finally {
    runButton.disabled = false;
  }
}

runButton.addEventListener("click", sendDailyNews);
