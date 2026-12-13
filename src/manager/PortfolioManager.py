import pandas as pd
import numpy as np
import cvxpy as cp
from pypfopt import EfficientFrontier, risk_models

class PortfolioManager:
    def __init__(self,
                reader,
                analyzer,
                days_in_year = 250,
                include_days = 250):

        self.reader = reader
        self.analyzer = analyzer
        self.days_in_year = days_in_year
        self.include_days = include_days

        self.log_returns = analyzer.log_returns.tail(self.include_days)

        self.mu = self.log_returns.mean() * self.days_in_year
        self.cov = self.log_returns.cov() * self.days_in_year 

    def create_portfolio_ef(self,
                         #k = 5,  
                         r_f = 0.0,
                         #min_weight = 0.05,
                         max_weight = 0.5):

        #mu = self.log_returns.mean() * self.days_in_year
        #cov = self.log_returns.cov() * self.days_in_year 

        n_stocks = len(self.mu)

        ef = EfficientFrontier(self.mu, self.cov, weight_bounds = (0, max_weight)) 

        z = cp.Variable(n_stocks, boolean = True)

        #ef.add_constraint(lambda w_vec: w_vec <= max_weight*z)
        #ef.add_constraint(lambda w_vec: w_vec >= min_weight*z)
        #ef.add_constraint(lambda _: cp.sum(z) == k)

        ef.max_sharpe(risk_free_rate = r_f)
        cleaned_weights = ef.clean_weights()

        port_perf = ef.portfolio_performance(risk_free_rate = r_f, verbose = False)

        portfolio = (pd.Series({t: w for t, w in cleaned_weights.items() if w > 0}, name="weight")
        .sort_values(ascending=False))
        
        metrics = {"expected_annual_return": float(port_perf[0]),
                    "annual_volatility": float(port_perf[1]),
                    "sharpe_ratio": float(port_perf[2])}
    
        return portfolio, metrics

    def create_portfolio_max_returns(self,
                                     k = 5, 
                                     r_f = 0.0,
                                     max_vol = 0.2,
                                     min_weight = 0.05,
                                     max_weight = 0.5,
                                     solver = None):

        #mu = self.log_returns.mean() * self.days_in_year
        #cov = self.log_returns.cov() * self.days_in_year 

        mu_arr = self.mu.to_numpy(dtype = float)
        cov_arr = self.cov.to_numpy(dtype = float)

        cov_sym = 0.5 * (cov_arr + cov_arr.T)
        eig_vals, eig_vecs = np.linalg.eigh(cov_sym)
        eig_vals_clipped = np.clip(np.real(eig_vals), 0.0, None)
        eig_vecs_real = np.real(eig_vecs)

        L = eig_vecs_real * np.sqrt(eig_vals_clipped)[np.newaxis, :]

        n_stocks = len(self.mu)
        tickers = list(self.mu.index)
        # tickers = reader.tickers

        w = cp.Variable(n_stocks)
        z = cp.Variable(n_stocks, boolean = True)

        objective = cp.Maximize(mu_arr @ w)
        constraints = [cp.sum(w) == 1,
                       cp.sum(z) == k,
                       w >= min_weight*z,
                       w <= max_weight*z,
                       cp.norm(L.T @ w, 2) <= max_vol]
                       #cp.quad_form(w, cov_arr <= max_vol**2)]

        problem = cp.Problem(objective = objective, constraints = constraints)

        problem.solve(solver = solver)

        if w.value is None:
            raise RuntimeError(f"No solution found: {problem.status}")

        portfolio = pd.Series({tickers[i]: float(val) for i, val in enumerate(w.value) if val> 1e-5},
                               name = "weight").sort_values(ascending = False)

        portfolio = portfolio / portfolio.sum()

        selected_id = [tickers.index(t) for t in portfolio.index]
        w_selected = portfolio.to_numpy(dtype = float)

        exp_ret = float(w_selected @ mu_arr[selected_id])
        exp_vol = float(np.sqrt(max(w_selected @ cov_arr[np.ix_(selected_id, selected_id)] @ w_selected, 0.0)))
        sharpe_ratio = (exp_ret - r_f)/ exp_vol if exp_vol > 1e-12 else 0.0

        metrics = {"expected_annual_return": exp_ret,
                    "annual_volatility": exp_vol,
                    "sharpe_ratio": sharpe_ratio}
            
        return portfolio, metrics

    def create_portfolio_min_var(self,
                                 k = 5, 
                                 r_f = 0.0,
                                 min_return = 0.01,
                                 min_weight = 0.05,
                                 max_weight = 0.5,
                                 solver = None):

        mu_arr = self.mu.to_numpy(dtype = float)
        cov_arr =self.cov.to_numpy(dtype = float)

        cov_sym = 0.5 * (cov_arr + cov_arr.T)
        eig_vals, eig_vecs = np.linalg.eigh(cov_sym)
        eig_vals_clipped = np.clip(np.real(eig_vals), 0.0, None)
        eig_vecs_real = np.real(eig_vecs)
        
        L = eig_vecs_real * np.sqrt(eig_vals_clipped)[np.newaxis, :]
        
        n_stocks = len(self.mu)
        tickers = list(self.mu.index)
        
        w = cp.Variable(n_stocks)
        z = cp.Variable(n_stocks, boolean = True)

        objective = cp.Minimize(cp.sum_squares( L.T @ w))
        constraints = [cp.sum(w) == 1,
                       cp.sum(z) == k,
                       w >= min_weight*z,
                       w <= max_weight*z,
                       mu_arr @ w >= min_return]
                       #cp.quad_form(w, cov_arr <= max_vol**2)]

        problem = cp.Problem(objective = objective, constraints = constraints)

        problem.solve(solver = solver)

        if w.value is None:
            raise RuntimeError(f"No solution found: {problem.status}")

        portfolio = pd.Series({tickers[i]: float(val) for i, val in enumerate(w.value) if val> 1e-5},
                                       name = "weight").sort_values(ascending = False)
        
        portfolio = portfolio / portfolio.sum()
        
        selected_id = [tickers.index(t) for t in portfolio.index]
        w_selected = portfolio.to_numpy(dtype = float)
        
        exp_ret = float(w_selected @ mu_arr[selected_id])
        exp_vol = float(np.sqrt(max(w_selected @ cov_arr[np.ix_(selected_id, selected_id)] @ w_selected, 0.0)))
        sharpe_ratio = (exp_ret - r_f)/ exp_vol if exp_vol > 1e-12 else 0.0
        
        metrics = {"expected_annual_return": exp_ret,
                    "annual_volatility": exp_vol,
                    "sharpe_ratio": sharpe_ratio}
                    
        return portfolio, metrics

    # Markowits Mean-Variance
    def create_portfolio_mv(self,
                            k = 5, 
                            r_f = 0.0,
                            gamma = 1.0,
                            min_weight = 0.05,
                            max_weight = 0.5,
                            solver = None):
    
            mu_arr = self.mu.to_numpy(dtype = float)
            cov_arr =self.cov.to_numpy(dtype = float)
    
            cov_sym = 0.5 * (cov_arr + cov_arr.T)
            eig_vals, eig_vecs = np.linalg.eigh(cov_sym)
            eig_vals_clipped = np.clip(np.real(eig_vals), 0.0, None)
            eig_vecs_real = np.real(eig_vecs)
            
            L = eig_vecs_real * np.sqrt(eig_vals_clipped)[np.newaxis, :]
            
            n_stocks = len(self.mu)
            tickers = list(self.mu.index)
            
            w = cp.Variable(n_stocks)
            z = cp.Variable(n_stocks, boolean = True)
    
            objective = cp.Maximize(mu_arr @ w - 0.5 * gamma * cp.sum_squares(L.T @ w))
            constraints = [cp.sum(w) == 1,
                           cp.sum(z) == k,
                           w >= min_weight*z,
                           w <= max_weight*z]
    
            problem = cp.Problem(objective = objective, constraints = constraints)
    
            problem.solve(solver = solver)
    
            if w.value is None:
                raise RuntimeError(f"No solution found: {problem.status}")
    
            portfolio = pd.Series({tickers[i]: float(val) for i, val in enumerate(w.value) if val> 1e-5},
                                           name = "weight").sort_values(ascending = False)
            
            portfolio = portfolio / portfolio.sum()
            
            selected_id = [tickers.index(t) for t in portfolio.index]
            w_selected = portfolio.to_numpy(dtype = float)
            
            exp_ret = float(w_selected @ mu_arr[selected_id])
            exp_vol = float(np.sqrt(max(w_selected @ cov_arr[np.ix_(selected_id, selected_id)] @ w_selected, 0.0)))
            sharpe_ratio = (exp_ret - r_f)/ exp_vol if exp_vol > 1e-12 else 0.0
            
            metrics = {"expected_annual_return": exp_ret,
                        "annual_volatility": exp_vol,
                        "sharpe_ratio": sharpe_ratio}
                        
            return portfolio, metrics

    def update_portfolio(self):

        return self