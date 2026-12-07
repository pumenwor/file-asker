# app/documents.py

from pathlib import Path

import pymupdf


class DocumentError(ValueError):
    """Raised when a document cannot be accepted or read."""


def extract_document(filename: str, data: bytes) -> dict:
    """
    Extract text from a UTF-8 text file or a text-based PDF.

    Returns a dictionary containing the file type and a list of pages.
    Text files have one entry with page_number set to None.
    """
    extension = Path(filename).suffix.lower()

    if extension == ".txt":
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as error:
            raise DocumentError(
                "The text file must use UTF-8 encoding."
            ) from error

        pages = [
            {
                "page_number": None,
                "text": text,
            }
        ]

    elif extension == ".pdf":
        # Check for a PDF signature before asking the parser to open it.
        # This is a basic check, not a complete file-security guarantee.
        if not data.startswith(b"%PDF-"):
            raise DocumentError("The file is not a readable PDF.")

        try:
            pages = []

            with pymupdf.open(stream=data, filetype="pdf") as document:
                if document.is_encrypted:
                    raise DocumentError(
                        "Password-protected PDFs are not supported."
                    )

                for page_index, page in enumerate(document):
                    pages.append(
                        {
                            "page_number": page_index + 1,
                            "text": page.get_text(),
                        }
                    )

        except DocumentError:
            raise
        except Exception as error:
            # Parser failures can occur for corrupt or unsupported PDFs.
            raise DocumentError(
                "The PDF could not be read. It may be corrupt or unsupported."
            ) from error

    else:
        raise DocumentError(
            "Unsupported file type. Please upload a .txt or .pdf file."
        )

    if not any(page["text"].strip() for page in pages):
        raise DocumentError(
            "The document contains no readable text. "
            "Scanned PDFs are not supported yet."
        )

    return {
        "file_type": extension,
        "pages": pages,
    }