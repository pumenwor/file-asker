const uploadForm = document.querySelector("#upload-form");
const questionForm = document.querySelector("#question-form");
const questionInput = document.querySelector("#question");
const statusMessage = document.querySelector("#status");
const answer = document.querySelector("#answer");
const askButton = questionForm.querySelector('button[type="submit"]');

uploadForm.addEventListener("submit", function (event) {
  event.preventDefault();

  statusMessage.textContent =
    "Document upload is not connected yet. It will be added later.";
});

questionForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  const message = questionInput.value.trim();

  if (!message) {
    statusMessage.textContent = "Please enter a question.";
    return;
  }

  statusMessage.textContent = "Sending your question...";
  answer.textContent = "";
  askButton.disabled = true;

  try {
    const response = await fetch("/echo", {
      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        message: message
      })
    });

    if (!response.ok) {
      throw new Error(`Server responded with status ${response.status}`);
    }

    const data = await response.json();

    answer.textContent = data.message;
    statusMessage.textContent = "Response received.";
  } catch (error) {
    console.error("Echo request failed:", error);

    statusMessage.textContent =
      "Could not get a response. Check that the server is running and try again.";
  } finally {
    askButton.disabled = false;
  }
});