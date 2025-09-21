import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector

# -------------------------------------------------
# MySQL Connection
# -------------------------------------------------
def get_mysql_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="aravindnew"
        )
        return conn
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        st.stop()

# -------------------------------------------------
# Custom CSS
# -------------------------------------------------
st.markdown("""
<style>
/* Gradient headers */
h1, h2, h3 {
    background: -webkit-linear-gradient(45deg, #36D1DC, #5B86E5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* Streamlit table styling */
[data-testid="stDataFrame"] {
    border: 1px solid #eee;
    border-radius: 8px;
}

/* Sidebar gradient */
[data-testid="stSidebar"] {
    background: linear-gradient(to bottom, #5B86E5, #36D1DC);
    color: white;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# Sidebar Navigation
# -------------------------------------------------
title_selection = st.sidebar.radio(
    'Select Option', [
        'Top 10 Volatility', 
        'Top 5 Cumulative Returns', 
        'Sector Based Performance',
        'Stock Correlation Matrix',
        'Top Gainers and Losers Monthly'
    ], index=0
)

# -------------------------------------------------
# 1. Top 10 Volatility
# -------------------------------------------------
if title_selection == 'Top 10 Volatility':
    st.markdown("## 📊 Top 10 Most Volatile Stocks")
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        query = "SELECT ticker, Volatility FROM top10_volatility ORDER BY Volatility DESC LIMIT 10"
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        top10_vol = pd.DataFrame(rows, columns=["Ticker", "Volatility"])

        if top10_vol.empty:
            st.warning("No data available.")
        else:
            fig, ax = plt.subplots(figsize=(12,6))
            sns.barplot(
                x='Ticker', y='Volatility', 
                data=top10_vol, 
                palette=sns.color_palette("Reds_r", n_colors=10), 
                ax=ax
            )
            ax.set_title("Top 10 Most Volatile Stocks Over the Past Year", fontsize=16, color="#333")
            ax.set_xlabel("Stock Ticker")
            ax.set_ylabel("Volatility (Std. Dev of Daily Returns)")
            plt.xticks(rotation=45)
            sns.despine()
            st.pyplot(fig)
            st.dataframe(top10_vol.style.background_gradient(cmap='Reds'))
    except Exception as e:
        st.error(f"Error fetching data: {e}")

# -------------------------------------------------
# 2. Top 5 Cumulative Returns
# -------------------------------------------------
elif title_selection == 'Top 5 Cumulative Returns':
    st.markdown("## 📊 Top 5 Cumulative Returns")
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        query = """
            SELECT ticker, close, date, high, low, month, open, volume 
            FROM top5_cumulative_returns
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        df = pd.DataFrame(rows, columns=["ticker", "close", "date", "high", "low", "month", "open", "volume"])
        if df.empty:
            st.warning("No data available.")
        else:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df = df.dropna(subset=["date", "close"])
            df = df.sort_values(by=["ticker", "date"])
            df["cumulative_return"] = df.groupby("ticker")["close"].transform(
                lambda x: x / x.iloc[0] - 1 if x.iloc[0] != 0 else 0
            )

            fig, ax = plt.subplots(figsize=(12,6))
            for ticker, grp in df.groupby("ticker"):
                ax.plot(grp["date"], grp["cumulative_return"], label=ticker, linewidth=2)
            ax.set_title("📈 Cumulative Return Over Time (by Ticker)", fontsize=16)
            ax.set_xlabel("Date")
            ax.set_ylabel("Cumulative Return")
            ax.legend()
            plt.xticks(rotation=45)
            plt.grid(alpha=0.3)
            st.pyplot(fig)
            st.dataframe(df.style.background_gradient(cmap='Greens'))
    except Exception as e:
        st.error(f"Error fetching cumulative returns: {e}")

# -------------------------------------------------
# 3. Sector Based Performance
# -------------------------------------------------
elif title_selection == 'Sector Based Performance':
    st.markdown("## 📊 Sector Based Performance")
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT sector, yearly_return FROM sector_performance_overall")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        sector_perf = pd.DataFrame(rows, columns=["sector", "yearly_return"])
        if sector_perf.empty:
            st.warning("No sector performance data available.")
        else:
            fig, ax = plt.subplots(figsize=(12,6))
            sns.barplot(
                x="sector", y="yearly_return", 
                data=sector_perf, 
                palette=sns.color_palette("Blues_r", n_colors=len(sector_perf)),
                ax=ax
            )
            ax.set_title("Average Yearly Return by Sector", fontsize=16)
            ax.set_xlabel("Sector")
            ax.set_ylabel("Average Yearly Return")
            plt.xticks(rotation=45)
            sns.despine()
            st.pyplot(fig)
            st.dataframe(sector_perf.style.background_gradient(cmap='Blues'))
    except Exception as e:
        st.error(f"Error fetching sector performance: {e}")

# -------------------------------------------------
# 4. Stock Correlation Matrix
# -------------------------------------------------
elif title_selection == 'Stock Correlation Matrix':
    st.markdown("## 📊 Stock Correlation Matrix")
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM stock_correlation_matrix")
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        cursor.close()
        conn.close()

        df = pd.DataFrame(rows, columns=columns)
        df_numeric = df.apply(pd.to_numeric, errors='coerce').dropna(axis=1, how='all')

        if df_numeric.empty:
            st.warning("No numeric data available to compute correlation matrix.")
        else:
            corr_matrix = df_numeric.corr()
            fig, ax = plt.subplots(figsize=(15,12))
            sns.heatmap(corr_matrix, cmap="coolwarm", annot=True, fmt=".2f", ax=ax, linewidths=0.5)
            ax.set_title("Stock Correlation Matrix", fontsize=16)
            st.pyplot(fig)
            st.dataframe(corr_matrix.style.background_gradient(cmap='coolwarm'))
    except Exception as e:
        st.error(f"Error fetching stock correlation data: {e}")

# -------------------------------------------------
# 5. Top Gainers and Losers Monthly
# -------------------------------------------------
elif title_selection == 'Top Gainers and Losers Monthly':
    st.markdown("## 📊 Top Gainers and Losers Monthly")
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        query = "SELECT Ticker, month, first, last, pct_change, type FROM top_gainers_losers_monthly"
        cursor.execute(query)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        cursor.close()
        conn.close()

        df = pd.DataFrame(rows, columns=columns)
        if df.empty:
            st.warning("No monthly gainers/losers data available.")
        else:
            df['month_dt'] = pd.to_datetime(df['month'], format='%Y-%m', errors='coerce')
            df = df.dropna(subset=['month_dt'])

            month_dt = st.selectbox("Select Month", sorted(df['month_dt'].unique()))
            month_data = df[df['month_dt'] == month_dt]

            gainers = month_data[month_data['type'] == 'gainer'].sort_values(by='pct_change', ascending=False).head(5)
            losers = month_data[month_data['type'] == 'loser'].sort_values(by='pct_change').head(5)

            gainers['pct_change_num'] = gainers['pct_change']
            losers['pct_change_num'] = losers['pct_change']

            gainers['pct_change'] = gainers['pct_change'].map("{:.2f}%".format)
            losers['pct_change'] = losers['pct_change'].map("{:.2f}%".format)

            fig, (g_ax, l_ax) = plt.subplots(1, 2, figsize=(16,6))
            sns.barplot(x='pct_change_num', y='Ticker', data=gainers, ax=g_ax, palette='Greens_r')
            g_ax.set_title(f"Top 5 Gainers - {month_dt.strftime('%Y-%m')}")
            g_ax.set_xlabel('% Change')
            g_ax.set_ylabel('Ticker')

            sns.barplot(x='pct_change_num', y='Ticker', data=losers, ax=l_ax, palette='Reds_r')
            l_ax.set_title(f"Top 5 Losers - {month_dt.strftime('%Y-%m')}")
            l_ax.set_xlabel('% Change')
            l_ax.set_ylabel('Ticker')

            plt.tight_layout()
            st.pyplot(fig)

            st.subheader("Gainers Table")
            st.dataframe(gainers.drop(columns='pct_change_num').style.background_gradient(cmap='Greens'))
            st.subheader("Losers Table")
            st.dataframe(losers.drop(columns='pct_change_num').style.background_gradient(cmap='Reds'))
    except Exception as e:
        st.error(f"Error fetching top gainers/losers: {e}")
