"""
P13 - Banking Policy Question Answering using RAG with Citations
================================================================
Streamlit chat UI (optional - the project also runs from main.py).

Run it:
    python -m pip install -r requirements.txt
    streamlit run app.py
"""

import os

import streamlit as st

from rag import BankingRAG

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(BASE_DIR)
POLICIES_DIR = os.path.join(REPO_DIR, "data", "policies")


@st.cache_resource
def load_rag():
    return BankingRAG(POLICIES_DIR)


st.set_page_config(page_title="Banking Policy Assistant - P13", page_icon="🏦")
st.title("🏦 Banking Policy Assistant")
st.caption("P13 - Question answering using RAG with citations. "
           "Answers come only from the policy documents, with sources shown.")

rag = load_rag()
st.info(f"Loaded {len(rag.chunks)} policy chunks. Try: "
        "'What is the minimum balance for a savings account?'")

question = st.chat_input("Ask a banking policy question...")
if question:
    with st.chat_message("user"):
        st.write(question)
    result = rag.answer(question)
    with st.chat_message("assistant"):
        st.write(result["answer"])
        if result["citations"]:
            with st.expander("Sources (citations)"):
                for cite in result["citations"]:
                    st.write(f"- {cite}")
