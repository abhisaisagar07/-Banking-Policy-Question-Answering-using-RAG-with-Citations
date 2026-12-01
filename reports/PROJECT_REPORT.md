# Project Report — P13

**Project No:** P13 · **Domain:** Finance
**Title:** Banking Policy Question Answering using RAG with Citations
**Course:** Generative AI (25CS2207E), II BTech Tri Sem 5 Section 8

**Name:** [Your Name] · **Roll No:** [Your Roll No]

---

## Abstract

Bank customers and staff need exact answers from banking policy documents —
savings account rules, KYC requirements, loan eligibility, credit card charges
and fixed deposit terms. A general-purpose chatbot can invent incorrect rules
(hallucination), which is risky in banking. This project builds a question-
answering assistant that answers only from the policy documents given to it,
using Retrieval-Augmented Generation (RAG). Every answer is displayed with a
citation — source document, page and section — so it can be verified. Questions
whose answers are not in the documents are refused instead of guessed.

## 1. Introduction

- Problem: policy information is locked inside long documents; staff and
  customers waste time searching, and plain LLMs hallucinate banking rules.
- Solution: RAG — retrieve the relevant policy text first, then generate the
  answer strictly from that text, with citations.

## 2. Objectives

1. Prepare banking policy documents in a machine-readable form.
2. Chunk and index them in a vector store.
3. Retrieve the most relevant chunks for a question by semantic/keyword
   similarity.
4. Generate answers only from retrieved context, with citations.
5. Refuse out-of-scope questions (anti-hallucination guardrails).
6. Evaluate answer and citation correctness on test questions.

## 3. Methodology

Documents → **chunking** (one chunk = one numbered section, page number kept)
→ **TF-IDF vectorisation** (a simple, explainable embedding) → **cosine
similarity retrieval** (top chunks) → **answer generation** (extractive by
default; optionally rewritten by the Gemini LLM using only the retrieved
context) → **citation display** → **refusal** if the similarity score is too
low or less than half of the question's content words occur in the best chunk.

Tools: Python (standard library for the core), Streamlit (optional UI),
Gemini (optional generation), PyPDF-compatible document format.

## 4. Implementation

- `rag.py` — loader, chunker, TF-IDF index, retriever, answer builder with
  citations and both refusal guardrails. Section headings are weighted twice.
- `main.py` — CLI with demo mode, single-question mode and interactive mode.
- `app.py` — Streamlit chat UI showing answers with an expandable Sources box.
- Data: 5 sample policy documents (savings account, KYC, personal loan,
  credit card, fixed deposit) producing 22 chunks.

## 5. Results

Automated test suite (`test_rag.py`): **17 passed, 0 failed**, covering:

- Correct facts: minimum balance Rs. 1,000 (metro), savings interest
  3.0% p.a., loan eligibility salary Rs. 25,000, credit-card late fee
  Rs. 500, minimum due 5%, FD premature-withdrawal penalty 1%, senior-citizen
  FD benefit +0.50%.
- Correct citations: document, page and section verified for each answer.
- Refusals: "hostel fee" and "cricket match" questions correctly refused with
  no citation.

A full demo run is captured in `output.txt`.

## 6. Limitations

- TF-IDF retrieval matches words, not deep meaning; unusual phrasing can be
  missed or refused.
- Only the 5 loaded sample policies can be answered.
- Extractive answers quote policy wording rather than rephrasing it (the
  optional Gemini mode rephrases, still restricted to the retrieved context).

## 7. Future scope

- Replace TF-IDF with neural embeddings (e.g. Gemini embeddings) and
  ChromaDB for true semantic search — only the index class changes.
- Load official bank/RBI PDFs; add Hindi/Telugu questions.
- Add an evaluation dashboard (answer accuracy, citation accuracy over time).

## 8. Conclusion

RAG with citations turns an LLM from a confident guesser into a verifiable
assistant — the right pattern wherever answers must be traceable to official
documents, as in banking.

## Viva quick answers

- **RAG?** Retrieve relevant documents first, then generate from them.
- **Embedding?** Text as numbers, so meaning/keywords can be searched.
- **Chunking?** Splitting documents into small pieces so retrieval finds the
  exact part; here, one chunk per numbered section.
- **Why citations?** Verification and trust; exposes wrong answers.
- **How do you stop hallucination?** Answer only from retrieved context +
  refusal guardrails (score threshold and word-coverage check).
- **RAG vs fine-tuning?** RAG adds knowledge at question time and updates by
  replacing documents; fine-tuning retrains the model — costly and stale.
