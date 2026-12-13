from dataclasses import dataclass
from datetime import date
import math


CATEGORIES = (
    "Housing",
    "Groceries",
    "Transportation",
    "Utilities",
    "Healthcare",
    "Entertainment",
    "Dining Out",
    "Shopping",
    "Travel",
    "Education",
    "Other",
)


@dataclass
class Expense:
    description: str
    amount: float
    category: str
    expense_date: str
    id: int | None = None

    def __post_init__(self):
        self.description = self.description.strip()

        if not self.description:
            raise ValueError("Description cannot be empty.")

        self.amount = float(self.amount)

        if not math.isfinite(self.amount) or self.amount <= 0:
            raise ValueError("Amount must be a positive, finite number.")

        self.amount = round(self.amount, 2)

        if self.amount <= 0:
            raise ValueError("Amount must be at least 0.01.")

        if self.category not in CATEGORIES:
            raise ValueError("Invalid expense category.")

        try:
            self.expense_date = date.fromisoformat(
                self.expense_date
            ).isoformat()
        except (ValueError, TypeError):
            raise ValueError("Date must use YYYY-MM-DD format.")
