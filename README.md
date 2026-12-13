# Personal Expense Tracker
[![Continuous Integration](https://github.com/azakee7-create/personal-expense-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/azakee7-create/personal-expense-tracker/actions/workflows/ci.yml)
An interactive personal finance application built with Python,
Streamlit, SQLite, Pandas, and Plotly. The application allows
users to track expenses, manage monthly budgets, and visualize
spending patterns through an interactive dashboard.

## Features

- Create, view, update, and delete expenses.
- Persistent storage using SQLite.
- Interactive spending dashboard.
- Spending breakdowns by category.
- Monthly spending visualizations.
- Date and category filtering.
- Monthly budget management.
- Budget warnings and overspending detection.
- CSV export.
- Automatic input validation.
- 26 automated unit tests.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Interactive web interface |
| SQLite | Relational database |
| Pandas | Data processing and analytics |
| Plotly | Interactive data visualizations |
| unittest | Automated testing |
| Git and GitHub | Version control |

## Project Structure

```text
personal-expense-tracker/
├── app.py
├── database.py
├── expense.py
├── analytics.py
├── test_expenses.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Architecture

The application follows a modular architecture that separates
the user interface, business logic, data storage, and analytics.

- app.py: User interface and application navigation.
- expense.py: Object-oriented expense model and validation.
- database.py: Database initialization and CRUD operations.
- analytics.py: Data filtering, aggregation, and budget analysis.
- test_expenses.py: Automated unit tests.

## Installation

Clone the repository:

```bash
git clone https://github.com/azakee7-create/personal-expense-tracker.git
cd personal-expense-tracker
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

The SQLite database is automatically initialized on first launch.

## Running Tests

```bash
python -m unittest test_expenses -v
```

The automated test suite covers:

- Expense validation
- Monetary rounding
- Database CRUD operations
- Database persistence
- Parameterized SQL queries
- Budget creation and updates
- Spending calculations
- Date and category filtering
- Empty dataset handling
- Overspending detection

## Design Decisions

- Monetary values are stored as integer cents in SQLite.
- Parameterized SQL queries reduce SQL injection risk.
- Database transactions support automatic rollback on failure.
- Temporary databases isolate automated tests from user data.
- Modular architecture improves maintainability and testability.
- Local financial records are excluded from version control.

## Development Approach

This project was developed using an AI-assisted development
workflow, including implementation, debugging, manual testing,
automated testing, and version control.

## Current Scope

The application is designed for local, single-user use with
USD-denominated expenses. Authentication, multi-user support,
and cloud deployment are outside the current scope.

## Author

Aneesah Zakee
