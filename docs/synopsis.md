# Gen-AI Project — Synopsis

**Course:** Generative AI (25CS2207E) — II BTech, Tri Sem 5, Section 8
**Department:** Computer Science and Engineering, Koneru Lakshmaiah Education Foundation
**Academic Year:** 2026–2027

**Project No:** P13
**Domain:** Finance
**Project Title:** Banking Policy Question Answering using RAG with Citations

**Name:** [Your Name]
**Roll No:** [Your Roll No]
**Team Members:** [Names / Roll Nos, if a team project]

---

## Abstract

Bank customers and staff frequently need exact answers from banking policy
documents — savings account rules, KYC requirements, loan eligibility, credit
card charges and fixed deposit terms. A general-purpose chatbot can invent
incorrect rules (hallucination), which is risky in banking. This project builds
a question-answering assistant that answers only from the policy documents
given to it, using Retrieval-Augmented Generation (RAG). Every answer is shown
together with a citation — the source document name and page number — so the
user can verify it. If the answer is not present in the documents, the system
clearly states that the information is not available instead of guessing.

## Objectives

1. Collect and prepare banking policy documents (savings account, KYC, loans,
   credit cards, fixed deposits) in PDF form.
2. Split the documents into indexed chunks and store their embeddings in a
   vector database.
3. Retrieve the most relevant chunks for a user question using semantic search.
4. Generate an answer with a Large Language Model using only the retrieved
   context.
5. Display a citation (document name + page) with every answer.
6. Refuse questions whose answers are not in the documents, to avoid
   hallucination.
7. Evaluate the system on a set of test questions for answer accuracy and
   citation correctness.

## Methodology (RAG Pipeline)

1. **Document loading** — read policy PDFs (PyPDF).
2. **Chunking** — split text into small overlapping chunks, keeping the source
   document name and page number with each chunk.
3. **Embedding** — convert each chunk into a vector using an embedding model.
4. **Storage** — store vectors in ChromaDB (vector database).
5. **Retrieval** — convert the user question into a vector and fetch the top
   3–4 most similar chunks.
6. **Generation** — pass the question and retrieved chunks to the Gemini LLM
   with a strict instruction to answer only from the given context and to cite
   the source.
7. **Interface** — a simple Streamlit chat interface showing the question, the
   answer, and its citations.

## Tools and Technologies

- Python
- LangChain (RAG pipeline)
- ChromaDB (vector database)
- Gemini (Large Language Model)
- PyPDF (PDF reading)
- Streamlit (user interface)

All tools are free / open-source; no GPU or model training is required.

## Expected Output

- A working banking policy chatbot that answers questions from the loaded
  policy documents.
- Every answer displayed with its source citation (document + page).
- Safe refusal for out-of-scope questions.
- An evaluation table of test questions showing answer and citation accuracy.

## Applications

- Bank customer helpdesks and branch staff support
- The same RAG-with-citations design can be reused for any organisation whose
  answers must be traceable to official documents (insurance, government
  schemes, company HR policies).
