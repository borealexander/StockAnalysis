import pandas as pd
import numpy as np
import cvxpy as cp
from pypfopt import EfficientFrontier, risk_models

class PortfolioManager:
    def __init__(self,
                reader,
                days_in_year = 250):

        self.reader = reader
        self.days_in_year = days_in_year

    def create_portfolio(self,
                         k = 5,  
                         r_f = 0.0,
                         min_weight = 0.05,
                         max_weight = 0.5):

        mu = self.log_returns.mean() * self.days_in_year
        cov = self.log_returns.cov() * self.days_in_year 

        n_stocks = len(mu)

        ef = EfficientFrontier(mu, cov, weight_bounds = (0, 1.0)) 

        z = cp.Variable(n_stocks, boolean = True)

        ef.add_constraint(lambda w_vec: w_vec <= max_weight*z)
        ef.add_constraint(lambda w_vec: w_vec >= min_weight*z)
        ef.add_constraint(lambda _: cp.sum(z) == k)

        ef.max_sharpe(risk_free_rate = r_f)
        cleaned_weights = ef.clean_weights()

        port_perf = ef.portfolio_performance(risk_free_rate = r_f, verbose = False)

        portfolio = (pd.Series({t: w for t, w in cleaned_weights.items() if w > 0}, name="weight")
        .sort_values(ascending=False))
        
        metrics = {"expected_annual_return": port_perf[0],
                    "annual_volatility": port_perf[1],
                    "sharpe_ratio": port_perf[2]}
    
        return portfolio, metrics

    def update_portfolio(self):

        return self