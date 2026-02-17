import streamlit as st
import pandas as pd
import plotly.express as px

#  SETUP PAGE CONFIGURATION 
st.set_page_config(page_title="Personal Finance Dashboard", page_icon="💰", layout="wide")

st.title("My Personal Finance Dashboard")
st.markdown("Upload your bank statement (CSV) to see where your money is going.")

st.sidebar.header("Upload Data")
uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type=["csv"])


def categorize_transaction(description):
    """
    Simple rule-based logic to assign categories based on keywords.
    """
    description = str(description).lower()
    if 'zomato' in description or 'swiggy' in description or 'starbucks' in description:
        return 'Food & Dining'
    elif 'uber' in description or 'ola' in description or 'petrol' in description:
        return 'Travel'
    elif 'amazon' in description or 'flipkart' in description or 'shopping' in description:
        return 'Shopping'
    elif 'rent' in description or 'wifi' in description or 'netflix' in description:
        return 'Utilities & Bills'
    elif 'salary' in description or 'credit' in description:
        return 'Income'
    else:
        return 'Others'

# MAIN APP LOGIC 
if uploaded_file is not None:
   
    df = pd.read_csv(uploaded_file)
   
    df['Date'] = pd.to_datetime(df['Date'], format='%d-%m-%Y', dayfirst=True)
    
    df['Category'] = df['Description'].apply(categorize_transaction)
    
    df['Amount'] = pd.to_numeric(df['Amount'])

    # Assuming 'Credit' is Income and 'Debit' is Expense in the CSV 'Type' column
    income_df = df[df['Type'] == 'Credit']
    expense_df = df[df['Type'] == 'Debit']

    total_income = income_df['Amount'].sum()
    total_expense = expense_df['Amount'].sum()
    savings = total_income - total_expense

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"₹ {total_income:,.2f}")
    col2.metric("Total Expense", f"₹ {total_expense:,.2f}", delta_color="inverse")
    col3.metric("Remaining Savings", f"₹ {savings:,.2f}")

    st.divider()

    # VISUALIZATIONS

    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.subheader("Expense Breakdown by Category")
        
        category_spending = expense_df.groupby('Category')['Amount'].sum().reset_index()
        
        fig_pie = px.pie(category_spending, values='Amount', names='Category', hole=0.4, 
                         color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_chart2:
        st.subheader(" Daily Spending Trend")
        
        daily_trend = expense_df.sort_values('Date')
        
        fig_bar = px.bar(daily_trend, x='Date', y='Amount', color='Category', 
                         title="Expenses Day by Day")
        st.plotly_chart(fig_bar, use_container_width=True)

    # DATA TABLE
    st.subheader("Recent Transactions")
    st.dataframe(df.sort_values(by='Date', ascending=False), use_container_width=True)

else:
    st.info("Hey! Please upload a CSV file from the sidebar to get started.")
    st.write("Don't have a file? Create a CSV named `finance_data.csv` with columns: Date, Description, Amount, Type")