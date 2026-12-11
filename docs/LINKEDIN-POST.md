# LinkedIn post (draft for approval, not posted)

Chasing receivables in India is not a spreadsheet problem. It is a document problem.

One customer's invoice says 25 units shipped. The delivery note says 20 arrived. The remittance
advice quotes the wrong invoice number. The email disputes a price and never names the line. Six
documents, one truth, and someone has to sit and reconcile all of it before they can make one
phone call.

I built Collections Copilot to do that first pass. It reads the whole pile once, keeps what it
learned, and gives you a worklist: who owes what, what is genuinely held up and why, which
document proves each number, and what to do next.

On a synthetic quarter of 59 documents and 22 invoices, it found 26.9 lakh outstanding across
12 customers, separated the 39,703 that is actually held up in disputes from the 26.5 lakh that is
just unpaid, and got every outstanding figure right against an answer key I wrote by hand.

Two things I care about more than the demo:

It does not trust the customer's word. When one buyer emailed that they had already paid, the
tool refused to mark the invoice paid because there was no remittance advice in the file. It
flagged it as an unverified claim instead. That is the behaviour I want from anything touching
my receivables.

Every number points back to the document it came from. No black box totals.

Built on Irys Stateful Swarms. The swarm reads the documents, a deterministic parser handles the
arithmetic, and the model only does the part that needs judgement.

Repo in the comments. If you run collections or AR, I would like to know which document actually
slows your team down. #ProveItWithIRYS
