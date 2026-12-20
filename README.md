# 🏦 Banking & Financial Trends Dashboard

An interactive banking analytics dashboard built with **Python, Streamlit, Pandas and Plotly**. Explore transaction activity, credit and debit flows, banking channels, branch performance, customer activity and optional loan portfolio data.

> **Important:** The included sample datasets are synthetic and for demonstration only. They do not represent real customers, accounts, transactions or a financial institution.

## Features

- Financial overview: credits, debits, net cash flow, transaction count and success rate.
- Monthly credit and debit trends.
- Transaction value by type and channel.
- Successful, failed and pending transaction analysis.
- Customer and account counts.
- Branch-wise transaction performance.
- Optional loan portfolio analytics.
- Date, branch, channel and status filters.
- Download filtered transactions as CSV.
- Upload CSV or Excel (`.csv`, `.xlsx`, `.xls`) files.

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly
- Openpyxl

## Project Structure

```text
Banking-Financial-Dashboard/
├── app.py
├── requirements.txt
├── sample_banking_transactions.csv
├── sample_loans.csv
└── README.md
```

## Dataset Format

### Transactions dataset (required)

Upload a CSV or Excel file. Recommended columns:

| Column | Meaning | Example |
|---|---|---|
| `Transaction_ID` | Unique transaction reference | TXN-00001 |
| `Date` | Transaction date | 2026-01-15 |
| `Customer_ID` | Anonymised customer ID | CUST-001 |
| `Account_ID` | Anonymised account ID | ACC-001 |
| `Branch` | Bank branch | Pune Central |
| `Account_Type` | Savings / Current / Salary | Savings |
| `Transaction_Type` | Deposit / Withdrawal / Transfer / Payment | Deposit |
| `Direction` | Credit or Debit | Credit |
| `Amount` | Transaction amount | 2500.00 |
| `Balance` | Balance after transaction | 18500.00 |
| `Channel` | ATM / Mobile / Branch / Internet Banking | Mobile |
| `Status` | Successful / Failed / Pending | Successful |

**Minimum required fields:** `Date` and `Amount`. Other transaction fields are optional in the app, but recommended for meaningful breakdowns. Use `Credit` or `Debit` in `Direction`; successful transactions are used for credit/debit cash-flow totals.

### Optional loan dataset

Upload a second CSV or Excel file for the Loans tab.

| Column | Meaning |
|---|---|
| `Loan_ID` | Unique loan reference |
| `Customer_ID` | Anonymised customer ID |
| `Loan_Type` | Home / Personal / Education / Business |
| `Loan_Amount` | Original loan amount |
| `Outstanding_Balance` | Remaining balance |
| `Interest_Rate` | Interest rate in percent |
| `Loan_Status` | Active / Closed / Overdue |
| `Disbursement_Date` | Loan disbursement date |

`Loan_Amount` is required for the loan analytics; other columns are recommended.

## Run Locally (Windows / VS Code)

### 1. Install Python

Download Python from [python.org](https://www.python.org/downloads/).

### 2. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
```

Replace the placeholders with your GitHub username and repository name. Or download the repository ZIP and open the folder in VS Code.

### 3. Create a virtual environment (recommended)

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
```

If PowerShell blocks activation, continue without activating it.

### 4. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Run Streamlit

```powershell
python -m streamlit run app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

## How to Use

1. Start the app.
2. The app automatically loads `sample_banking_transactions.csv` when it is beside `app.py`.
3. Upload your own transactions file in the sidebar to replace the sample.
4. Optionally upload a loan portfolio file to populate the Loans tab.
5. Apply filters and explore the dashboard tabs.
6. Export filtered transaction rows from Data explorer.

## Data Privacy

- Use anonymised customer and account identifiers.
- Never upload passwords, PINs, CVVs, full card numbers or banking credentials.
- Do not commit private customer or account-level financial data to a public GitHub repository.
- Use synthetic or properly anonymised data for portfolio demonstrations.

## Future Enhancements

- Loan repayment and default-rate analysis.
- Fraud and unusual-transaction monitoring.
- Customer segmentation.
- Cash-flow forecasting.
- PDF financial reports.
- Secure authentication and role-based access.

## Author

**Your Name**

Add your GitHub profile or portfolio URL here.

---

If you find this project useful, consider giving the repository a ⭐.
