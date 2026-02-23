import pandas as pd
from utils.db_helper import get_db_connection
from datetime import datetime, timedelta
import json

def get_expenses_df(user_id, months=12):
    """Get expenses as pandas DataFrame for the last N months."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Get expenses from the last N months
    start_date = (datetime.now() - timedelta(days=months*30)).strftime('%Y-%m-%d')
    cursor.execute('SELECT * FROM expenses WHERE user_id = ? AND date >= ? ORDER BY date',
                   (user_id, start_date))
    expenses = cursor.fetchall()
    conn.close()

    df = pd.DataFrame(expenses, columns=['expense_id', 'user_id', 'amount', 'category', 'date', 'note'])
    df['date'] = pd.to_datetime(df['date'])
    return df

def get_category_data(user_id, months=12):
    """Get data for pie chart: category-wise spending."""
    df = get_expenses_df(user_id, months)
    if df.empty:
        return {}
    category_sum = df.groupby('category')['amount'].sum().to_dict()
    return category_sum

def get_monthly_data(user_id, months=12):
    """Get data for bar chart: monthly spending."""
    df = get_expenses_df(user_id, months)
    if df.empty:
        return {}
    df['month'] = df['date'].dt.to_period('M')
    monthly_sum = df.groupby('month')['amount'].sum().to_dict()
    # Convert Period to string
    monthly_sum = {str(k): v for k, v in monthly_sum.items()}
    return monthly_sum

def get_trend_data(user_id, months=12):
    """Get data for line chart: spending trends over time."""
    df = get_expenses_df(user_id, months)
    if df.empty:
        return {}
    df['month'] = df['date'].dt.to_period('M')
    trend = df.groupby('month')['amount'].sum().reset_index()
    trend['month'] = trend['month'].astype(str)
    return trend.to_dict('records')

def export_to_csv(user_id):
    """Export expenses to CSV."""
    df = get_expenses_df(user_id, 120)  # Last 10 years
    if df.empty:
        return None
    df = df[['amount', 'category', 'date', 'note']]
    csv_data = df.to_csv(index=False)
    return csv_data