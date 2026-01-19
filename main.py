import sys
from utils.file_handler import read_sales_data, parse_transactions, validate_and_filter
from utils.api_handler  import fetch_all_products, create_product_mapping, enrich_sales_data, save_enriched_data
from utils.data_processor import (
    calculate_total_revenue, region_wise_sales, top_selling_products,
    customer_analysis, daily_sales_trend, find_peak_sales_day, low_performing_products,
    generate_sales_report
)

DATA_PATH     = "data/sales_data.txt"
ENRICHED_PATH = "data/enriched_sales_data.txt"
REPORT_PATH   = "output/sales_report.txt"

def _hr(): print("=" * 39)
def _fmt_currency(x: float) -> str:
    try: return f"₹{float(x):, .2f}".replace(", .", ",")
    except: return str(x)

def main():
    _hr(); print("SALES ANALYTICS SYSTEM"); _hr()
    try:
        # -------- Q2 --------
        print("[1/10] Reading sales data...")
        raw_lines = read_sales_data(DATA_PATH)
        print(f"✓ Successfully read {len(raw_lines)} lines")

        print("[2/10] Parsing and cleaning data...")
        txns = parse_transactions(raw_lines)
        print(f"✓ Parsed {len(txns)} transactions")

        # -------- Q3 --------
        print("[3/10] Filter Options Available:")
        regions = sorted({t['Region'] for t in txns if t.get('Region')})
        amts = []
        for t in txns:
            try: amts.append(int(t['Quantity']) * float(t['UnitPrice']))
            except: pass
        lo = min(amts) if amts else 0.0
        hi = max(amts) if amts else 0.0

        print("   Regions:", ", ".join(regions) if regions else "N/A")
        print(f"   Amount Range: {_fmt_currency(lo)} - {_fmt_currency(hi)}")

        ans = input("Do you want to filter data? (y/n): ").strip().lower()
        region = None; min_amount = None; max_amount = None

        if ans == "y":
            # REGION filter
            region_input = input("Enter region (or press Enter to skip): ").strip()
            if region_input:
                region = region_input

            # MIN amount filter
            min_input = input("Enter minimum amount (or press Enter to skip): ").strip()
            if min_input:
                try: 
                    min_amount = float(min_input)
                except:
                    min_amount = None

            # MAX amount filter
            max_input = input("Enter maximum amount (or press Enter to skip): ").strip()
            if max_input:
                try:
                    max_amount = float(max_input)
                except:
                    max_amount = None

        # -------- Q2 Validation --------
        print("[4/10] Validating transactions...")
        valid_txns, invalid_count, summary = validate_and_filter(
            txns, region, min_amount, max_amount
        )
        print(f"✓ Valid: {len(valid_txns)} | Invalid: {invalid_count}")

        # -------- Q3 Analysis --------
        print("[5/10] Analyzing sales data...")
        total_rev = calculate_total_revenue(valid_txns)
        reg_stats = region_wise_sales(valid_txns)
        top5 = top_selling_products(valid_txns)
        cust_stats = customer_analysis(valid_txns)
        trend = daily_sales_trend(valid_txns)
        peak_day = find_peak_sales_day(valid_txns)
        low_perf = low_performing_products(valid_txns)
        print("✓ Analysis complete")

        # -------- Q4 API --------
        print("[6/10] Fetching product data from API...")
        api_products = fetch_all_products(limit=100)
        print(f"✓ Fetched {len(api_products)} products")

        print("[7/10] Enriching sales data...")
        product_map = create_product_mapping(api_products)
        enriched = enrich_sales_data(valid_txns, product_map)
        succ = sum(1 for e in enriched if str(e.get("API_Match")) == "True")
        pct = (succ/len(enriched)*100.0) if enriched else 0.0
        print(f"✓ Enriched {succ}/{len(enriched)} ({pct:.1f}%)")

        print("[8/10] Saving enriched data...")
        ok = save_enriched_data(enriched, ENRICHED_PATH)
        print(f"✓ Saved to: {ENRICHED_PATH}")

        # -------- Q5 Report --------
        print("[9/10] Generating report...")
        generate_sales_report(valid_txns, enriched, REPORT_PATH)
        print(f"✓ Report saved to: {REPORT_PATH}")

        # -------- DONE --------
        _hr(); print("[10/10] Process Complete!"); _hr()

    except Exception as e:
        print("ERROR:", e)

if __name__ == "__main__":
    main()
