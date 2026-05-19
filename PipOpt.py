import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from deap import base, creator, tools, algorithms
import random
import operator
import argparse


# ── Register DEAP types once, safely ─────────────────────────────────────────
# FIX 1: Old code used try/except AttributeError which never triggered because
# DEAP raises RuntimeWarning (not AttributeError) on duplicate registration.
# Result: every page load re-registered all classes and spammed 50+ warnings.
# Fix: check hasattr() before creating — zero warnings, no performance hit.
if not hasattr(creator, "FitnessMax"):
    creator.create("FitnessMax", base.Fitness, weights=(1.0,))
if not hasattr(creator, "Individual"):
    creator.create("Individual", list, fitness=creator.FitnessMax)
if not hasattr(creator, "HoursIndividual"):
    creator.create("HoursIndividual", list, fitness=creator.FitnessMax)
if not hasattr(creator, "Particle"):
    creator.create("Particle", list, fitness=creator.FitnessMax,
                   speed=list, smin=None, smax=None, best=None)
if not hasattr(creator, "HoursParticle"):
    creator.create("HoursParticle", list, fitness=creator.FitnessMax,
                   speed=list, smin=None, smax=None, best=None)


class PipOpt:
    """
    Backtesting, visualisation and parameter optimisation for trading strategies.
    Supports Genetic Algorithm (GA) and Particle Swarm Optimisation (PSO).
    """

    def __init__(self, signals_df, price_df, stoploss_usd=2.0, takeprofit_usd=2.0,
                 position_size=0.05, account_balance=1000, contract_size=100,
                 long_labels=None, short_labels=None, trading_hours=None):

        if long_labels  is None: long_labels  = ['BUY',  'LONG']
        if short_labels is None: short_labels = ['SELL', 'SHORT']
        if trading_hours is None: trading_hours = list(range(24))

        self.stoploss_usd    = stoploss_usd
        self.takeprofit_usd  = takeprofit_usd
        self.position_size   = position_size
        self.account_balance = account_balance
        self.contract_size   = contract_size
        self.long_labels     = [l.upper() for l in long_labels]
        self.short_labels    = [l.upper() for l in short_labels]
        self.trading_hours   = trading_hours

        self.signals = signals_df.copy()
        self.prices  = price_df.copy()

        self.signals['timestamp'] = pd.to_datetime(self.signals['timestamp'])
        self.prices['time']       = pd.to_datetime(self.prices['time'])
        self.prices = self.prices.set_index('time').sort_index()

        self.trades_df = pd.DataFrame()
        self.metrics   = {}

    # ═════════════════════════════════════════════════════════════════════════
    #  BACKTEST
    # ═════════════════════════════════════════════════════════════════════════
    def run_backtest(self):
        trades = []
        current_balance = self.account_balance

        filtered_signals = self.signals[
            self.signals['timestamp'].dt.hour.isin(self.trading_hours)
        ]

        for _, row in filtered_signals.iterrows():
            signal_time = row['timestamp']
            raw_signal  = str(row['signal_type']).upper()

            if raw_signal in self.long_labels:
                signal_type = 'BUY'
            elif raw_signal in self.short_labels:
                signal_type = 'SELL'
            else:
                continue

            if signal_time not in self.prices.index:
                continue

            entry_price = self.prices.loc[signal_time, 'open']

            if signal_type == 'BUY':
                sl_price = entry_price - self.stoploss_usd
                tp_price = entry_price + self.takeprofit_usd
            else:
                sl_price = entry_price + self.stoploss_usd
                tp_price = entry_price - self.takeprofit_usd

            future_prices = self.prices.loc[signal_time:].iloc[1:]
            exit_price = None
            outcome    = 'CLOSE'

            if not future_prices.empty:
                for _, p in future_prices.iterrows():
                    low  = p['low']
                    high = p['high']
                    if signal_type == 'BUY':
                        if low <= sl_price:
                            exit_price = sl_price; outcome = 'SL'; break
                        elif high >= tp_price:
                            exit_price = tp_price; outcome = 'TP'; break
                    else:
                        if high >= sl_price:
                            exit_price = sl_price; outcome = 'SL'; break
                        elif low <= tp_price:
                            exit_price = tp_price; outcome = 'TP'; break

            if exit_price is None:
                exit_price = self.prices.loc[signal_time:, 'close'].iloc[-1]

            if signal_type == 'BUY':
                profit = (exit_price - entry_price) * self.position_size * self.contract_size
            else:
                profit = (entry_price - exit_price) * self.position_size * self.contract_size

            current_balance += profit

            trades.append({
                'timestamp':       signal_time,
                'signal':          signal_type,
                'entry_price':     entry_price,
                'exit_price':      exit_price,
                'outcome':         outcome,
                'profit':          profit,
                'account_balance': current_balance,
                'sl_price':        sl_price,
                'tp_price':        tp_price,
            })

        # FIX 4: Set timestamp as index so all Streamlit charts show correct
        # time on x-axis instead of integer trade numbers.
        self.trades_df = pd.DataFrame(trades)
        if not self.trades_df.empty:
            self.trades_df = self.trades_df.set_index('timestamp')

        self._calculate_metrics()
        return self.trades_df, self.metrics

    # ═════════════════════════════════════════════════════════════════════════
    #  METRICS
    # ═════════════════════════════════════════════════════════════════════════
    def _calculate_metrics(self):
        trades_df = self.trades_df
        zero = {k: 0 for k in [
            'WinRate', 'SharpeRatio', 'SortinoRatio', 'ProfitFactor',
            'MaxDrawDown', 'MaxRepeatedLoss', 'MaxRepeatedWin',
            'LongTradesWinRate', 'ShortTradesWinRate',
            'FinalBalance', 'TotalProfit', 'TotalTrades',
        ]}
        if trades_df.empty:
            self.metrics = zero
            return

        returns    = trades_df['profit']
        num_trades = len(returns)
        win_trades = returns[returns > 0]
        loss_trades = returns[returns <= 0]

        win_rate      = len(win_trades) / num_trades
        std_ret       = returns.std()
        sharpe_ratio  = (returns.mean() / std_ret * np.sqrt(252)) if std_ret != 0 else 0
        down_std      = returns[returns < 0].std()
        sortino_ratio = (returns.mean() / down_std * np.sqrt(252)) if down_std != 0 else 0
        gross_loss    = -loss_trades.sum()
        profit_factor = (win_trades.sum() / gross_loss) if gross_loss != 0 else np.inf

        equity_curve = trades_df['account_balance']
        rolling_max  = equity_curve.cummax()
        max_drawdown = (rolling_max - equity_curve).max()

        streak = 0
        max_win_streak  = 0
        max_loss_streak = 0
        for p in returns:
            if p > 0:
                streak = streak + 1 if streak > 0 else 1
            elif p < 0:
                streak = streak - 1 if streak < 0 else -1
            else:
                streak = 0
            max_win_streak  = max(max_win_streak,  streak if streak > 0 else 0)
            max_loss_streak = min(max_loss_streak, streak if streak < 0 else 0)

        long_trades  = trades_df[trades_df['signal'] == 'BUY']
        short_trades = trades_df[trades_df['signal'] == 'SELL']
        long_wr  = (len(long_trades[long_trades['profit'] > 0])  / len(long_trades))  if len(long_trades)  > 0 else 0
        short_wr = (len(short_trades[short_trades['profit'] > 0]) / len(short_trades)) if len(short_trades) > 0 else 0

        final_balance = equity_curve.iloc[-1]

        # FIX 3: Added TotalProfit = FinalBalance - StartingBalance so the UI
        # can show actual net P&L without guessing the starting balance.
        total_profit = final_balance - self.account_balance

        self.metrics = {
            'WinRate':            win_rate,
            'SharpeRatio':        sharpe_ratio,
            'SortinoRatio':       sortino_ratio,
            'ProfitFactor':       profit_factor,
            'MaxDrawDown':        max_drawdown,
            'MaxRepeatedLoss':    -max_loss_streak,
            'MaxRepeatedWin':     max_win_streak,
            'LongTradesWinRate':  long_wr,
            'ShortTradesWinRate': short_wr,
            'FinalBalance':       final_balance,
            'TotalProfit':        total_profit,   # NEW
            'StartingBalance':    self.account_balance,  # NEW
            'TotalTrades':        num_trades,
        }

    # ═════════════════════════════════════════════════════════════════════════
    #  PLOT
    # ═════════════════════════════════════════════════════════════════════════
    def plot_equity_curve(self):
        if self.trades_df.empty:
            print("No trades to plot.")
            return
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=self.trades_df.index,
            y=self.trades_df['account_balance'],
            mode='lines', name='Equity Curve',
            line=dict(color='lightgreen', width=2),
        ))
        y_min = self.trades_df['account_balance'].min()
        y_max = self.trades_df['account_balance'].max()
        buf   = (y_max - y_min) * 0.05
        fig.update_layout(
            title_text='Equity Curve', xaxis_title='Date',
            yaxis_title='Account Balance (USD)',
            template='plotly_dark', hovermode='x unified',
            yaxis=dict(range=[y_min - buf, y_max + buf]),
        )
        fig.show()

    # ═════════════════════════════════════════════════════════════════════════
    #  OPTIMISER WRAPPERS
    # ═════════════════════════════════════════════════════════════════════════
    def run_optimizer(self, optimizer_type, optimize_metric='FinalBalance',
                      pop_size=20, gens=10, sl_bounds=(0.1, 10), tp_bounds=(0.1, 20),
                      mut_prob=0.2, cx_prob=0.5, w=0.5, c1=2.0, c2=2.0):
        if optimizer_type == 'ga':
            return self.run_genetic_optimization(
                optimize_metric, pop_size, gens, mut_prob, cx_prob, sl_bounds, tp_bounds)
        elif optimizer_type == 'pso':
            return self.run_pso_optimization(
                optimize_metric, pop_size, gens, sl_bounds, tp_bounds, w, c1, c2)
        raise ValueError("optimizer_type must be 'ga' or 'pso'.")

    def run_hours_optimizer(self, optimizer_type, sl_value, tp_value,
                            optimize_metric='FinalBalance', pop_size=20, gens=10,
                            mut_prob=0.2, cx_prob=0.5, num_hours=4, w=0.5, c1=2.0, c2=2.0):
        if optimizer_type == 'ga':
            return self.run_genetic_hours_optimization(
                sl_value, tp_value, optimize_metric, pop_size, gens, mut_prob, cx_prob, num_hours)
        elif optimizer_type == 'pso':
            return self.run_pso_hours_optimization(
                sl_value, tp_value, optimize_metric, pop_size, gens, num_hours, w, c1, c2)
        raise ValueError("optimizer_type must be 'ga' or 'pso'.")

    # ═════════════════════════════════════════════════════════════════════════
    #  GA — SL / TP
    # ═════════════════════════════════════════════════════════════════════════
    def run_genetic_optimization(self, optimize_metric='FinalBalance', pop_size=20,
                                 gens=10, mut_prob=0.2, cx_prob=0.5,
                                 sl_bounds=(0.1, 10), tp_bounds=(0.1, 20)):
        toolbox = base.Toolbox()
        toolbox.register("attr_sl", random.uniform, sl_bounds[0], sl_bounds[1])
        toolbox.register("attr_tp", random.uniform, tp_bounds[0], tp_bounds[1])
        toolbox.register("individual", tools.initCycle, creator.Individual,
                         (toolbox.attr_sl, toolbox.attr_tp), n=1)
        toolbox.register("population", tools.initRepeat, list, toolbox.individual)

        # FIX 2: Old GA always used pf*log(trades) regardless of optimize_metric,
        # so selecting SharpeRatio or WinRate had zero effect.
        # Fix: read the actual requested metric and score directly from it.
        # Special case: still guard against inf PF and < 10 trades.
        def evaluate(individual):
            orig_sl = self.stoploss_usd
            orig_tp = self.takeprofit_usd

            self.stoploss_usd   = max(0.01, individual[0])
            self.takeprofit_usd = max(0.01, individual[1])
            _, metrics = self.run_backtest()
            self.stoploss_usd   = orig_sl
            self.takeprofit_usd = orig_tp

            trades = metrics.get("TotalTrades", 0)
            if trades < 10:
                return 0,

            pf = metrics.get("ProfitFactor", 0)
            if pf == float('inf') or not np.isfinite(pf):
                return 0,

            raw = metrics.get(optimize_metric, 0)
            if not np.isfinite(raw):
                return 0,

            # Weight by trade count so low-sample outliers are penalised
            score = raw * np.log(trades + 1)
            return (score,) if np.isfinite(score) else (0,)

        def safe_mutate(individual, mu=0, sigma=1.0, indpb=0.5):
            tools.mutGaussian(individual, mu, sigma, indpb)
            individual[0] = max(sl_bounds[0], min(individual[0], sl_bounds[1]))
            individual[1] = max(tp_bounds[0], min(individual[1], tp_bounds[1]))
            return individual,

        def safe_mate(ind1, ind2):
            tools.cxBlend(ind1, ind2, alpha=0.5)
            for ind in (ind1, ind2):
                ind[0] = max(sl_bounds[0], min(ind[0], sl_bounds[1]))
                ind[1] = max(tp_bounds[0], min(ind[1], tp_bounds[1]))
            return ind1, ind2

        toolbox.register("evaluate", evaluate)
        toolbox.register("mate",     safe_mate)
        toolbox.register("mutate",   safe_mutate)
        toolbox.register("select",   tools.selTournament, tournsize=3)

        pop = toolbox.population(n=pop_size)
        hof = tools.HallOfFame(1)
        print(f"Running GA — optimising {optimize_metric} for SL / TP…\n")

        for gen in range(gens):
            offspring = algorithms.varAnd(pop, toolbox, cxpb=cx_prob, mutpb=mut_prob)
            fits = list(map(toolbox.evaluate, offspring))
            for ind, fit in zip(offspring, fits):
                ind.fitness.values = fit
            pop = toolbox.select(offspring, k=len(pop))
            hof.update(pop)

            valid = [ind.fitness.values[0] for ind in pop if np.isfinite(ind.fitness.values[0])]
            best  = hof[0]
            if valid:
                print(f"Gen {gen+1}: SL={best[0]:.2f} TP={best[1]:.2f} "
                      f"{optimize_metric}={best.fitness.values[0]:.2f} "
                      f"max={max(valid):.2f} avg={np.mean(valid):.2f}")
            else:
                print(f"Gen {gen+1}: no valid fitness values")

        best_ind = hof[0]
        sl = max(0.01, best_ind[0])
        tp = max(0.01, best_ind[1])
        print(f"\n=== GA SL/TP Finished ===  SL={sl:.2f}  TP={tp:.2f}  score={best_ind.fitness.values[0]:.2f}")
        return sl, tp, best_ind.fitness.values[0]

    # ═════════════════════════════════════════════════════════════════════════
    #  PSO — SL / TP
    # ═════════════════════════════════════════════════════════════════════════
    def run_pso_optimization(self, optimize_metric='FinalBalance', pop_size=20, gens=10,
                             sl_bounds=(0.1, 10), tp_bounds=(0.1, 20),
                             w=0.5, c1=2.0, c2=2.0):
        toolbox = base.Toolbox()

        def generate(size, smin, smax):
            part = creator.Particle([
                random.uniform(sl_bounds[0], sl_bounds[1]),
                random.uniform(tp_bounds[0], tp_bounds[1]),
            ])
            part.speed = [random.uniform(smin, smax) for _ in range(size)]
            part.smin  = smin
            part.smax  = smax
            return part

        def update_particle(part, best, phi1, phi2, w):
            u1 = [random.uniform(0, phi1) for _ in range(len(part))]
            u2 = [random.uniform(0, phi2) for _ in range(len(part))]
            v1 = [a * (b - c) for a, b, c in zip(u1, part.best, part)]
            v2 = [a * (b - c) for a, b, c in zip(u2, best, part)]
            part.speed = [
                max(part.smin, min(part.smax, w * s + a + b))
                for s, a, b in zip(part.speed, v1, v2)
            ]
            part[:] = [p + s for p, s in zip(part, part.speed)]

        toolbox.register("particle",   generate, size=2, smin=-1, smax=1)
        toolbox.register("population", tools.initRepeat, list, toolbox.particle)

        # FIX 2 applied here too: respect optimize_metric
        def evaluate(individual):
            orig_sl = self.stoploss_usd
            orig_tp = self.takeprofit_usd
            self.stoploss_usd   = max(0.01, individual[0])
            self.takeprofit_usd = max(0.01, individual[1])
            _, metrics = self.run_backtest()
            self.stoploss_usd   = orig_sl
            self.takeprofit_usd = orig_tp
            val = metrics.get(optimize_metric, 0)
            return (float(val),) if np.isfinite(float(val)) else (0,)

        toolbox.register("evaluate", evaluate)
        toolbox.register("update",   update_particle, phi1=c1, phi2=c2, w=w)

        pop  = toolbox.population(n=pop_size)
        hof  = tools.HallOfFame(1)
        best = None
        print(f"Running PSO — optimising {optimize_metric} for SL / TP…\n")

        for g in range(gens):
            for part in pop:
                part.fitness.values = toolbox.evaluate(part)
                if not part.best or part.best.fitness < part.fitness:
                    part.best = creator.Particle(part)
                    part.best.fitness.values = part.fitness.values
            for part in pop:
                if not best or best.fitness < part.fitness:
                    best = creator.Particle(part)
                    best.fitness.values = part.fitness.values
            for part in pop:
                toolbox.update(part, best)
            hof.update(pop)

            bp = hof[0]
            vals = [ind.fitness.values[0] for ind in pop if ind.fitness.values]
            if vals:
                print(f"Gen {g+1}: SL={bp[0]:.2f} TP={bp[1]:.2f} "
                      f"{optimize_metric}={bp.fitness.values[0]:.2f} "
                      f"max={max(vals):.2f} avg={np.mean(vals):.2f}")

        best_ind = hof[0]
        print(f"\n=== PSO SL/TP Finished ===  SL={best_ind[0]:.2f}  TP={best_ind[1]:.2f}")
        return best_ind[0], best_ind[1], best_ind.fitness.values[0]

    # ═════════════════════════════════════════════════════════════════════════
    #  GA — HOURS
    # ═════════════════════════════════════════════════════════════════════════
    def run_genetic_hours_optimization(self, sl_value, tp_value,
                                       optimize_metric='FinalBalance',
                                       pop_size=20, gens=10,
                                       mut_prob=0.2, cx_prob=0.5, num_hours=4):
        toolbox = base.Toolbox()

        def gen_hours():
            return sorted(random.sample(range(24), num_hours))

        toolbox.register("attr_hours", gen_hours)
        toolbox.register("individual", tools.initIterate, creator.HoursIndividual, toolbox.attr_hours)
        toolbox.register("population", tools.initRepeat, list, toolbox.individual)

        # FIX 2 applied: uses optimize_metric properly
        def evaluate(individual):
            orig_hours = self.trading_hours
            orig_sl    = self.stoploss_usd
            orig_tp    = self.takeprofit_usd
            self.trading_hours  = individual
            self.stoploss_usd   = sl_value
            self.takeprofit_usd = tp_value
            _, metrics = self.run_backtest()
            self.trading_hours  = orig_hours
            self.stoploss_usd   = orig_sl
            self.takeprofit_usd = orig_tp

            trades = metrics.get("TotalTrades", 0)
            if trades < 10:
                return 0,
            pf = metrics.get("ProfitFactor", 0)
            if pf == float('inf') or not np.isfinite(pf):
                return 0,
            raw = metrics.get(optimize_metric, 0)
            if not np.isfinite(raw):
                return 0,
            score = raw * np.log(trades + 1)
            return (score,) if np.isfinite(score) else (0,)

        def cx_hours(ind1, ind2):
            combined = list(set(ind1) | set(ind2))
            if len(combined) >= num_hours:
                ind1[:] = sorted(random.sample(combined, num_hours))
                ind2[:] = sorted(random.sample(combined, num_hours))
            return ind1, ind2

        def mut_hours(individual, indpb=0.5):
            for i in range(len(individual)):
                if random.random() < indpb:
                    new_h = random.randint(0, 23)
                    attempts = 0
                    while new_h in individual and attempts < 24:
                        new_h = random.randint(0, 23)
                        attempts += 1
                    individual[i] = new_h
            individual.sort()
            return individual,

        toolbox.register("evaluate", evaluate)
        toolbox.register("mate",     cx_hours)
        toolbox.register("mutate",   mut_hours)
        toolbox.register("select",   tools.selTournament, tournsize=3)

        pop = toolbox.population(n=pop_size)
        hof = tools.HallOfFame(1)
        print(f"Running GA — optimising {num_hours} trading hours ({optimize_metric})…\n")

        for gen in range(gens):
            offspring = algorithms.varAnd(pop, toolbox, cxpb=cx_prob, mutpb=mut_prob)
            fits = list(map(toolbox.evaluate, offspring))
            for ind, fit in zip(offspring, fits):
                ind.fitness.values = fit
            pop = toolbox.select(offspring, k=len(pop))
            hof.update(pop)
            vals = [ind.fitness.values[0] for ind in pop]
            best = hof[0]
            print(f"Gen {gen+1}: hours={list(best)} score={best.fitness.values[0]:.2f} "
                  f"max={max(vals):.2f} avg={np.mean(vals):.2f}")

        best_ind = hof[0]
        print(f"\n=== GA Hours Finished ===  Best: {list(best_ind)}  score={best_ind.fitness.values[0]:.2f}")
        return best_ind, best_ind.fitness.values[0]

    # ═════════════════════════════════════════════════════════════════════════
    #  PSO — HOURS
    # ═════════════════════════════════════════════════════════════════════════
    def run_pso_hours_optimization(self, sl_value, tp_value,
                                   optimize_metric='FinalBalance',
                                   pop_size=20, gens=10, num_hours=4,
                                   w=0.5, c1=2.0, c2=2.0):
        toolbox = base.Toolbox()

        def gen_particle(size, smin, smax):
            part = creator.HoursParticle(sorted(random.sample(range(24), num_hours)))
            part.speed = [random.uniform(smin, smax) for _ in range(size)]
            part.smin  = smin
            part.smax  = smax
            return part

        def update_particle(part, best, phi1, phi2, w):
            u1 = [random.uniform(0, phi1) for _ in range(len(part))]
            u2 = [random.uniform(0, phi2) for _ in range(len(part))]
            v1 = [a * (b - c) for a, b, c in zip(u1, part.best, part)]
            v2 = [a * (b - c) for a, b, c in zip(u2, best, part)]
            part.speed = [
                max(part.smin, min(part.smax, w * s + a + b))
                for s, a, b in zip(part.speed, v1, v2)
            ]
            raw   = [int(round(p + s)) % 24 for p, s in zip(part, part.speed)]
            uniq  = sorted(set(raw))
            while len(uniq) < num_hours:
                h = random.randint(0, 23)
                if h not in uniq:
                    uniq.append(h)
            part[:] = sorted(random.sample(uniq, num_hours))

        toolbox.register("particle",   gen_particle, size=num_hours, smin=-1, smax=1)
        toolbox.register("population", tools.initRepeat, list, toolbox.particle)

        # FIX 2 applied
        def evaluate(individual):
            orig_hours = self.trading_hours
            orig_sl    = self.stoploss_usd
            orig_tp    = self.takeprofit_usd
            self.trading_hours  = individual
            self.stoploss_usd   = sl_value
            self.takeprofit_usd = tp_value
            _, metrics = self.run_backtest()
            self.trading_hours  = orig_hours
            self.stoploss_usd   = orig_sl
            self.takeprofit_usd = orig_tp
            val = metrics.get(optimize_metric, 0)
            return (float(val),) if np.isfinite(float(val)) else (0,)

        toolbox.register("evaluate", evaluate)
        toolbox.register("update",   update_particle, phi1=c1, phi2=c2, w=w)

        pop  = toolbox.population(n=pop_size)
        hof  = tools.HallOfFame(1)
        best = None
        print(f"Running PSO — optimising {num_hours} trading hours ({optimize_metric})…\n")

        for g in range(gens):
            for part in pop:
                part.fitness.values = toolbox.evaluate(part)
                if not part.best or part.best.fitness < part.fitness:
                    part.best = creator.HoursParticle(part)
                    part.best.fitness.values = part.fitness.values
            for part in pop:
                if not best or best.fitness < part.fitness:
                    best = creator.HoursParticle(part)
                    best.fitness.values = part.fitness.values
            for part in pop:
                toolbox.update(part, best)
            hof.update(pop)

            bp   = hof[0]
            vals = [ind.fitness.values[0] for ind in pop if ind.fitness.values]
            if vals:
                print(f"Gen {g+1}: hours={list(bp)} {optimize_metric}={bp.fitness.values[0]:.2f} "
                      f"max={max(vals):.2f} avg={np.mean(vals):.2f}")

        best_ind = hof[0]
        print(f"\n=== PSO Hours Finished ===  Best: {list(best_ind)}")
        return best_ind, best_ind.fitness.values[0]


