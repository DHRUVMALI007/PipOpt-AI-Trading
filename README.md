# 📊 PipOpt – AI Trading Strategy Backtesting & Optimization Framework

<div align="center">



### 🚀 Optimize Trading Strategies with AI-Powered Evolutionary Algorithms

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Deployed-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Mac-blue)

### 🌐 Live Demo

### **https://pipopt-ai-trading.streamlit.app/**

</div>

---

# 📖 Overview

**PipOpt** is an AI-powered trading strategy optimization framework built using **Python**. It enables traders and researchers to evaluate, optimize, and analyze algorithmic trading strategies using historical market data and generated trading signals.

Instead of manually testing hundreds of Stop Loss (SL), Take Profit (TP), and Trading Hour combinations, PipOpt automatically discovers the best parameters using advanced optimization algorithms like:

- 🧬 Genetic Algorithm (GA)
- 🐦 Particle Swarm Optimization (PSO)

The framework provides detailed performance metrics, visualizations, and reports, making it suitable for quantitative traders, researchers, and students.

---

# 🎯 Key Features

## ⚡ Fast Strategy Backtesting

- Execute thousands of trades in seconds.
- Supports BUY and SELL signals.
- Automatic trade execution.
- Realistic trade simulation.

---

## 🧬 AI Parameter Optimization

Automatically discover the optimal:

- Stop Loss
- Take Profit
- Risk Reward Ratio

using

- Genetic Algorithm (GA)
- Particle Swarm Optimization (PSO)

---

## ⏰ Trading Hours Optimization

Find the most profitable trading hours automatically.

Example:

```
Best Hours:
08:00
10:00
13:00
15:00
21:00
```

---

## 📈 Performance Analytics

PipOpt calculates professional trading metrics including:

✅ Final Balance

✅ Win Rate

✅ Profit Factor

✅ Sharpe Ratio

✅ Sortino Ratio

✅ Maximum Drawdown

✅ Total Trades

✅ Long Trade Win Rate

✅ Short Trade Win Rate

✅ Maximum Winning Streak

✅ Maximum Losing Streak

---

## 📊 Interactive Dashboard

The Streamlit application provides:

- Upload datasets
- Configure optimization
- View charts
- Compare results
- Download reports

---

# 🌐 Live Application

## Try PipOpt Online

### 👉 https://pipopt-ai-trading.streamlit.app/

No installation required.

Simply:

- Upload your datasets
- Select optimization mode
- Run optimization
- Analyze results

---

# 📂 Project Structure

```
PipOpt/
│
├── Data/
│   └── xauusd_1m.csv
│
├── Signals/
│   └── Signals.csv
│
├── Core/
│   ├── Backtester.py
│   ├── Metrics.py
│   ├── Optimizers.py
│   └── Utils.py
│
├── Streamlit/
│   └── app.py
│
├── PipOpt.py
├── PipOptRun.py
├── PipOpt_Notebook.ipynb
├── requirements.txt
└── README.md
```

---

# 📂 Required Datasets

PipOpt requires **two CSV files**.

---

## 1️⃣ Trading Signals

```
Signals/Signals.csv
```

Example

```csv
timestamp,signal_type
2025-01-01 12:00:00,BUY
2025-01-01 12:10:00,SELL
2025-01-01 12:20:00,BUY
```

---

## 2️⃣ Historical Price Data

```
Data/xauusd_1m.csv
```

Example

```csv
time,open,high,low,close
2025-01-01 12:00:00,2050.2,2051.1,2049.8,2050.5
```

> **Important:** The column names and format must exactly match the examples above.

---

# 🚀 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/PipOpt.git

cd PipOpt
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# 💻 Usage

## Backtesting

```bash
python PipOpt.py \
--mode backtest \
--signals Signals/Signals.csv \
--prices Data/xauusd_1m.csv \
--sl_usd 2.5 \
--tp_usd 5.0
```

---

## Optimize Stop Loss & Take Profit

### Genetic Algorithm

```bash
python PipOpt.py \
--mode optimize_sl_tp \
--signals Signals/Signals.csv \
--prices Data/xauusd_1m.csv \
--optimizer ga \
--metric FinalBalance \
--pop_size 50 \
--gens 20
```

---

### Particle Swarm Optimization

```bash
python PipOpt.py \
--mode optimize_sl_tp \
--signals Signals/Signals.csv \
--prices Data/xauusd_1m.csv \
--optimizer pso \
--metric ProfitFactor
```

---

## Optimize Trading Hours

```bash
python PipOpt.py \
--mode optimize_hours \
--signals Signals/Signals.csv \
--prices Data/xauusd_1m.csv \
--optimizer ga \
--metric ProfitFactor \
--num_hours 5
```

---

# 📊 Available Optimization Metrics

| Metric | Description |
|----------|-------------|
| FinalBalance | Final account balance |
| WinRate | Percentage of winning trades |
| ProfitFactor | Gross Profit / Gross Loss |
| SharpeRatio | Risk-adjusted return |
| SortinoRatio | Downside risk-adjusted return |
| MaxDrawDown | Maximum capital decline |
| TotalTrades | Number of executed trades |
| MaxRepeatedWin | Longest winning streak |
| MaxRepeatedLoss | Longest losing streak |
| LongTradesWinRate | Long trade success rate |
| ShortTradesWinRate | Short trade success rate |

---

# 🧬 Optimization Algorithms

## 🧬 Genetic Algorithm (GA)

Inspired by natural evolution.

Workflow

```
Population

↓

Selection

↓

Crossover

↓

Mutation

↓

New Generation

↓

Best Solution
```

---

## 🐦 Particle Swarm Optimization (PSO)

Inspired by bird flocking.

Each particle learns from:

- Personal Best
- Global Best

to converge toward the optimal solution.

---

# 📈 Example Workflow

```
Upload Signals

↓

Upload Price Data

↓

Choose Mode

↓

Run Backtest

↓

Optimize Parameters

↓

Analyze Metrics

↓

Download Results
```

---

# 📸 Screenshots

You can add screenshots here.

```
assets/

home.png

dashboard.png

optimization.png

results.png
```

Example

```markdown
![Home](assets/home.png)

![Optimization](assets/optimization.png)

![Results](assets/results.png)
```

---

# 📓 Jupyter Notebook

Run

```bash
jupyter notebook PipOpt_Notebook.ipynb
```

Ideal for

- Research
- Experimentation
- Data Analysis
- Educational Purposes

---

# 🔧 Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- Matplotlib
- DEAP
- PySwarms
- QuantStats

---

# 🤝 Contributing

Contributions are welcome.

1. Fork the repository

2. Create a feature branch

```
git checkout -b feature-name
```

3. Commit changes

```
git commit -m "Added new feature"
```

4. Push

```
git push origin feature-name
```

5. Create a Pull Request

---

# 🛣️ Future Roadmap

- ✅ Multi-symbol support
- ✅ Multi-timeframe optimization
- ✅ Portfolio backtesting
- ✅ Walk-forward optimization
- ✅ Monte Carlo simulation
- ✅ Risk management module
- ✅ Machine Learning-based parameter prediction
- ✅ AI Strategy Recommendation System
- ✅ Cloud report generation
- ✅ Export PDF reports

---

# 👨‍💻 Author

**Dhruv Mali**

AI / Machine Learning Developer

Portfolio:
https://dhruv-ml-engineer.netlify.app/

LinkedIn:
https://www.linkedin.com/in/dhruv-mali-b6305027a/

---

# ⭐ Support

If you found this project useful,

please ⭐ Star the repository.

It helps others discover the project and motivates future development.

---

# 📜 License

This project is licensed under the **MIT License**.
