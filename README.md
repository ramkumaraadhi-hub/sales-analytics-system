# Sales Analytics System

This is my Python assignment project.
It reads sales data, cleans it, lets me apply optional filters,
analyses the data, fetches product info from an API,
enriches the data, and creates a final report.

## How to Run (Google Colab)
1. %cd /content/sales-analytics-system
2. !pip install -r requirements.txt
3. !python main.py

It will save:
- data/enriched_sales_data.txt
- output/sales_report.txt

## How to Run (Local)
- Create venv, activate, then:
  pip install -r requirements.txt
  python main.py

## Structure
- main.py
- utils/ (file_handler.py, data_processor.py, api_handler.py)
- data/ (sales_data.txt, enriched_sales_data.txt)
- output/ (sales_report.txt)
