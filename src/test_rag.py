"""
Tests for P13 - Banking Policy RAG with Citations.
Run:  python test_rag.py
All tests run in offline mode (use_llm=False) - no API key needed.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag import BankingRAG  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
rag = BankingRAG(os.path.join(os.path.dirname(BASE_DIR), "data", "policies"))

passed = failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {detail}")


def ask(question):
    return rag.answer(question, use_llm=False)


print(f"Loaded {len(rag.chunks)} chunks")
check("at least 15 chunks loaded from the 5 policy documents", len(rag.chunks) >= 15,
      f"got {len(rag.chunks)}")

# 1. Savings - minimum balance, with correct document + page citation
r = ask("What is the minimum balance for a savings account?")
check("min balance: answered", not r["refused"])
check("min balance: Rs. 1,000 in answer", "1,000" in r["answer"])
check("min balance: cited from savings policy, Page 2",
      any("savings_account_policy" in c and "Page 2" in c for c in r["citations"]),
      str(r["citations"]))

# 2. Savings interest rate
r = ask("What is the interest rate on a savings account?")
check("savings interest: 3.0 percent in answer", "3.0 percent" in r["answer"])

# 3. KYC identity proof
r = ask("Which documents are accepted as identity proof for KYC?")
check("KYC identity: PAN in answer", "PAN" in r["answer"])
check("KYC identity: cited from kyc policy",
      any("kyc_policy" in c for c in r["citations"]), str(r["citations"]))

# 4. Personal loan eligibility
r = ask("What is the eligibility for a personal loan?")
check("loan eligibility: salary Rs. 25,000 in answer", "25,000" in r["answer"])
check("loan eligibility: cited from personal loan policy",
      any("personal_loan_policy" in c for c in r["citations"]), str(r["citations"]))

# 5. Credit card late payment fee
r = ask("What is the late payment fee for a credit card?")
check("credit card late fee: Rs. 500 in answer", "500" in r["answer"])
check("credit card late fee: cited from credit card policy",
      any("credit_card_policy" in c for c in r["citations"]), str(r["citations"]))

# 6. Credit card minimum amount due
r = ask("What is the minimum amount due on a credit card bill?")
check("credit card minimum due: 5 percent in answer", "5 percent" in r["answer"])

# 7. Fixed deposit premature withdrawal penalty
r = ask("What is the penalty for premature withdrawal of a fixed deposit?")
check("FD premature: penalty of 1 percent in answer", "penalty of 1 percent" in r["answer"])
check("FD premature: cited from fixed deposit policy",
      any("fixed_deposit_policy" in c for c in r["citations"]), str(r["citations"]))

# 8. Senior citizen FD benefit
r = ask("Do senior citizens get extra interest on a fixed deposit?")
check("FD senior citizen: 0.50 percent in answer", "0.50 percent" in r["answer"])

# 9 + 10. Out-of-scope questions MUST be refused (anti-hallucination rule)
r = ask("What is the hostel fee for first year students?")
check("out-of-scope (hostel fee): refused", r["refused"] and not r["citations"])

r = ask("Who won the cricket match yesterday?")
check("out-of-scope (cricket): refused", r["refused"] and not r["citations"])

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
