"""
P13 - Banking Policy Question Answering using RAG with Citations
================================================================
Core RAG engine, written with the Python standard library only, so the
project runs anywhere with NO installation for the basic (offline) mode.

Pipeline (the same steps a LangChain + ChromaDB stack performs):
    1. LOAD      - read the policy documents from data/policies/
    2. CHUNK     - split each document into chunks (one chunk = one
                   numbered Section, keeping its page number)
    3. EMBED     - represent each chunk as a TF-IDF vector
                   (a simple, explainable form of embedding)
    4. RETRIEVE  - for a question, find the chunks whose vectors are
                   closest to the question vector (cosine similarity)
    5. GENERATE  - build the answer ONLY from the retrieved chunks:
                     * offline mode  -> extractive answer (default)
                     * Gemini mode   -> LLM rewrites it, if a
                       GEMINI_API_KEY is present in .env
    6. CITE      - every answer carries its sources:
                   (document, Page N, Section X.Y)
    7. REFUSE    - if nothing relevant is retrieved, say so instead
                   of guessing (this is the anti-hallucination rule).
"""

import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

# ----------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "what", "which", "who",
    "whom", "when", "where", "why", "how", "do", "does", "did", "can",
    "could", "should", "would", "i", "me", "my", "we", "our", "you",
    "your", "it", "its", "of", "for", "to", "in", "on", "at", "by",
    "with", "from", "and", "or", "if", "then", "than", "per", "any",
    "be", "am", "as", "that", "this",
}


def tokenize(text):
    """Lower-case word tokens with stop-words removed."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS]


# ----------------------------------------------------------------------
# 1 + 2. Load and chunk the policy documents
# ----------------------------------------------------------------------

@dataclass
class Chunk:
    document: str          # e.g. "savings_account_policy.txt"
    page: int              # page number inside the document
    section: str           # e.g. "2.1"
    heading: str           # e.g. "Minimum balance for a savings account"
    text: str              # the chunk text itself
    tokens: list = field(default_factory=list)

    @property
    def citation(self):
        return f"{self.document}, Page {self.page}, Section {self.section} - {self.heading}"


PAGE_MARKER = re.compile(r"^---\s*Page\s+(\d+)\s*---\s*$", re.MULTILINE)
SECTION_MARKER = re.compile(r"^Section\s+([0-9]+(?:\.[0-9]+)*)\s*-\s*(.+)$", re.MULTILINE)


def _chunks_from_text(document, raw_text):
    """Split one document's text into section-sized chunks, page-aware."""
    chunks = []
    # Split the document into (page_number, page_text) parts.
    parts = PAGE_MARKER.split(raw_text)
    # parts = [before_first_marker, page_no, page_text, page_no, page_text, ...]
    pages = []
    if len(parts) == 1:
        pages.append((1, parts[0]))
    else:
        for i in range(1, len(parts), 2):
            pages.append((int(parts[i]), parts[i + 1]))

    for page_no, page_text in pages:
        matches = list(SECTION_MARKER.finditer(page_text))
        for j, m in enumerate(matches):
            start = m.end()
            end = matches[j + 1].start() if j + 1 < len(matches) else len(page_text)
            body = " ".join(page_text[start:end].split())
            if not body:
                continue
            chunk = Chunk(
                document=document,
                page=page_no,
                section=m.group(1),
                heading=m.group(2).strip(),
                text=body,
            )
            # The heading is counted twice: a question usually matches the
            # heading of the section that answers it ("eligibility...",
            # "minimum balance..."), so headings get extra weight.
            chunk.tokens = tokenize(chunk.heading + " " + chunk.heading + " " + chunk.text)
            chunks.append(chunk)
    return chunks


def _read_pdf(path):
    """Optional PDF support: used only if pypdf happens to be installed."""
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader
        except ImportError:
            return None
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        pages.append(f"\n--- Page {i} ---\n" + (page.extract_text() or ""))
    return "\n".join(pages)


def load_chunks(policies_dir):
    """Load every policy document in the folder and return all chunks."""
    chunks = []
    for name in sorted(os.listdir(policies_dir)):
        path = os.path.join(policies_dir, name)
        if name.lower().endswith((".txt", ".md")):
            with open(path, encoding="utf-8") as f:
                chunks.extend(_chunks_from_text(name, f.read()))
        elif name.lower().endswith(".pdf"):
            text = _read_pdf(path)
            if text:
                chunks.extend(_chunks_from_text(name, text))
    return chunks


# ----------------------------------------------------------------------
# 3 + 4. TF-IDF "embedding" and retrieval
# ----------------------------------------------------------------------

