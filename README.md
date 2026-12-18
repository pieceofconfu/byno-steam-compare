# byno-steam-compare

A Python **Tkinter** desktop arbitrage calculator (`CS2 Arbitraj Hesaplayıcı (Steam Fiyatı)`) that fetches live **ByNoGame** CS2 skin listings and compares buy prices against commission-adjusted Steam TRY prices, complete with 7-day sales liquidity, instant search, sortable columns, and one-click browser links.

---

## Features

- **Paginated ByNoGame API Fetching:** Queries `https://gw.bynogame.com/steam-listings/v2/listings` across 10 pages (`500` items/page) using `cloudscraper` in a background thread so the GUI stays responsive.
- **Net Steam Profit Calculation:** Applies a configurable commission deduction (`SKINPORT_KOMISYON = 0.12`, 12% by default) to `priceTRY` and filters results by a user-selected minimum profit margin (`DEFAULT_KAR_ORANI = 20%`).
- **Interactive Treeview Table:**
  - Live substring search by skin name
  - Clickable column headers for ascending/descending sorting
  - Color-coded profit tiers (`>= 25%` highlighted green, `>= 10%` highlighted yellow)
  - 7-day sales liquidity (`salesCountLastSevenDays`)
  - Double-click any row to open its ByNoGame product page in your default browser

---

## Repository Structure

| File | Responsibility |
| :--- | :--- |
| `cs2windows.py` | Complete Tkinter GUI, ByNoGame `cloudscraper` client, arbitrage calculation engine, and terminal progress logging (`colorama`). |

---

## Requirements & Running

- **Python 3.8+** (with built-in `tkinter`)
- Install dependencies:
  ```bash
  pip install cloudscraper httpx colorama
  ```
- Launch the application:
  ```bash
  python cs2windows.py
  ```
