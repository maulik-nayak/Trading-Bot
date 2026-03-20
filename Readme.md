# Malum Swing Trading Analyst

A modular, automated quantitative trading pipeline designed for swing trading. This system integrates fundamental filtering, momentum analysis, and portfolio management to generate a weekly "Paper Trading" ledger.



## 🚀 Features
* **Multi-Phase Pipeline**: A structured 5-step process from data ingestion to portfolio tracking.
* **Fundamental Filtering**: Filters a broad universe of stocks based on core financial health.
* **Momentum Strategy**: Identifies top-performing assets using technical momentum indicators.
* **Automated Risk Management**: Calculates position sizing and share counts based on account capital.
* **Virtual Broker**: A built-in paper trading execution engine that logs trades to a local ledger without requiring a live brokerage API.
* **Backtesting Lab**: Includes a dedicated environment for testing strategies against historical data.

## 📂 Project Structure
* **`Auto_Quant_System.py`**: The master orchestrator that runs the entire end-to-end pipeline.
* **`Live_Paper_Trading/`**: Contains the core logic phases:
    * `Phase_1_Fundamentals.py`: Stock universe selection.
    * `Phase_2_Momentum.py`: Strategy-specific ranking.
    * `Phase_3_Portfolio.py`: Position sizing and order generation.
    * `Phase_4_PaperBroker.py`: Virtual trade execution and ledger management.
    * `Phase_5_PortfolioManager.py`: Performance tracking and dashboarding.
* **`Backtesting_Lab/`**: Tools for historical performance validation.

## 🛠️ Installation & Setup

1.  **Clone the repository**:
    ```bash
    git clone <your-repo-url>
    cd malum-swing-trading-analyst
    ```

2.  **Install Dependencies**:
    The project requires Python 3.x and the following libraries:
    ```bash
    pip install -r requirements.txt
    ```
    *Dependencies include `yfinance`, `pandas`, and `requests`.*

3.  **Configuration**:
    * Ensure your account capital is set in `Phase_3_Portfolio.py` (Default is 100,000).
    * Secure your environment by creating a `.env` file for any future API integrations (the system is already configured to ignore `.env` files).

## 📈 Usage
To run the full automated analysis and update your virtual ledger, execute the main system script:

```bash
python Live_Paper_Trading/Auto_Quant_System.py
```

This will trigger the full sequence, generate `Final_Orders.csv`, and automatically update your `Virtual_Ledger.csv`.

## 🛡️ Security & Privacy
* **Local Data**: All trade logs and orders are stored locally in CSV format.
* **Git Protection**: The `.gitignore` is pre-configured to exclude environment variables (`.env`), virtual environments (`.venv`), and Python cache files to prevent accidental leaks of sensitive data.

## ⚖️ License
This project is for educational and paper-trading purposes only. Use at your own risk.