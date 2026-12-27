# Enterprise AI Workbench

An AI-assisted workflow for handling vendor invoice exceptions, with rules, an AI agent, evaluations, and human approval.

## The problem
Before paying an invoice, an accounts payable (AP) team checks that the quantity and amount match the purchase order (what was ordered) and the goods receipt (what actually arrived). This is called three-way matching.

When the documents don't match, it becomes an exception. Someone has to trace it back by hand: re-check the original documents, email the vendor and colleagues, and decide whether to pay, pay part, or hold the invoice.

This takes a lot of time, and rushed decisions lead to costly mistakes: overpaying, paying the same invoice twice, or paying a fraudster who changed a vendor's bank details. Meanwhile, delayed exceptions mean vendors get paid late.

## Who uses it
- **AP Clerk:** Needs to quickly understand why an invoice is flagged and what to do, without searching through emails and records by hand.
- **AP Manager:** Needs to see which types of exceptions happen most, why they happen, and how much they slow the team down.
- **Auditor:** Needs exact numbers and a complete log of every decision: what was decided, by whom, when, and based on what evidence.

## How it works
Invoice → Rules engine → AI agent (exceptions only) → Guardrails → Human review → Audit log

## Status
## Results so far

The rules engine matches the expected route on **100 out of 100 synthetic invoices**.

| Route | Invoices | Who finishes it |
|---|---:|---|
| auto_approve | 30 | Rules |
| rules_hold | 25 | Rules (payment stopped) |
| ai_review | 30 | AI agent (not built yet) |
| human_only | 15 | A person |

The rules engine can independently determine the processing route for 55% of these synthetic invoices.

I chose the mix of cases, so these shares are not a real-world automation rate.

## Why not send everything to AI?

Some invoices are correct, and some errors can be detected using deterministic rules without AI reasoning. Using rules for straightforward cases reduces unnecessary AI costs and makes decisions easier to verify. AI agents can handle cases that require further investigation, while high-risk cases, such as bank account changes, should be reviewed by a human.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sqlite3 workbench.db < db/schema.sql
sqlite3 workbench.db < db/seed.sql
python -m pytest
python -m src.evaluate_cases
```

## Status

- [x] Business process and data
- [x] Rules engine, tests and 100-case evaluation
- [ ] AI agent and guardrails
- [ ] Agent evaluation
- [ ] Audit log and API
- [ ] Review screens
- [ ] Deployment and case study