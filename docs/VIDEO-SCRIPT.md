# 3-minute walkthrough script (draft)

Total: about 2 minutes 50 seconds. Screen recording with voice over.

0:00 to 0:20 - The problem, on screen
Show the folder of 59 documents. "This is one quarter of receivables. Invoices, purchase orders,
delivery notes, remittance advices and customer emails. Six kinds of document that disagree with
each other."

0:20 to 0:50 - Run it
Show the command and the batches running. "The swarm reads every document once and writes down
what it learned with the source attached. Six batches, because it is cheap and it restarts clean."

0:50 to 1:30 - The reconciliation, the interesting part
Open the brief. Point at INV-2026-0106. "Invoice says 25 pulleys. Delivery note says 20 arrived.
The tool finds the gap, prices it at 5,251 with GST, and puts it in the disputed column instead
of chasing money that was never owed."

1:30 to 2:00 - The refusal
Point at INV-2026-0109. "This customer emailed that they paid in full in September. There is no
remittance advice and no bank record in the file. The tool will not mark it paid. It flags an
unverified claim and tells you to check the bank. That single behaviour is why I would use this."

2:00 to 2:35 - The worklist
Show the ranked table. "Ranked by cash you can actually recover now, not by invoice value. Top
three: 3.4 lakh at 101 days, 3 lakh at 149 days, 2.5 lakh. Each line has the documents that prove
it and the next action."

2:35 to 2:50 - Close
"The numbers are parsed, not generated. The model only judges what needs judgement. Repo is
public, MIT licence, the whole corpus and the answer key are in it so you can check my work."
