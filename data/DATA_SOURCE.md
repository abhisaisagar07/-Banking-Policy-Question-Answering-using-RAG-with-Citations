# Data Source

The system answers questions from the policy documents in `data/policies/`:

| File | Document |
|---|---|
| `savings_account_policy.txt` | Savings account rules (minimum balance, interest, ATM/debit card) |
| `kyc_policy.txt` | KYC rules (identity/address proof, re-KYC) |
| `personal_loan_policy.txt` | Personal loan eligibility, rates, tenure, charges |
| `credit_card_policy.txt` | Credit card eligibility, billing, late fee, cash advance |
| `fixed_deposit_policy.txt` | Fixed deposit opening, rates, premature withdrawal, nomination |

**Nature of the data:** these are *sample* policy documents written by the
team for this academic project, in the format of typical bank policy
documents (numbered sections with page markers, so citations can carry a
document name, page and section). They are **not** the official policy of
any real bank, and they contain no customer or confidential data.

**Planned upgrade:** replace/augment these with official, publicly available
bank policy PDFs — the loader in `src/rag.py` already reads PDFs when the
optional `pypdf` package is installed.
