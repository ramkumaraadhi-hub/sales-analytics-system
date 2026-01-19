from __future__ import annotations
import re, os
from typing import Dict, List, Optional
import requests

DUMMY_BASE = "https://dummyjson.com/products"
_NUM_ID_RE = re.compile(r"(\d+)")

def fetch_all_products(limit: int = 100) -> List[dict]:
    """Fetch products safely from DummyJSON API."""
    url = f"{DUMMY_BASE}?limit={limit}"
    try:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        products = data.get("products", [])
        print(f"[API] Fetched {len(products)} products from DummyJSON")
        return products if isinstance(products, list) else []
    except Exception as e:
        print(f"[API] Error fetching products: {e}")
        return []

def create_product_mapping(api_products: List[dict]) -> Dict[int, dict]:
    """Convert list to {id: {title, category, brand, rating}}."""
    mapping: Dict[int, dict] = {}
    for p in api_products:
        try:
            pid = int(p.get("id"))
            mapping[pid] = {
                "title": p.get("title"),
                "category": p.get("category"),
                "brand": p.get("brand"),
                "rating": p.get("rating"),
            }
        except:
            pass
    print(f"[API] Product mapping created for {len(mapping)} IDs")
    return mapping

def _extract_numeric_id(pid: str) -> Optional[int]:
    """P101 -> 101"""
    if not pid:
        return None
    m = _NUM_ID_RE.search(pid)
    return int(m.group(1)) if m else None

def enrich_sales_data(transactions: List[dict], mapping: Dict[int, dict]) -> List[dict]:
    """Add API_Category, API_Brand, API_Rating, API_Match to each row."""
    enriched = []
    matched = missed = 0

    for t in transactions:
        row = dict(t)
        pid_num = _extract_numeric_id(t.get("ProductID", ""))

        if pid_num in mapping:
            info = mapping[pid_num]
            row["API_Category"] = info.get("category")
            row["API_Brand"]    = info.get("brand")
            row["API_Rating"]   = info.get("rating")
            row["API_Match"]    = True
            matched += 1
        else:
            row["API_Category"] = None
            row["API_Brand"]    = None
            row["API_Rating"]   = None
            row["API_Match"]    = False
            missed += 1

        enriched.append(row)

    print(f"[ENRICH] Completed enrichment. Matched: {matched}, Missed: {missed}, Total: {len(enriched)}")
    return enriched

def save_enriched_data(enriched: List[dict], filename: str = "data/enriched_sales_data.txt") -> bool:
    """Write the enriched transactions into a pipe-delimited text file."""
    headers = [
        "TransactionID","Date","ProductID","ProductName","Quantity","UnitPrice",
        "CustomerID","Region","API_Category","API_Brand","API_Rating","API_Match"
    ]

    def _fmt(x):
        return "" if x is None else str(x)

    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "w", encoding="utf-8") as f:
            f.write("|".join(headers) + "\n")

            for row in enriched:
                values = [_fmt(row.get(h)) for h in headers]
                f.write("|".join(values) + "\n")

        print(f"[ENRICH] Saved enriched data to: {filename}")
        return True

    except Exception as e:
        print(f"[ENRICH] Failed to save enriched data: {e}")
        return False
