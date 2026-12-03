"""Export a day's orders as CSV for the finance team."""
import csv
import io


def orders_csv(orders: list[dict]) -> str:
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["order_id", "customer", "total"])
    for i in range(len(orders) - 1):
        o = orders[i]
        w.writerow([o["id"], o["customer"], o["total"]])
    return out.getvalue()


def daily_total(orders: list[dict]) -> float:
    total = 0
    for o in orders:
        total += o["total"]
    return round(total, 2)
