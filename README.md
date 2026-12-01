# Banking Policy Question Answering using RAG with Citations

**Project P13 · Generative AI (25CS2207E) · II BTech, Tri Sem 5, Section 8 · KL University Hyderabad · A.Y. 2026–2027**

A question-answering assistant that answers banking policy questions **only from the policy documents given to it** — and proves every answer with a citation. If the answer is not in the documents, it says so instead of guessing.

> Why this matters: a general chatbot can invent banking rules (hallucination). In banking, a wrong rule about a minimum balance, KYC document or loan eligibility is a real problem. This system retrieves the exact policy text first, then answers from that text alone.

## Demo

```
Q: What is the minimum balance for a savings account?
A: The minimum balance for a savings account is Rs. 1,000 for metro and urban
   branches and Rs. 500 for semi-urban and rural branches. ...
Sources:
  - savings_account_policy.txt, Page 2, Section 2.1 — Minimum balance

Q: What is the hostel fee for first year students?
A: I don't have this information in the banking policy documents.
   Please ask about savings accounts, KYC, personal loans, credit cards
   or fixed deposits.
```

Full demo output: [`results/output.txt`](results/output.txt)

## How it works

1. **Load** — 5 sample policy documents (savings account, KYC, personal loan, credit card, fixed deposit) are split into **22 chunks**.
2. **Retrieve** — TF-IDF retrieval finds the most relevant chunks for each question (headings weighted 2×). No external API, no vector database — zero-install, runs offline.
3. **Answer** — extractive answers: the exact retrieved policy text, with a citation (document, page, section) for every answer.
4. **Refuse** — two guardrails refuse out-of-scope questions (e.g. hostel fees, cricket) instead of hallucinating.

## Verified results

Re-verified from a fresh unzip on **23 Nov 2026** (this machine, Python 3.12, standard library only):

| Check | Result |
|---|---|
| Automated tests (`python src/test_rag.py`) | **17 passed, 0 failed** |
| Policy chunks loaded | 22 chunks from 5 documents |
| Demo questions answered | 5 answered with citations |
| Out-of-scope questions refused | 2 / 2 (hostel fee, cricket) |

See [`results/verified-run-2026-11-23.txt`](results/verified-run-2026-11-23.txt) for the full run log.

## How to run

Python 3.10+ — the core project needs **no extra packages**.

```bash
python src/main.py --demo     # 6 demo questions (last one is refused on purpose)
python src/main.py            # interactive mode — ask your own questions
python src/test_rag.py        # tests — expected: 17 passed, 0 failed
```

Optional extras (only if you want them):

```bash
pip install -r src/requirements.txt   # streamlit + google-genai
streamlit run src/app.py              # chat UI
```

For Gemini-written answers, copy `src/.env.example` to `src/.env` and add your own `GEMINI_API_KEY`. Never commit a real key — `.env` is excluded by `.gitignore`. Without a key, answers stay extractive, so they cannot be invented.

## Tech

Python (standard library only for the core) · TF-IDF retrieval · RAG with citations · Streamlit (optional UI) · Gemini API (optional, for generative answers)

## Project structure

```
src/        rag.py, main.py, app.py, test_rag.py, requirements.txt, .env.example
docs/       synopsis
data/       5 sample policy documents (see data/DATA_SOURCE.md)
results/    demo output, test results, verified run log
reports/    project report
```

## Team

| Member | Roll No. |
|---|---|
| Mekonda Abhi Sai Sagar | 2520090173 |

> Team members, Team ID and supervisor are still to be filled in — they are placeholders in the teacher's repo format (`KLH-CSE-2026-2027-<TeamID>-BankingPolicyRAG`). Do not treat the placeholders as final.

## Status & next steps

- [x] Topic fixed: P13 (14 Nov 2026)
- [x] Working prototype + 17/17 tests, verified 23 Nov 2026
- [ ] Fill in team / Team ID / supervisor, then push to GitHub
- [ ] Next phase: neural embeddings + ChromaDB, official bank policy PDFs, larger evaluation set

## Licence

MIT — see [LICENSE](LICENSE).
