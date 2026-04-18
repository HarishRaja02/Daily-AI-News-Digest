const runButton = document.getElementById("runButton");
const statusBox = document.getElementById("statusBox");
const statusText = document.getElementById("statusText");
const subscriberForm = document.getElementById("subscriberForm");
const emailInput = document.getElementById("emailInput");
const subscriberList = document.getElementById("subscriberList");

function setStatus(type, message) {
  statusBox.className = `status-box ${type}`;
  statusText.textContent = message;
}

function renderSubscribers(subscribers) {
  if (!subscribers.length) {
    subscriberList.innerHTML = '<p class="empty-state">No subscriber emails added yet.</p>';
    return;
  }

  subscriberList.innerHTML = subscribers
    .map(
      (email) => `
        <div class="subscriber-pill">
          <span>${email}</span>
          <button type="button" class="remove-button" data-email="${email}">Remove</button>
        </div>
      `
    )
    .join("");
}

async function loadSubscribers() {
  try {
    const response = await fetch("/subscribers");
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not load subscribers.");
    }

    renderSubscribers(data.subscribers || []);
  } catch (error) {
    setStatus("error", error.message);
  }
}

async function addSubscriber(event) {
  event.preventDefault();

  const email = emailInput.value.trim();
  if (!email) {
    return;
  }

  try {
    const response = await fetch("/subscribers", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ email }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not add subscriber.");
    }

    renderSubscribers(data.subscribers || []);
    emailInput.value = "";
    setStatus("success", "Subscriber added successfully.");
  } catch (error) {
    setStatus("error", error.message);
  }
}

async function removeSubscriber(email) {
  try {
    const response = await fetch(`/subscribers/${encodeURIComponent(email)}`, {
      method: "DELETE",
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Could not remove subscriber.");
    }

    renderSubscribers(data.subscribers || []);
    setStatus("success", "Subscriber removed successfully.");
  } catch (error) {
    setStatus("error", error.message);
  }
}

async function runPipeline() {
  runButton.disabled = true;
  setStatus("loading", "Fetching AI news, generating summaries, and sending email...");

  try {
    const response = await fetch("/run", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Something went wrong while running the pipeline.");
    }

    setStatus(
      "success",
      `${data.details.email_status}. Articles: ${data.details.articles_found}, Summaries: ${data.details.summaries_created}.`
    );
  } catch (error) {
    setStatus("error", error.message);
  } finally {
    runButton.disabled = false;
  }
}

subscriberForm.addEventListener("submit", addSubscriber);
subscriberList.addEventListener("click", (event) => {
  const email = event.target.dataset.email;
  if (email) {
    removeSubscriber(email);
  }
});
runButton.addEventListener("click", runPipeline);
loadSubscribers();
