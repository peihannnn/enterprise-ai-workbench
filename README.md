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
- [x] Day 1: Project setup
- [ ] Phase 1: Business process and data
- [ ] Phase 2: Rules engine
- [ ] Phase 3: AI agent
- [ ] Phase 4: Evals
- [ ] Phase 5: Review screen
- [ ] Phase 6: Demo and case study