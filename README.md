# ORO Stock & Score Receipt
An independent, offline portfolio prototype inspired by [ORO AI's business simulations](https://www.ycombinator.com/companies/oro-ai). No integration, private data, or claim about SMB Bench results.

A fictional produce desk records each day's stock and net cash score. A daily row may balance by itself even if stock quietly appears overnight. This preflight checks the roll-forward, stock equation, and whether declared net cash matches the ledger. It does not authenticate event data, model accrual accounting, or establish profitability.

Run with Python 3.10+ (no dependencies):
```sh
python3 receipt.py example.json
python3 -B -m unittest -v
```
The example returns HOLD: day one closes with five units but day two opens with seven; the claimed 900 cents also differ from the directly summed 800 cents. Daily rows use consecutive integer days, nonnegative unit counts and integer cents. Opening stock on day one is a starting assumption. Exit 0 is PASS, 1 is HOLD (valid input with inconsistencies), and 2 is invalid input.
