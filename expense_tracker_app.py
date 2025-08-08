import streamlit as st
from datetime import datetime
import json
import os
from collections import defaultdict

# ------------------ Expense Class ------------------
class Expense:
    def __init__(self, amount, category, description, date=None):
        self.amount = amount
        self.category = category
        self.description = description
        self.date = date or datetime.now().strftime("%Y-%m-%d")

class ExpenseTracker:
    def __init__(self, file_path='expenses.json'):
        self.file_path = file_path
        self.expenses = []
        self.load_expenses()

    def add_expense(self, amount, category, description):
        expense = Expense(amount, category, description)
        self.expenses.append(expense)
        self.save_expenses()

    def save_expenses(self):
        data = [e.__dict__ for e in self.expenses]
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=4)

    def load_expenses(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r') as f:
                data = json.load(f)
                self.expenses = [Expense(**d) for d in data]

    def delete_all_expenses(self):
        self.expenses = []
        self.save_expenses()

    def get_total_expense(self):
        return sum(e.amount for e in self.expenses)

    def get_category_wise_expense(self):
        category_totals = defaultdict(float)
        for e in self.expenses:
            category_totals[e.category] += e.amount
        return category_totals

    def get_all_expenses(self):
        return self.expenses

# ------------------ Streamlit UI ------------------
st.set_page_config(page_title="💸 Expense Tracker", page_icon="💰", layout="centered")
st.markdown("<h1 style='text-align: center; color: #4CAF50;'>💸 Expense Tracker</h1>", unsafe_allow_html=True)
st.write("Track your spending with filters, categories, and more!")

# Initialize Tracker in session state
if 'tracker' not in st.session_state:
    st.session_state.tracker = ExpenseTracker()

# Add new expense
with st.form("Add Expense"):
    amount = st.number_input("Amount (₹)", min_value=0.01, format="%.2f")
    category = st.selectbox("Category", ["Food", "Transport", "Bills", "Entertainment", "Rent", "Utilities", "Other"])
    description = st.text_input("Description")
    submitted = st.form_submit_button("Add Expense")
    if submitted:
        st.session_state.tracker.add_expense(amount, category, description)
        st.success("Expense Added!")

st.markdown("---")

# DATE FILTERS
st.subheader("📅 Filter by Date:")
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input("Start Date", value=datetime(2024, 1, 1))
with col2:
    end_date = st.date_input("End Date", value=datetime.today())

def parse_expense_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").date()

# Show filtered expenses
st.subheader("📋 Your Expenses:")

expenses = st.session_state.tracker.get_all_expenses()
filtered_expenses = [
    e for e in expenses
    if start_date <= parse_expense_date(e.date) <= end_date
]

if not filtered_expenses:
    st.info("No expenses in this date range.")
else:
    for idx, expense in enumerate(filtered_expenses):
        col1, col2, col3, col4 = st.columns([2, 2, 3, 1])
        with col1:
            st.write(f"₹{expense.amount}")
        with col2:
            st.write(expense.category)
        with col3:
            st.write(f"{expense.description} ({expense.date})")
        with col4:
            if st.button("🗑️", key=f"del_{idx}"):
                # Find index in full list to delete correctly
                full_idx = expenses.index(expense)
                del st.session_state.tracker.expenses[full_idx]
                st.session_state.tracker.save_expenses()
                st.rerun()

# Summary Section
st.markdown("---")
st.subheader("📊 Summary")
total = st.session_state.tracker.get_total_expense()
st.markdown(f"### 💰 Total Spent: ₹ {total:.2f}")

category_data = st.session_state.tracker.get_category_wise_expense()
if category_data:
    st.bar_chart(category_data)

