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

  const question = questionInput.value.trim();
  const sources = document.querySelector("#sources");

  if (!question) {
    statusMessage.textContent = "Please enter a question.";
    return;
  }

  statusMessage.textContent = "Searching documents and preparing an answer...";
  answer.textContent = "";
  sources.replaceChildren();
  askButton.disabled = true;

  try {
    const response = await fetch("/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        question: question
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Could not answer the question.");
    }

    answer.textContent = data.answer;

    if (data.citations.length === 0) {
      const note = document.createElement("p");
      note.textContent = "No supporting passages were cited.";
      sources.appendChild(note);
    } else {
      for (const citation of data.citations) {
        const source = document.createElement("div");
        const heading = document.createElement("strong");
        const excerpt = document.createElement("p");

        const location = citation.page_number !== null
          ? `page ${citation.page_number}`
          : `chunk ${citation.chunk_number}`;

        heading.textContent = `${citation.document_name} — ${location}`;
        excerpt.textContent = citation.excerpt;

        source.appendChild(heading);
        source.appendChild(excerpt);
        sources.appendChild(source);
      }
    }

    statusMessage.textContent = "Response received. Check the sources.";
  } catch (error) {
    console.error("Question request failed:", error);
    statusMessage.textContent =
      error.message || "Could not answer the question. Please try again.";
  } finally {
    askButton.disabled = false;
  }
});

refreshDocuments();