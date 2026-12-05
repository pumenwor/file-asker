const uploadForm = document.querySelector("#upload-form");
const questionForm = document.querySelector("#question-form");
const questionInput = document.querySelector("#question");
const statusMessage = document.querySelector("#status");
const answer = document.querySelector("#answer");

uploadForm.addEventListener("submit", function (event) {
  event.preventDefault();

  statusMessage.textContent =
    "Document upload is not connected yet. It will be added later.";
});

questionForm.addEventListener("submit", function (event) {
  event.preventDefault();

  const question = questionInput.value.trim();

  if (!question) {
    statusMessage.textContent = "Please enter a question.";
    return;
  }

  statusMessage.textContent =
    "Question received. The backend connection comes next.";

  answer.textContent = "You asked: " + question;
});