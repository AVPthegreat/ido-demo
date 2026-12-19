# ido-demo

A small, made-up shop codebase used to show how [Ido](https://github.com/apps/ido-review-g66) reviews pull requests.
Ido is an AI pull-request reviewer that stays quiet unless it can point at a real bug.

Each branch below is one demo case. PR #3 stays open on purpose so its review can be shown. PRs #1, #2, #9 and #10 have been merged, so their planted bugs now live on `main` (see "What is on `main`" below).

| Branch | PR | What it contains | What Ido should do |
|---|---|---|---|
| `demo/discount-check` | #2 (merged) | `best_discount` loops from index 1, so the first coupon is never tried (off-by-one) | One comment on that line, with the fix (`for c in coupons`) |
| `demo/clean-shipping` | #3 | `shipping_fee` with tests; the code is correct | Nothing. Silence is the expected result |
| `demo/live-cart` | (none yet) | `cart_total` ignores quantity, and `free_delivery` uses `>` where reaching the threshold should count | Comments on the real bugs only |
| `feature/invoice-helpers` | #1 (merged) | Several planted problems at once: SQL built from user input, a shell command built from input, an off-by-one loop, a hard-coded demo key | Comments on each real problem; no style nits |
| `demo/user-lookup` | #9 (merged) | `find_user` builds SQL from the email (injection), and the support API returns and logs `password_hash` | Two high-severity comments: injection and the hash leak |
| `demo/order-export` | #10 (merged) | `orders_csv` loops to `len(orders) - 1`, so the last order is missing from the CSV | One comment on the loop, with the fix (`for o in orders`) |

All keys and data in this repo are fake.

> **Warning:** `main` holds planted security bugs on purpose (SQL injection, a shell command built from input, a password hash sent to the browser and the log). Never deploy this code or copy it into a real project, and expect security scanners to flag it.

## Using it in a video or a live demo
1. Open PR #2 (merged, still viewable) and show Ido's single comment: the line, why it breaks, and the fix.
2. Open PR #3 and show that Ido posted nothing on correct code.
3. Optionally, open a PR from `demo/live-cart` live and wait for the review.

### Before going on stage (backup if the network fails)
- Open PR #2 and PR #3 in browser tabs before your slot, so the reviews show even if the venue Wi-Fi is slow.
- Run a local review once beforehand and keep the file, so there is something to show offline:
  `ido review-local --repo . --base main --head origin/demo/discount-check --out review.md`
  (`review.md` is git-ignored, so it is never committed by mistake).
- Keep screenshots of Ido's comment on #2 and the empty review on #3 as a last resort.
- A live PR from `demo/live-cart` depends on the network and the model answering in time: try it only if the room has a working connection, and fall back to the tabs above.

## What is on `main`
Because #1, #2, #9 and #10 were merged, `main` now contains demo code with bugs **on purpose**. Do not copy it into a real project:

| File | From | Planted problem |
|---|---|---|
| `app/payments.py` | #1 | SQL from input in `find_invoices`, `os.system` with input in `archive_invoice`, `range(len + 1)` in `total_due`, a fake hard-coded key |
| `app/users.py` | #9 | SQL injection in `find_user`; `password_hash` returned to the browser and written to the log |
| `app/export.py` | #10 | `orders_csv` drops the last order |
| `shop/discount.py` | #2 | `best_discount` loops from index 1, so the first coupon is never tried |

The bugs are left in so the reviews on those PRs still point at real lines. A fix PR against `main` is a good way to show Ido approving a correct change.

### A ready fix PR (to show Ido approving correct code)
The two smallest fixes take a minute on stage and have nothing for Ido to flag:

| File | Line now | Change it to |
|---|---|---|
| `shop/discount.py` | `for i in range(1, len(coupons)):` then `coupons[i]` | `for c in coupons:` then `apply_discount(price, c)` |
| `app/export.py` | `for i in range(len(orders) - 1):` then `o = orders[i]` | `for o in orders:` (drop the `o = orders[i]` line) |

```
git checkout -b demo/fix-loops main
# make the two edits above
git commit -am "Fix the off-by-one loops in best_discount and orders_csv"
git push -u origin demo/fix-loops
gh pr create --fill
```
Keep this PR unmerged after the demo (close it), so `main` keeps the planted bugs that the older reviews point at.

If the fix PR gets merged by mistake, put the planted bugs back with a revert of that merge (it keeps history, no force push):
```
git checkout main && git pull
git log --merges --oneline -5          # find the "Merge pull request #<n> from .../demo/fix-loops" commit
git revert -m 1 <merge-commit-sha>     # -m 1 keeps main's side, so only the fix is undone
git push origin main                   # or push a branch and open a PR, if main is protected
```
Then check `shop/discount.py` loops from index 1 again, so the reviews on #2 point at a real line.

## Running the tests
The tests live on the demo branches, and only `demo/clean-shipping` has tests (5 of them, all passing), so check that branch out first:
```
git checkout demo/clean-shipping
python3 -m pip install pytest
python3 -m pytest tests/
```
The other branches have no tests on purpose: their bugs are meant to be found by the review, not by a failing test.

## Reviewing a demo branch without GitHub
Ido's command line can run the same review pipeline on a local diff, with no GitHub App and no PR:
```
git fetch origin demo/discount-check
ido review-local --repo . --base main --head origin/demo/discount-check --out review.md
```
`--base` and `--head` take any git refs. `--out` also writes the review as markdown, and `--cache` reuses earlier model answers, so a re-run costs nothing. It needs a model API key set the same way as the Ido server.

## A two-minute check before a demo
Run these from a clone of this repo, a few minutes before you go on stage:
```
git fetch origin --prune
git ls-remote --heads origin 'demo/*'      # the five demo branches should all be listed
gh pr list --state open                    # the demo PRs you plan to show should still be open
git log origin/main --oneline -3           # main should not contain a merged fix PR (see the section on undoing one)
```
If a demo branch is missing, or `main` already has the fix, follow the backup plan above instead of improvising on stage.
