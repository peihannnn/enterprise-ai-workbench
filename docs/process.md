## Exception types

| Exception | What it looks like | Example | Correct action |
|---|---|---|---|
| Quantity mismatch | Invoice charges for more items than were delivered | Ordered 100 chairs, received 80, invoiced for 100 | Pay for what was received; hold the rest until delivery is confirmed |
| Price mismatch | Price per item differs from the PO | PO says $50/chair, invoice says $55 | Within tolerance: approve. Above tolerance: hold and confirm the agreed price with the vendor |
| Duplicate invoice | Same invoice sent or entered twice | Invoice INV-1001 from Acme already paid last week | Reject the duplicate |
| Missing PO | Invoice doesn't reference any purchase order | Invoice for 10 shelves, no matching PO found | Hold and ask the requester to confirm the purchase; reject if no one did |
| Bank account change | Vendor's payment details differ from those on file | Acme's invoice lists a new bank account | Hold and always send to a human; verify using contact details already on file |
| Calculation error | Total doesn't equal quantity × price (+ tax) | 100 × $50 = $5,000, but invoice total says $5,500 | Hold and request a corrected invoice |

## Who decides

| Case | Handler | Why |
|---|---|---|
| Everything matches | Rules | Simple math, certain answer |
| Price difference within tolerance | Rules | Simple math, certain answer |
| Exact duplicate (same vendor + invoice number) | Rules | Database lookup, certain answer |
| Calculation error | Rules | Recompute total; hold and request corrected invoice |
| Suspected duplicate (similar, not identical) | Rules → AI → Human | Needs context to tell a real order from a duplicate |
| Quantity mismatch | Rules → AI → Human | Needs to read receipts and emails |
| Price mismatch above tolerance | Rules → AI → Human | Needs to find the agreed price in emails or contracts |
| Missing PO | Rules → AI → Human | Needs to search for related records and the requester |
| Bank account change | Rules → Human only | Fraud risk; AI only summarizes evidence and never recommends payment |

**Principles**
- Rules handle anything that can be calculated with certainty.
- The AI investigates and recommends; a human approves every AI recommendation.
- Cases are escalated to a human when the AI's confidence is low or the risk is high (bank changes, large amounts).

## Price tolerance

A price difference is accepted automatically only if it is **within 2% AND within $100**. If either limit is exceeded, the invoice is flagged as `price_mismatch`.

- Small differences are not worth investigating; checking a $0.20 difference costs more in staff time than the $0.20 itself.
- Price differences are checked in both directions (over- and undercharges), because any change from the agreed price may be unauthorized.