# ═════════════════════════════════════════════════════════════════════════════
#  CLI ENTRY POINT
# ═════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode",     required=True)
    parser.add_argument("--signals",  required=True)
    parser.add_argument("--prices",   required=True)
    parser.add_argument("--sl_usd",   type=float, default=2.0)
    parser.add_argument("--tp_usd",   type=float, default=2.0)
    parser.add_argument("--optimizer", default="ga")
    parser.add_argument("--metric",    default="FinalBalance")
    parser.add_argument("--pop_size",  type=int, default=20)
    parser.add_argument("--gens",      type=int, default=10)
    parser.add_argument("--num_hours", type=int, default=4)
    args = parser.parse_args()

    signals = pd.read_csv(args.signals)
    prices  = pd.read_csv(args.prices)
    pipopt  = PipOpt(signals, prices, stoploss_usd=args.sl_usd, takeprofit_usd=args.tp_usd)

    if args.mode == "backtest":
        trades, metrics = pipopt.run_backtest()
        print(metrics)
        pipopt.plot_equity_curve()

    elif args.mode == "optimize_sl_tp":
        result = pipopt.run_optimizer(
            optimizer_type=args.optimizer, optimize_metric=args.metric,
            pop_size=args.pop_size, gens=args.gens,
        )
        print("Result:", result)

    elif args.mode == "optimize_hours":
        result = pipopt.run_hours_optimizer(
            optimizer_type=args.optimizer, sl_value=args.sl_usd, tp_value=args.tp_usd,
            optimize_metric=args.metric, pop_size=args.pop_size,
            gens=args.gens, num_hours=args.num_hours,
        )
        print("Best Hours:", result)
        pipopt.trades_df.to_csv("results.csv")