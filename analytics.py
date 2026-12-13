import pandas as pd
from dataclasses import asdict


def expenses_to_dataframe(expenses):
    columns = [
        "id",
        "description",
        "amount",
        "category",
        "expense_date"
    ]

    df = pd.DataFrame(
        [asdict(expense) for expense in expenses],
        columns=columns
    )

    df["expense_date"] = pd.to_datetime(df["expense_date"])
    df["amount"] = pd.to_numeric(df["amount"])

    return df


def filter_expenses(df, start_date=None, end_date=None,
                    categories=None):
    filtered = df.copy()

    if start_date is not None:
        filtered = filtered[
            filtered["expense_date"] >= pd.Timestamp(start_date)
        ]

    if end_date is not None:
        filtered = filtered[
            filtered["expense_date"] <= pd.Timestamp(end_date)
        ]

    if categories:
        filtered = filtered[
            filtered["category"].isin(categories)
        ]

    return filtered


def spending_summary(df):
    return {
        "total_spending": round(float(df["amount"].sum()), 2),
        "transaction_count": len(df),
        "average_expense": round(float(df["amount"].mean()), 2)
        if not df.empty else 0.0,
        "largest_expense": round(float(df["amount"].max()), 2)
        if not df.empty else 0.0
    }


def spending_by_category(df):
    return (
        df.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .reset_index(drop=True)
    )


def monthly_spending(df):
    monthly = df.copy()

    monthly["month"] = (
        monthly["expense_date"].dt.strftime("%Y-%m")
    )

    return (
        monthly.groupby("month", as_index=False)["amount"]
        .sum()
        .sort_values("month")
        .reset_index(drop=True)
    )


def budget_status(df, month, budget):
    monthly = df[
        df["expense_date"].dt.strftime("%Y-%m") == month
    ]

    spent = round(float(monthly["amount"].sum()), 2)

    return {
        "budget": budget,
        "spent": spent,
        "remaining": round(budget - spent, 2),
        "percentage_used": round((spent / budget) * 100, 2)
        if budget > 0 else 0,
        "over_budget": spent > budget
    }
