import streamlit as st
import pandas as pd
from backtesting import Backtest
from data_loader import get_bitcoin_data
from strategy import BitcoinStrategy

st.set_page_config(page_title="Bitcoin 100x Strategy", layout="wide")

st.title("Bitcoin Accumulation Strategy Backtester")

# Sidebar Parameters
st.sidebar.header("Strategy Parameters")

ath_drop_pct = st.sidebar.slider(
    "ATH Drop % (Entry Signal)", 
    min_value=0.1, max_value=0.9, value=0.5, step=0.05,
    help="Buy when price is this % below All-Time High."
)

stop_loss_pct = st.sidebar.slider(
    "Stop Loss %", 
    min_value=0.005, max_value=0.10, value=0.01, step=0.005,
    help="Stop loss percentage per trade."
)

reentry_drop_pct = st.sidebar.slider(
    "Re-entry Drop % (After Stop)", 
    min_value=0.005, max_value=0.10, value=0.01, step=0.005,
    help="How much further price must drop after a stop loss to re-enter."
)

risk_per_trade_pct = st.sidebar.slider(
    "Capital per Trade %", 
    min_value=0.01, max_value=1.0, value=0.01, step=0.01,
    help="Percentage of current equity to risk/invest per trade."
)

initial_capital = st.sidebar.number_input("Initial Capital ($)", value=1000000, step=10000)
st.sidebar.info("Note: High capital is recommended to avoid fractional share rounding issues in backtesting.")

# Main Execution
if st.button("Run Backtest"):
    with st.spinner("Fetching Data..."):
        data = get_bitcoin_data()
    
    st.success(f"Loaded {len(data)} days of Bitcoin data.")
    
    # Configure Strategy
    # We pass parameters as class attributes. 
    # Backtesting.py allows passing params to Backtest.run() or setting them on the class.
    # Setting on class is easier for dynamic updates if we don't want to mess with kwargs.
    
    BitcoinStrategy.ath_drop_pct = ath_drop_pct
    BitcoinStrategy.stop_loss_pct = stop_loss_pct
    BitcoinStrategy.reentry_drop_pct = reentry_drop_pct
    BitcoinStrategy.risk_per_trade_pct = risk_per_trade_pct
    
    # We use finalize_trades=True to ensure open trades at the end are closed and counted in stats/Win Rate.
    # Otherwise, a long-term hold might not show up in Win Rate.
    try:
        bt = Backtest(data, BitcoinStrategy, cash=initial_capital, commission=0.001, finalize_trades=True)
    except TypeError:
        # Fallback for older versions if any, though verify_strategy confirmed it works.
        bt = Backtest(data, BitcoinStrategy, cash=initial_capital, commission=0.001)
    
    with st.spinner("Running Backtest..."):
        stats = bt.run()
        
    # Display Stats
    st.header("Backtest Results")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Return [%]", f"{stats['Return [%]']:.2f}%")
    col2.metric("Buy & Hold Return [%]", f"{stats['Buy & Hold Return [%]']:.2f}%")
    col3.metric("Max Drawdown [%]", f"{stats['Max. Drawdown [%]']:.2f}%")
    col4.metric("Win Rate [%]", f"{stats['Win Rate [%]']:.2f}%")
    
    st.subheader("Equity Curve")
    st.line_chart(stats['_equity_curve']['Equity'])
    
    st.subheader("Trades")
    st.dataframe(stats['_trades'])
    
    # Detailed Stats
    with st.expander("Full Statistics"):
        st.text(str(stats))
    
    # Plotting (Backtesting.py plot is HTML, Streamlit can render HTML)
    # bt.plot() opens a browser. We want to embed it.
    # bt.plot(open_browser=False) returns a filename? No, it returns None but saves file.
    # Actually, we can't easily embed the full interactive bokeh plot from backtesting.py in Streamlit 
    # without some hacks (reading the HTML file).
    # For now, the equity curve and trade list are good enough. 
    # If user wants the full plot, we can try to render it.
    
    # Optional: Try to render the plot
    # try:
    #     from bokeh.plotting import figure
    #     # Backtesting.py uses Bokeh. 
    #     # bt.plot(open_browser=False, filename='plot.html')
    #     # with open('plot.html', 'r') as f:
    #     #     html = f.read()
    #     # st.components.v1.html(html, height=800, scrolling=True)
    # except Exception as e:
    #     st.warning(f"Could not render interactive plot: {e}")

