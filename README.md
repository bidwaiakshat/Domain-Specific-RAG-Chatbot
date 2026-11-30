# Domain-Specific RAG Chatbot for PDF Question Answering

A chatbot that answers questions from uploaded PDF documents. It finds the most
relevant parts of the documents, sends only those parts to a language model, and
shows the source file and page number with every answer. If the answer is not in
the documents, it says so instead of making something up.

## How it works (RAG workflow)

![Workflow](workflow_diagram.png)

1. Upload one or more PDF files
2. Extract the text of each page (file name and page number are kept)
3. Split the text into small overlapping chunks (800 characters, 120 overlap)
4. Convert each chunk into an embedding with `all-MiniLM-L6-v2`
5. Store the embeddings in a FAISS index
6. The user asks a question, which is converted into an embedding too
7. The 4 most similar chunks are retrieved (cosine similarity)
8. The chunks and the question are sent to the LLM (Groq, `openai/gpt-oss-20b`)
9. The answer is shown with the source document and page

## Features

- Upload one or many PDFs (file type and size are checked, max 20 MB each)
- Answers only from the documents, with the source file and page number
- Clear message when the answer is not found
- Saved index is reused when the app restarts
- Clear Chat and Remove Documents buttons
- Reminder to verify important information

## Project structure

```
domain_rag_chatbot/
|-- app.py                 Streamlit screen (upload, chat, buttons)
|-- rag_pipeline.py        Connects all steps and calls the LLM
|-- document_loader.py     Reads PDFs and splits them into chunks
|-- vector_store.py        Embeddings and FAISS (build, search, save, load)
|-- prompt.py              The prompt sent to the LLM
|-- requirements.txt       Python libraries
|-- .env.                  Example of the .env file
|-- workflow_diagram.png   Workflow diagram
|-- documents/
|   |-- sample.pdf         Sample document (a fictional college handbook)
|-- vector_store/
|   |-- saved_index/       Saved FAISS index (created automatically)
|-- tests/
    |-- test_questions.csv Test sheet
```

## Setup

1. Install Python 3.10 to 3.12
2. Open a terminal in the project folder and create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)
   source venv/bin/activate       (Mac/Linux)
   ```
3. Install the libraries (the first install takes a few minutes):
   ```
   pip install -r requirements.txt
   ```
4. Get a free API key from https://console.groq.com
5. Create a file named `.env` in the project folder with this line:
   ```
   GROQ_API_KEY=your_key_here
   ```
6. Run the app:
   ```
   streamlit run app.py
   ```
   The first run is slow because the embedding model is downloaded once.

## How to use

1. Upload one or more PDFs in the sidebar (try `documents/sample.pdf`)
2. Click **Process Documents** and wait for the success message
3. Type a question in the chat box
4. Read the answer and the sources shown under it
5. Use **Clear Chat** to start a new conversation or **Remove Documents** to start over

## Testing

`tests/test_questions.csv` has 18 questions for `documents/sample.pdf`:
14 that can be answered and 4 that are not in the document.
Ask each question in the app, then fill in the "Retrieved Source" and
"Correct?" columns. Check that:
- the answer matches the expected page
- questions that are not in the document get the "could not find" message

## Settings you can change

| Setting | File | Default |
|---|---|---|
| Chunk size and overlap | `document_loader.py` | 800 and 120 |
| Number of chunks retrieved | `vector_store.py` (`k`) | 4 |
| Minimum similarity score | `rag_pipeline.py` (`MIN_SCORE`) | 0.25 |
| LLM model | `rag_pipeline.py` (`MODEL`) | `openai/gpt-oss-20b` |
| Max file size | `document_loader.py` (`MAX_MB`) | 20 |

If Groq says a model does not exist, change `MODEL` to another model listed at
https://console.groq.com/docs/models

## Limitations

- Scanned PDFs (images only) are not supported because there is no OCR
- The chatbot can still give wrong answers. Always verify important
  information in the original document
- The free Groq plan has rate limits, so too many questions in a short time
  can give a temporary error

## Security notes

- The API key is stored in `.env`, which is listed in `.gitignore`. Never upload it
- The prompt tells the model to ignore instructions written inside documents
- Only PDF files up to 20 MB are accepted
