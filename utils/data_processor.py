from __future__ import annotations
from typing import List, Dict, Tuple
from collections import defaultdict
from datetime import datetime
import os

# ----------------------
# Helper: Calculate amount
# ----------------------
def _amount(t: Dict) -> float:
    return float(t['Quantity']) * float(t['UnitPrice'])

# ----------------------
# Q3 functions
# ----------------------
def calculate_total_revenue(transactions: List[Dict]) -> float:
    return sum(_amount(t) for t in transactions)

def region_wise_sales(transactions: List[Dict]) -> Dict[str, Dict]:
    totals = defaultdict(float)
    counts = defaultdict(int)
    for t in transactions:
        r = t['Region']
        totals[r] += _amount(t)
        counts[r] += 1

    grand = sum(totals.values()) or 1.0
    result = {
        r: {
            "total_sales": round(totals[r], 2),
            "transaction_count": counts[r],
            "percentage": round(totals[r] / grand * 100, 2)
        }
        for r in totals
    }
    # Sort by sales desc
    return dict(sorted(result.items(), key=lambda kv: kv[1]["total_sales"], reverse=True))

def top_selling_products(transactions: List[Dict], n: int = 5) -> List[Tuple[str, int, float]]:
    qty = defaultdict(int)
    rev = defaultdict(float)
    for t in transactions:
        p = t["ProductName"]
        qty[p] += t["Quantity"]
        rev[p] += _amount(t)

    rows = [(p, qty[p], round(rev[p], 2)) for p in qty]
    rows.sort(key=lambda x: (x[1], x[2]), reverse=True)
    return rows[:n]

def customer_analysis(transactions: List[Dict]) -> Dict[str, Dict]:
    spent = defaultdict(float)
    cnt = defaultdict(int)
    products = defaultdict(set)

    for t in transactions:
        c = t["CustomerID"]
        spent[c] += _amount(t)
        cnt[c] += 1
        products[c].add(t["ProductName"])

    result = {
        c: {
            "total_spent": round(spent[c], 2),
            "purchase_count": cnt[c],
            "avg_order_value": round(spent[c] / cnt[c], 2),
            "products_bought": sorted(list(products[c]))
        }
        for c in spent
    }
    return dict(sorted(result.items(), key=lambda kv: kv[1]["total_spent"], reverse=True))


def daily_sales_trend(transactions: List[Dict]) -> Dict[str, Dict]:
    revenue = defaultdict(float)
    counts = defaultdict(int)
    customers = defaultdict(set)

    for t in transactions:
        d = t["Date"]
        revenue[d] += _amount(t)
        counts[d] += 1
        customers[d].add(t["CustomerID"])

    rows = []
    for d in revenue:
        rows.append((d, {
            "revenue": round(revenue[d], 2),
            "transaction_count": counts[d],
            "unique_customers": len(customers[d])
        }))

    rows.sort(key=lambda x: x[0])  # sort by date
    return dict(rows)


def find_peak_sales_day(transactions: List[Dict]) -> Tuple[str, float, int]:
    trend = daily_sales_trend(transactions)
    if not trend:
        return ("", 0, 0)
    peak_date = max(trend.items(), key=lambda kv: kv[1]["revenue"])[0]
    info = trend[peak_date]
    return (peak_date, info["revenue"], info["transaction_count"])


def low_performing_products(transactions: List[Dict], threshold: int = 10):
    qty = defaultdict(int)
    rev = defaultdict(float)

    for t in transactions:
        p = t["ProductName"]
        qty[p] += t["Quantity"]
        rev[p] += _amount(t)

    rows = [(p, qty[p], round(rev[p], 2)) for p in qty if qty[p] < threshold]
    rows.sort(key=lambda x: (x[1], x[2]))  # sort by low qty
    return rows

# ----------------------
# Q5: REPORT GENERATION
# ----------------------
def _fmt_currency(n):
    try:
        return f"₹{float(n):, .2f}".replace(", .", ",")
    except:
        return str(n)

def generate_sales_report(transactions, enriched_transactions, output_file="output/sales_report.txt"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total_rev = calculate_total_revenue(transactions)
    total_txns = len(transactions)
    avg_order = total_rev / total_txns if total_txns > 0 else 0

    dates = sorted({t["Date"] for t in transactions})
    date_range = f"{dates[0]} to {dates[-1]}" if dates else "N/A"

    region_stats = region_wise_sales(transactions)
    top_products = top_selling_products(transactions)
    customers = customer_analysis(transactions)
    trend = daily_sales_trend(transactions)
    peak = find_peak_sales_day(transactions)
    low_perf = low_performing_products(transactions)

    total_enriched = len(enriched_transactions)
    success = sum(1 for e in enriched_transactions if str(e.get("API_Match")) == "True")
    success_rate = round(success / total_enriched * 100, 2) if total_enriched else 0
    couldnt = [e["ProductName"] for e in enriched_transactions if not e["API_Match"]]

    line = "=" * 40

    with open(output_file, "w", encoding="utf-8") as f:
        print(f"{line}\nSALES ANALYTICS REPORT\nGenerated: {generated_at}\nRecords Processed: {total_txns}\n{line}", file=f)

        print("\nOVERALL SUMMARY\n" + "-" * 50, file=f)
        print(f"Total Revenue:       {_fmt_currency(total_rev)}", file=f)
        print(f"Average Order Value: {_fmt_currency(avg_order)}", file=f)
        print(f"Date Range:          {date_range}", file=f)

        print("\nREGION-WISE PERFORMANCE\n" + "-" * 50, file=f)
        print(f"{'Region':<10}{'Sales':>12}{'%':>8}{'Count':>10}", file=f)
        for r, info in region_stats.items():
            print(f"{r:<10}{_fmt_currency(info['total_sales']):>12}{info['percentage']:>8}%{info['transaction_count']:>10}", file=f)

        print("\nTOP 5 PRODUCTS\n" + "-" * 50, file=f)
        for i, (p, q, rev) in enumerate(top_products, start=1):
            print(f"{i}. {p:<20} Qty: {q:<5}  Rev: {_fmt_currency(rev)}", file=f)

        print("\nAPI ENRICHMENT SUMMARY\n" + "-" * 50, file=f)
        print(f"Enriched successfully: {success}/{total_enriched}  ({success_rate}%)", file=f)
        if couldnt:
            print("Products not enriched:", file=f)
            for p in couldnt:
                print(f" - {p}", file=f)
        else:
            print("All products enriched.", file=f)

    print(f"[REPORT] Generated at: {output_file}")
