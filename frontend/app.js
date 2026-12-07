const uploadStatus = document.querySelector("#upload-status");
const uploadForm = document.querySelector("#upload-form");
const questionForm = document.querySelector("#question-form");
const questionInput = document.querySelector("#question");
const statusMessage = document.querySelector("#status");
const answer = document.querySelector("#answer");
const askButton = questionForm.querySelector('button[type="submit"]');

async function refreshDocuments() {
  const documentList = document.querySelector("#document-list");

  try {
    const response = await fetch("/documents");

    if (!response.ok) {
      throw new Error("Could not load documents.");
    }

    const data = await response.json();

    // Remove the existing list items safely.
    documentList.replaceChildren();

    if (data.documents.length === 0) {
      const emptyItem = document.createElement("li");
      emptyItem.textContent = "No documents uploaded yet.";
      documentList.appendChild(emptyItem);
      return;
    }

    for (const documentItem of data.documents) {
      const listItem = document.createElement("li");
      const name = document.createElement("span");
      const deleteButton = document.createElement("button");

      name.textContent = `${documentItem.filename} (${documentItem.status})`;

      deleteButton.type = "button";
      deleteButton.textContent = "Delete";
      deleteButton.setAttribute(
        "aria-label",
        `Delete ${documentItem.filename}`
      );

      deleteButton.addEventListener("click", async function () {
        const confirmed = window.confirm(
          `Delete "${documentItem.filename}" and its chunks?`
        );

        if (!confirmed) {
          return;
        }

        deleteButton.disabled = true;

        try {
          const deleteResponse = await fetch(
            `/documents/${encodeURIComponent(documentItem.id)}`,
            {
              method: "DELETE"
            }
          );

          const result = await deleteResponse.json();

          if (!deleteResponse.ok) {
            throw new Error(result.detail || "Could not delete document.");
          }

          await refreshDocuments();
        } catch (error) {
          console.error("Delete failed:", error);
          window.alert("Could not delete the document. Please try again.");
          deleteButton.disabled = false;
        }
      });

      listItem.appendChild(name);
      listItem.appendChild(document.createTextNode(" "));
      listItem.appendChild(deleteButton);
      documentList.appendChild(listItem);
    }
  } catch (error) {
    console.error("Document list failed:", error);

    documentList.replaceChildren();

    const errorItem = document.createElement("li");
    errorItem.textContent = "Could not load the document list.";
    documentList.appendChild(errorItem);
  }
}

uploadForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  const fileInput = document.querySelector("#document-file");
  const selectedFile = fileInput.files[0];

  if (!selectedFile) {
    uploadStatus.textContent = "Please choose a document first.";
    return;
  }

  const formData = new FormData();
  formData.append("file", selectedFile);

  uploadStatus.textContent = "Processing your document...";

  try {
    const response = await fetch("/documents", {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "The upload could not be processed.");
    }

    uploadStatus.textContent = data.message;
    await refreshDocuments();

    console.log("Document processing result:", data);
  } catch (error) {
    console.error("Document processing failed:", error);

    uploadStatus.textContent =
      error.message || "Could not process the document. Please try again.";
  }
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

refreshDocuments();