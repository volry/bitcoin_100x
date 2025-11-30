# Bitcoin 100x Strategy Backtester

A Streamlit application to backtest a Bitcoin accumulation strategy.

## Strategy
*   **Entry**: Buy when price drops X% (default 50%) from All-Time High (ATH).
*   **Stop Loss**: 1% stop loss to protect capital.
*   **Re-entry**: Re-enter if price drops another X% after a stop loss.
*   **Sizing**: 1% of capital per trade.

## Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

Run the Streamlit app:
```bash
streamlit run app.py
```

The application should open automatically in your default web browser. If not, open [http://localhost:8501](http://localhost:8501) manually.

Adjust parameters in the sidebar and click "Run Backtest".

## Files
*   `app.py`: Main application.
*   `strategy.py`: Strategy logic using `backtesting.py`.
*   `data_loader.py`: Data fetching module.
