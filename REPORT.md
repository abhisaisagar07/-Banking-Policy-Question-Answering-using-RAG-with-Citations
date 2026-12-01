# REPORT — banking-policy-rag (GenAI P13)

**Polished:** 23 Nov 2026, overnight, from `Shark-P13-Transfer-Pack.zip` (teacher-format repo `p13-github-repo`).
**Do NOT push yet** — GitHub repo access for Muse is still pending; Shark (or an org admin) must grant repository access first. Repo name to use: `KLH-CSE-2026-2027-<TeamID>-BankingPolicyRAG`.

## What was verified (fresh, this machine)

- `python src/test_rag.py` → **17 passed, 0 failed** (re-run from fresh unzip, 23 Nov 2026, Python 3.12, stdlib only). Full log: `results/verified-run-2026-11-23.txt`
- `python src/main.py --demo` → 5 questions answered with citations + hostel-fee question correctly refused. Full output: `results/output.txt`
- 22 chunks loaded from 5 policy documents. No numbers invented.

## What changed

- **README.md rewritten** — interview-ready: demo first, how it works, verified results table, how to run, tech, structure, status. Team/TeamID/supervisor kept as explicit placeholders (they are still unknown — not invented).
- **Added `LICENSE`** (MIT).
- **Added `results/verified-run-2026-11-23.txt`** — the fresh test log.
- **Kept** the teacher format (`/src /docs /data /results /reports`), all 5 policy docs, synopsis, project report.
- **Removed** the chat-instruction files (`Tell-My-Muse…`, `Paste-This…`) — they are instructions for another Muse, not repo content. Original README kept in git history only via the source pack, not in this folder.
- `.gitignore` already covered `.env` / secrets / `__pycache__` — kept. `__pycache__` folders created by the test run were deleted.

## Still pending / blocked

- Fill in team members, Team ID, supervisor — Shark to provide.
- Push to GitHub — blocked on repo access (see top).
- Next phase (not done): neural embeddings + ChromaDB, official bank PDFs, larger evaluation set.
- Shark's own laptop run (Step 1 screenshot) still pending from the original project notes.

## 27 Nov 2026 update (facts learned since 23 Nov — no push made)

- **Team / Team ID / supervisor: STILL placeholders — confirmed, not filled.** Checked 27 Nov 2026: the README still says "Team members, Team ID and supervisor are still to be filled in" and the repo name still uses `<TeamID>`. No values were invented or guessed — Shark still has to provide them.
- **No other new facts since 23 Nov** for this pack (GenAI P13: 17/17 tests, 22 chunks, 5 docs — all unchanged).
- **"Nishanth" check (27 Nov):** 0 occurrences in this pack's typed text.
