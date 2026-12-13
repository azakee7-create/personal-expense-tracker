import unittest
import tempfile
from pathlib import Path

from expense import Expense
from database import ExpenseDatabase
from analytics import (
    expenses_to_dataframe,
    filter_expenses,
    spending_summary,
    spending_by_category,
    monthly_spending,
    budget_status
)


class TestExpense(unittest.TestCase):

    def test_valid_expense(self):
        expense = Expense(
            "Groceries", 45.50, "Groceries", "2026-12-13"
        )
        self.assertEqual(expense.amount, 45.50)

    def test_empty_description(self):
        with self.assertRaises(ValueError):
            Expense("", 50, "Housing", "2026-12-13")

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            Expense("Rent", -50, "Housing", "2026-12-13")

    def test_zero_amount(self):
        with self.assertRaises(ValueError):
            Expense("Rent", 0, "Housing", "2026-12-13")

    def test_invalid_category(self):
        with self.assertRaises(ValueError):
            Expense("Rent", 50, "Invalid", "2026-12-13")

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            Expense("Rent", 50, "Housing", "2026-02-30")

    def test_amount_rounding(self):
        expense = Expense(
            "Groceries", 12.346, "Groceries", "2026-12-13"
        )
        self.assertEqual(expense.amount, 12.35)


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db = ExpenseDatabase(self.db_path)

        self.expense = Expense(
            "Groceries", 45.50, "Groceries", "2026-12-13"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_expense(self):
        expense_id = self.db.add_expense(self.expense)
        self.assertIsInstance(expense_id, int)

    def test_get_expenses(self):
        self.db.add_expense(self.expense)
        expenses = self.db.get_expenses()

        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0].amount, 45.50)

    def test_update_expense(self):
        expense_id = self.db.add_expense(self.expense)

        updated = Expense(
            "Updated groceries",
            60.00,
            "Groceries",
            "2026-12-13",
            id=expense_id
        )

        self.assertTrue(self.db.update_expense(updated))
        self.assertEqual(
            self.db.get_expenses()[0].amount, 60.00
        )

    def test_delete_expense(self):
        expense_id = self.db.add_expense(self.expense)

        self.assertTrue(self.db.delete_expense(expense_id))
        self.assertEqual(len(self.db.get_expenses()), 0)

    def test_delete_nonexistent_expense(self):
        self.assertFalse(self.db.delete_expense(999))

    def test_database_persistence(self):
        self.db.add_expense(self.expense)

        reopened = ExpenseDatabase(self.db_path)

        self.assertEqual(len(reopened.get_expenses()), 1)

    def test_set_and_get_budget(self):
        self.db.set_budget("2026-12", 1000)
        self.assertEqual(
            self.db.get_budget("2026-12"), 1000
        )

    def test_update_budget(self):
        self.db.set_budget("2026-12", 1000)
        self.db.set_budget("2026-12", 1500)

        self.assertEqual(
            self.db.get_budget("2026-12"), 1500
        )

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            self.db.set_budget("2026-12", -100)

    def test_missing_budget(self):
        self.assertIsNone(self.db.get_budget("2026-12"))

    def test_parameterized_query(self):
        expense = Expense(
            "Groceries'); DROP TABLE expenses; --",
            10,
            "Groceries",
            "2026-12-13"
        )

        self.db.add_expense(expense)
        self.assertEqual(len(self.db.get_expenses()), 1)


class TestAnalytics(unittest.TestCase):

    def setUp(self):
        expenses = [
            Expense(
                "Rent", 450, "Housing", "2026-12-01"
            ),
            Expense(
                "Internet", 55, "Utilities", "2026-12-05"
            ),
            Expense(
                "Dinner", 50, "Dining Out", "2026-12-10"
            )
        ]

        self.df = expenses_to_dataframe(expenses)

    def test_spending_summary(self):
        summary = spending_summary(self.df)

        self.assertEqual(summary["total_spending"], 555)
        self.assertEqual(summary["transaction_count"], 3)
        self.assertEqual(summary["average_expense"], 185)
        self.assertEqual(summary["largest_expense"], 450)

    def test_category_filter(self):
        filtered = filter_expenses(
            self.df, categories=["Housing"]
        )

        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered["amount"].sum(), 450)

    def test_date_filter(self):
        filtered = filter_expenses(
            self.df,
            start_date="2026-12-05",
            end_date="2026-12-10"
        )

        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered["amount"].sum(), 105)

    def test_category_breakdown(self):
        result = spending_by_category(self.df)

        self.assertEqual(result.iloc[0]["category"], "Housing")
        self.assertEqual(result.iloc[0]["amount"], 450)

    def test_monthly_spending(self):
        result = monthly_spending(self.df)

        self.assertEqual(result.iloc[0]["month"], "2026-12")
        self.assertEqual(result.iloc[0]["amount"], 555)

    def test_budget_within_limit(self):
        status = budget_status(self.df, "2026-12", 1000)

        self.assertEqual(status["remaining"], 445)
        self.assertEqual(status["percentage_used"], 55.5)
        self.assertFalse(status["over_budget"])

    def test_budget_exceeded(self):
        status = budget_status(self.df, "2026-12", 500)

        self.assertEqual(status["remaining"], -55)
        self.assertEqual(status["percentage_used"], 111)
        self.assertTrue(status["over_budget"])

    def test_empty_expenses(self):
        empty_df = expenses_to_dataframe([])
        summary = spending_summary(empty_df)

        self.assertEqual(summary["total_spending"], 0)
        self.assertEqual(summary["transaction_count"], 0)
        self.assertEqual(summary["average_expense"], 0)


if __name__ == "__main__":
    unittest.main()