class TfidfIndex:
    """A tiny vector store: TF-IDF vectors + cosine similarity search."""

    def __init__(self, chunks):
        self.chunks = chunks
        n = len(chunks)
        df = Counter()
        for ch in chunks:
            df.update(set(ch.tokens))
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1.0 for t, c in df.items()}
        self.vectors = [self._vectorize(ch.tokens) for ch in chunks]

    def _vectorize(self, tokens):
        counts = Counter(tokens)
        vec = {}
        for term, c in counts.items():
            if term in self.idf:
                vec[term] = c * self.idf[term]
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, question, top_k=3):
        """Return [(score, chunk), ...] best first."""
        qvec = self._vectorize(tokenize(question))
        scored = []
        for idx, vec in enumerate(self.vectors):
            score = sum(qvec.get(t, 0.0) * v for t, v in vec.items())
            scored.append((score, self.chunks[idx]))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return scored[:top_k]


# ----------------------------------------------------------------------
# 5 + 6 + 7. Answer generation, citations and refusal
# ----------------------------------------------------------------------

REFUSAL = (
    "I don't have this information in the banking policy documents. "
    "Please ask about savings accounts, KYC, personal loans, credit cards "
    "or fixed deposits."
)

# If the best chunk scores below this, the documents do not contain the
# answer, so the system must refuse instead of hallucinating one.
SCORE_THRESHOLD = 0.08

# Second guardrail: at least half of the question's content words must
# actually appear in the best chunk. A question about a topic that is not
# in the documents (fees for a hostel, a cricket score) may share one or
# two common words like "fee" with a chunk and still score > 0 - the
# coverage check catches that case and forces a refusal.
COVERAGE_THRESHOLD = 0.5


def load_env_file():
    """Read a simple .env file (KEY=value lines) without any dependency."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip())


class BankingRAG:
    def __init__(self, policies_dir):
        self.chunks = load_chunks(policies_dir)
        if not self.chunks:
            raise RuntimeError(f"No policy chunks found in {policies_dir}")
        self.index = TfidfIndex(self.chunks)

    # -- optional LLM rewriting -------------------------------------
    def _gemini_answer(self, question, hits):
        """Ask Gemini to phrase the answer, using ONLY the retrieved text.

        Returns None (caller falls back to extractive mode) when no API
        key is configured or the call fails for any reason.
        """
        load_env_file()
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            return None
        try:
            from google import genai
        except ImportError:
            return None
        context = "\n\n".join(
            f"[{i + 1}] ({chunk.citation})\n{chunk.text}"
            for i, (score, chunk) in enumerate(hits)
        )
        prompt = (
            "You are a banking policy assistant. Answer the question using "
            "ONLY the context below. Keep the answer short and in simple "
            "words. Do not add any fact that is not in the context. At the "
            "end, list the sources you used exactly as given in brackets.\n\n"
            f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        )
        try:
            client = genai.Client(api_key=api_key)
            model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
            response = client.models.generate_content(model=model, contents=prompt)
            text = (response.text or "").strip()
            return text or None
        except Exception:
            return None

    # -- main entry point -------------------------------------------
    def answer(self, question, top_k=3, use_llm=True):
        """Answer one question.

        Returns a dict: answer, citations (list of str), refused (bool),
        hits (list of (score, Chunk)) for display/testing.
        """
        hits = self.index.search(question, top_k=top_k)
        best_score = hits[0][0] if hits else 0.0

        q_tokens = set(tokenize(question))
        coverage = 0.0
        if hits and q_tokens:
            top_chunk_terms = set(hits[0][1].tokens)
            coverage = len(q_tokens & top_chunk_terms) / len(q_tokens)

        if best_score < SCORE_THRESHOLD or coverage < COVERAGE_THRESHOLD:
            return {"answer": REFUSAL, "citations": [], "refused": True, "hits": hits}

        # Keep the best chunk, plus any other chunk that is nearly as
        # relevant (at least 75% of the best score).
        used = [h for h in hits if h[0] >= 0.75 * best_score]
        citations = [chunk.citation for score, chunk in used]

        llm_text = self._gemini_answer(question, used) if use_llm else None
        if llm_text:
            answer_text = llm_text
        else:
            # Extractive mode: the answer IS the retrieved policy text,
            # so it can never contain a fact that is not in the documents.
            answer_text = " ".join(chunk.text for score, chunk in used)

        return {
            "answer": answer_text,
            "citations": citations,
            "refused": False,
            "hits": hits,
        }
