import sqlite3
from contextlib import contextmanager
from expense import Expense


class ExpenseDatabase:
    def __init__(self, db_path="expenses.db"):
        self.db_path = db_path
        self.initialize_database()

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize_database(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    amount INTEGER NOT NULL CHECK(amount > 0),
                    category TEXT NOT NULL,
                    expense_date TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_expense_date
                ON expenses(expense_date)
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    month TEXT PRIMARY KEY,
                    amount INTEGER NOT NULL CHECK(amount > 0)
                )
            """)

    def add_expense(self, expense):
        with self.connect() as conn:
            cursor = conn.execute("""
                INSERT INTO expenses
                (description, amount, category, expense_date)
                VALUES (?, ?, ?, ?)
            """, (
                expense.description,
                round(expense.amount * 100),
                expense.category,
                expense.expense_date
            ))

            return cursor.lastrowid

    def get_expenses(self):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT * FROM expenses
                ORDER BY expense_date DESC, id DESC
            """).fetchall()

            return [
                Expense(
                    id=row["id"],
                    description=row["description"],
                    amount=row["amount"] / 100,
                    category=row["category"],
                    expense_date=row["expense_date"]
                )
                for row in rows
            ]

    def update_expense(self, expense):
        with self.connect() as conn:
            cursor = conn.execute("""
                UPDATE expenses
                SET description = ?,
                    amount = ?,
                    category = ?,
                    expense_date = ?
                WHERE id = ?
            """, (
                expense.description,
                round(expense.amount * 100),
                expense.category,
                expense.expense_date,
                expense.id
            ))

            return cursor.rowcount > 0

    def delete_expense(self, expense_id):
        with self.connect() as conn:
            cursor = conn.execute("""
                DELETE FROM expenses WHERE id = ?
            """, (expense_id,))

            return cursor.rowcount > 0

    def set_budget(self, month, amount):
        cents = round(float(amount) * 100)

        if cents <= 0:
            raise ValueError("Budget must be positive.")

        with self.connect() as conn:
            conn.execute("""
                INSERT INTO budgets (month, amount)
                VALUES (?, ?)
                ON CONFLICT(month)
                DO UPDATE SET amount = excluded.amount
            """, (month, cents))

    def get_budget(self, month):
        with self.connect() as conn:
            row = conn.execute("""
                SELECT amount FROM budgets WHERE month = ?
            """, (month,)).fetchone()

            return row["amount"] / 100 if row else None
