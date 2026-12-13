# Development Log

## 1. Problem Definition

Develop a personal expense management application that allows
users to record transactions, analyze spending patterns, and
monitor monthly budgets.

## 2. Requirements

- Create, retrieve, update, and delete expenses.
- Persist financial records between application sessions.
- Validate user input.
- Provide interactive spending visualizations.
- Support date and category filtering.
- Track monthly budgets and detect overspending.
- Export transaction records as CSV.
- Provide automated tests for core functionality.

## 3. Architecture and Design Decisions

The application was divided into four primary components:

- Expense model and input validation.
- SQLite database and persistence layer.
- Analytics and data processing.
- Streamlit user interface.

SQLite was selected because the application requires relational
storage without a separate database server.

Monetary values are stored as integer cents in the database
to reduce floating-point precision issues during storage.

Parameterized SQL queries are used to reduce SQL injection risk.

## 4. Implementation Workflow

1. Initialize the repository and development environment.
2. Implement and validate the expense data model.
3. Implement database operations and persistent storage.
4. Develop the analytics module.
5. Integrate the interactive Streamlit dashboard.
6. Perform manual functionality testing.
7. Implement and execute automated tests.
8. Document the application and prepare it for publication.

## 5. AI-Assisted Development

ChatGPT was used to assist with architecture planning, code
generation, troubleshooting, test development, and documentation.

Generated code was implemented locally and evaluated through
incremental execution, manual functionality checks, and
automated testing.

Runtime errors were investigated using terminal output rather
than assuming generated code would function correctly.

## 6. Troubleshooting

### PowerShell Execution Policy

Problem:
PowerShell initially prevented virtual environment activation.

Resolution:
Applied a process-scoped RemoteSigned execution policy.

### Missing Python Dependencies

Problem:
Automated tests failed to load because Pandas was unavailable
in the virtual environment.

Resolution:
Installed dependencies using the virtual environment's
Python executable directly and verified package imports.

### Dependency Reproducibility

Recorded installed dependency versions in requirements.txt
to support reproducible installations.

## 7. Manual Validation

| Test | Expected Result | Status |
|---|---|---|
| Dashboard initialization | Loads without errors | Passed |
| Create expense | Transaction is saved | Passed |
| Dashboard calculations | Correct spending totals | Passed |
| Update expense | Changes are persisted | Passed |
| Delete expense | Transaction is removed | Passed |
| Monthly budget | Correct remaining balance | Passed |
| Budget warnings | Correct warning thresholds | Passed |
| Category filtering | Matching records displayed | Passed |
| Date filtering | Matching records displayed | Passed |
| Invalid date range | Validation error displayed | Passed |
| Empty results | Informational message displayed | Passed |
| CSV export | Transaction records exported | Passed |

## 8. Automated Validation

The automated test suite contains 26 tests covering:

- Input validation
- Monetary rounding
- Database CRUD operations
- Data persistence
- Parameterized queries
- Budget management
- Spending calculations
- Date and category filtering
- Empty datasets
- Overspending detection

Temporary databases isolate automated tests from application data.

## 9. Known Limitations

- Designed for local, single-user operation.
- Supports USD-denominated expenses only.
- No user authentication or authorization.
- No cloud deployment.
- No recurring transaction automation.

## 10. Potential Improvements

- Recurring expense management.
- Multi-currency support.
- Financial data import.
- User authentication.
- Cloud-hosted deployment.
- Automated integration testing.
## 11. Continuous Integration

GitHub Actions was configured to automatically validate the
application on pushes and pull requests targeting the main branch.

The workflow performs:

- Repository checkout.
- Python environment configuration.
- Dependency installation.
- Python syntax validation.
- Execution of all 26 automated tests.

The workflow uses an Ubuntu runner to provide cross-platform
validation outside the local Windows development environment.

### Workflow Maintenance

The initial workflow produced a Node.js 20 deprecation warning.

The checkout and setup-python actions were updated to versions
supporting Node.js 24 to address the warning.

A dynamic CI status badge was added to the README to make
workflow results publicly visible.
