import streamlit as st
import plotly.express as px
from datetime import date

from expense import Expense, CATEGORIES
from database import ExpenseDatabase
from analytics import (
    expenses_to_dataframe,
    filter_expenses,
    spending_summary,
    spending_by_category,
    monthly_spending,
    budget_status
)


st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

db = ExpenseDatabase()

st.title("Personal Expense Tracker")
st.caption("Track expenses, manage budgets, and analyze spending.")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Expense", "Manage Expenses", "Monthly Budget"]
)

expenses = db.get_expenses()
df = expenses_to_dataframe(expenses)


# DASHBOARD

if page == "Dashboard":

    st.header("Spending Overview")

    with st.sidebar:
        st.subheader("Filters")

        start_date = st.date_input(
            "Start date",
            value=None
        )

        end_date = st.date_input(
            "End date",
            value=None
        )

        categories = st.multiselect(
            "Categories",
            CATEGORIES
        )

    if start_date and end_date and start_date > end_date:
        st.error("Start date must be before end date.")
        st.stop()

    filtered = filter_expenses(
        df, start_date, end_date, categories
    )

    summary = spending_summary(filtered)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Spending",
        f"${summary['total_spending']:,.2f}"
    )

    col2.metric(
        "Transactions",
        summary["transaction_count"]
    )

    col3.metric(
        "Average Expense",
        f"${summary['average_expense']:,.2f}"
    )

    col4.metric(
        "Largest Expense",
        f"${summary['largest_expense']:,.2f}"
    )

    if filtered.empty:
        st.info("No expenses match the selected filters.")

    else:
        col1, col2 = st.columns(2)

        category_data = spending_by_category(filtered)

        with col1:
            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                title="Spending by Category",
                hole=0.4
            )

            st.plotly_chart(fig, width="stretch")

        with col2:
            monthly_data = monthly_spending(filtered)

            fig = px.bar(
                monthly_data,
                x="month",
                y="amount",
                title="Monthly Spending",
                labels={
                    "month": "Month",
                    "amount": "Spending ($)"
                }
            )

            st.plotly_chart(fig, width="stretch")

        st.subheader("Transactions")

        st.dataframe(
            filtered.drop(columns=["id"]),
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download Expenses as CSV",
            filtered.to_csv(index=False),
            file_name="expenses.csv",
            mime="text/csv"
        )


# ADD EXPENSE

elif page == "Add Expense":

    st.header("Add a New Expense")

    with st.form("add_expense_form", clear_on_submit=True):

        description = st.text_input("Description")

        amount = st.number_input(
            "Amount ($)",
            min_value=0.01,
            value=1.00,
            step=0.01,
            format="%.2f"
        )

        category = st.selectbox(
            "Category",
            CATEGORIES
        )

        expense_date = st.date_input(
            "Transaction Date",
            value=date.today()
        )

        submitted = st.form_submit_button("Save Expense")

        if submitted:
            try:
                expense = Expense(
                    description=description,
                    amount=amount,
                    category=category,
                    expense_date=expense_date.isoformat()
                )

                db.add_expense(expense)

                st.success("Expense added successfully.")

            except ValueError as error:
                st.error(str(error))


# MANAGE EXPENSES

elif page == "Manage Expenses":

    st.header("Manage Expenses")

    if not expenses:
        st.info("No expenses have been recorded.")

    else:
        expense_map = {
            expense.id: expense
            for expense in expenses
        }

        selected_id = st.selectbox(
            "Select an expense",
            options=list(expense_map.keys()),
            format_func=lambda expense_id: (
                f"{expense_map[expense_id].expense_date} | "
                f"{expense_map[expense_id].description} | "
                f"${expense_map[expense_id].amount:,.2f}"
            )
        )

        selected = expense_map[selected_id]

        with st.form(f"edit_expense_{selected_id}"):

            description = st.text_input(
                "Description",
                value=selected.description
            )

            amount = st.number_input(
                "Amount ($)",
                min_value=0.01,
                value=selected.amount,
                step=0.01,
                format="%.2f"
            )

            category = st.selectbox(
                "Category",
                CATEGORIES,
                index=CATEGORIES.index(selected.category)
            )

            expense_date = st.date_input(
                "Transaction Date",
                value=date.fromisoformat(selected.expense_date)
            )

            if st.form_submit_button("Update Expense"):
                try:
                    updated = Expense(
                        id=selected.id,
                        description=description,
                        amount=amount,
                        category=category,
                        expense_date=expense_date.isoformat()
                    )

                    if db.update_expense(updated):
                        st.session_state["message"] = (
                            "Expense updated successfully."
                        )
                        st.rerun()

                except ValueError as error:
                    st.error(str(error))

        st.divider()

        confirm = st.checkbox(
            "Confirm permanent deletion",
            key=f"delete_{selected_id}"
        )

        if st.button(
            "Delete Expense",
            disabled=not confirm
        ):
            if db.delete_expense(selected.id):
                st.session_state["message"] = (
                    "Expense deleted successfully."
                )
                st.rerun()

    if "message" in st.session_state:
        st.success(st.session_state.pop("message"))


# MONTHLY BUDGET

elif page == "Monthly Budget":

    st.header("Monthly Budget")

    selected_date = st.date_input(
        "Select budget month",
        value=date.today()
    )

    month = selected_date.strftime("%Y-%m")

    existing_budget = db.get_budget(month)

    with st.form(f"budget_form_{month}"):

        budget = st.number_input(
            "Monthly Budget ($)",
            min_value=0.01,
            value=existing_budget or 1000.00,
            step=50.00,
            format="%.2f"
        )

        if st.form_submit_button("Save Budget"):
            try:
                db.set_budget(month, budget)
                st.success("Budget saved successfully.")

            except ValueError as error:
                st.error(str(error))

    current_budget = db.get_budget(month)

    if current_budget is not None:

        status = budget_status(
            df, month, current_budget
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Monthly Budget",
            f"${status['budget']:,.2f}"
        )

        col2.metric(
            "Amount Spent",
            f"${status['spent']:,.2f}"
        )

        col3.metric(
            "Remaining Budget",
            f"${status['remaining']:,.2f}"
        )

        st.progress(
            min(status["percentage_used"] / 100, 1.0)
        )

        st.write(
            f"{status['percentage_used']:.1f}% of budget used"
        )

        if status["over_budget"]:
            st.error("You have exceeded your monthly budget.")

        elif status["percentage_used"] >= 80:
            st.warning("You are approaching your budget limit.")

        else:
            st.success("You are within your monthly budget.")

    else:
        st.info("Set a budget to begin tracking monthly spending.")
