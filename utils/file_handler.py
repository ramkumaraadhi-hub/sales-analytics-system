from __future__ import annotations
from typing import List, Dict, Tuple, Optional

def read_sales_data(filename: str) -> List[str]:
    """
    Reads sales data handling encoding.
    Tries utf-8, latin-1, cp1252. Skips header line and empty lines.
    Returns a list of raw pipe-delimited lines.
    """
    encodings = ['utf-8', 'latin-1', 'cp1252']
    last_err = None
    lines = None
    for enc in encodings:
        try:
            with open(filename, 'r', encoding=enc) as f:
                lines = [ln.strip() for ln in f.readlines()]
            break
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {filename}")
        except Exception as e:
            last_err = e
            lines = None
            continue
    if lines is None:
        raise RuntimeError(f"Failed to read file with encodings {encodings}. Last error: {last_err}")
    if lines and lines[0].lower().startswith('transactionid|'):
        lines = lines[1:]
    lines = [ln for ln in lines if ln]
    return lines

def parse_transactions(raw_lines: List[str]) -> List[Dict]:
    """
    Splits each raw line by '|' into 8 fields, cleans commas in names and numbers,
    and converts Quantity(int)/UnitPrice(float).
    Skips malformed rows.
    """
    out: List[Dict] = []
    for ln in raw_lines:
        parts = [p.strip() for p in ln.split('|')]
        if len(parts) != 8:
            continue
        (tid, date, pid, pname, qty, price, cid, region) = parts
        pname = pname.replace(',', '')                      # Mouse,Wireless -> MouseWireless
        qty_txt   = qty.replace(',', '')
        price_txt = price.replace(',', '')
        try:
            q = int(qty_txt)
            p = float(price_txt)
        except ValueError:
            continue
        out.append({
            'TransactionID': tid, 'Date': date, 'ProductID': pid, 'ProductName': pname,
            'Quantity': q, 'UnitPrice': p, 'CustomerID': cid, 'Region': region
        })
    return out

def validate_and_filter(
    transactions: List[Dict],
    region: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None
) -> Tuple[List[Dict], int, Dict]:
    """
    Validates rows and optionally filters by region and amount (Quantity*UnitPrice).
    Returns (valid_filtered_list, invalid_count, summary_dict).
    """
    required = ['TransactionID','Date','ProductID','ProductName','Quantity','UnitPrice','CustomerID','Region']
    valid, invalid = [], 0

    for t in transactions:
        if any(k not in t for k in required): invalid += 1; continue
        if any(str(t[k]).strip()=='' for k in required): invalid += 1; continue
        if not isinstance(t['Quantity'], int): invalid += 1; continue
        if not isinstance(t['UnitPrice'], (int, float)): invalid += 1; continue
        if t['Quantity'] <= 0 or t['UnitPrice'] <= 0: invalid += 1; continue
        if not str(t['TransactionID']).startswith('T'): invalid += 1; continue
        if not str(t['ProductID']).startswith('P'): invalid += 1; continue
        if not str(t['CustomerID']).startswith('C'): invalid += 1; continue
        amt = t['Quantity'] * float(t['UnitPrice'])
        t = {**t, 'Amount': amt}
        valid.append(t)

    # show available regions and amount range (nice user info)
    regions = sorted({t['Region'] for t in valid})
    amts = [t['Amount'] for t in valid] or [0.0]
    print("Available regions:", regions)
    print(f"Transaction amount range: min={min(amts):.2f}, max={max(amts):.2f}")

    filtered = list(valid)
    filtered_by_region, filtered_by_amount = 0, 0

    if region:
        before = len(filtered)
        filtered = [t for t in filtered if t['Region'] == region]
        filtered_by_region = before - len(filtered)
        print(f"After region='{region}' filter: {len(filtered)} records")

    if min_amount is not None or max_amount is not None:
        before = len(filtered)
        lo = float('-inf') if min_amount is None else min_amount
        hi = float('inf')  if max_amount is None else max_amount
        filtered = [t for t in filtered if lo <= t['Amount'] <= hi]
        filtered_by_amount = before - len(filtered)
        print(f"After amount range [{lo}, {hi}] filter: {len(filtered)} records")

    summary = {
        'total_input': len(transactions),
        'invalid': invalid,
        'filtered_by_region': filtered_by_region,
        'filtered_by_amount': filtered_by_amount,
        'final_count': len(filtered)
    }
    return filtered, invalid, summary
