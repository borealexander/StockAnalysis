import os
import json
import pandas as pd
from itertools import product
from reader.StockReader import StockReader
from analyzer.StockAnalyzer import StockAnalyzer
from visualizer.StockVisualizer import StockVisualizer
from reporter.StockReporter import StockReporter
from manager.PortfolioManager import PortfolioManager       

class StockRunner:

    def __init__(self, source_type = "json", json_path = None, sheet_url = None, ticker_col = None, name_col = None, amount_col = None, category = "stocks"):
        self.source_type = source_type.lower()
        self.json_path = json_path
        self.sheet_url = sheet_url
        self.ticker_col = ticker_col
        self.category = category

        self.tickers = []
        self.names = {}
        self.amount = {}

        
        #self.setup_data = self._load_config()
        #self.names = self.setup_data.get("name_conversion", {})

        if self.source_type == "googlesheets":
            df = pd.read_csv(self.sheet_url)
            self.tickers = df[self.ticker_col].dropna().unique().tolist()
            self.names = dict(zip(df[self.ticker_col], df[name_col]))
            self.amount = dict(zip(df[self.ticker_col], df[amount_col]))

        elif self.source_type == "json":
            config = self._load_config()
            self.names = config.get("name_conversion", {})

            category_data = config.get(self.category, {})
            self.tickers = list(category_data.keys())

            self.amount = category_data
   
    def _load_config(self):
        with open(self.json_path, "r", encoding = "utf-8") as f:
            return json.load(f)


    def run_generate_report(self):
            
            reader = StockReader(tickers = self.tickers,
                                 period = "5y", interval = "1d")

            analyzer = StockAnalyzer(reader)
            visualizer = StockVisualizer()

            tickers = reader.get_tickers()
            prices = reader.get_price_data()

            sharp_ratios = analyzer.get_sharpe_ratio(r_f = 0.02, days_in_year=250, period=250)
            exchange_rates = reader.get_exchange_rates()
            #sharp_ratios = analyzer.get_sharpe_ratio(r_f = 0.02, days_in_year=250, period=250)

            summary = analyzer.get_summary(amount = self.amount,
                                           exchange_rates = exchange_rates)

            reporter = StockReporter(reader = reader,
                                     analyzer = analyzer,
                                     amount = self.amount,
                                     names = self.names)

            reporter.generate_portfolio_report()

    def run_create_portfolio(self):

        reader = StockReader(tickers = self.tickers,
                                         period = "5y", interval = "1d")

        analyzer = StockAnalyzer(reader)

        manager = PortfolioManager(reader = reader, analyzer = analyzer, include_days = 250)

        #r_fs = (0.0, 0.025)
        r_fs = (0.0, 0.025)
        max_vols = (0.11, 0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.19, 0.20)
        min_rets = (0.40, 0.45, 0.50, 0.55, 0.60)
        gammas = (1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30)
        solver = "SCIP"

        min_weight = 0.05
        max_weight = 0.5
        k = 5

        rows = []

        print("Start testing EF")
        for rf in r_fs:
            pf, metrics = manager.create_portfolio_ef(r_f = rf,
                                                      max_weight = max_weight)

            rows.append({
                "model": "EF",
                "k": None,
                "r_f": rf,
                "max_vol": None,
                "min_ret": None,
                "gamma": None,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })

        print("Start testing max returns")
        for max_v, rf in product(max_vols, r_fs):
            print(f"{max_v} {rf}")

            pf, metrics = manager.create_portfolio_max_returns(k = k,
                                                               r_f = rf,
                                                               max_vol = max_v,
                                                               min_weight=  min_weight,
                                                               max_weight = max_weight,
                                                               solver = solver)
            
            rows.append({
                "model": "Max return",
                "k": k,
                "r_f": rf,
                "max_vol": max_v,
                "min_ret": None,
                "gamma": None,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })

        print("Start testing mv")
        for gam, rf in product(gammas, r_fs):
            print(f"{gam} {rf}")

            pf, metrics = manager.create_portfolio_mv(k = k,
                                                      r_f = rf,
                                                      gamma = gam,
                                                      min_weight=  min_weight,
                                                      max_weight = max_weight,
                                                      solver = solver)
            
            rows.append({
                "model": "MV",
                "k": k,
                "r_f": rf,
                "max_vol": None,
                "min_ret": None,
                "gamma": gam,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })              

        print("Start testing min var")
        for min_r, rf in product(min_rets, r_fs):
            print(f"{min_r} {rf}")

            pf, metrics = manager.create_portfolio_min_var(k = k,
                                                            r_f = rf,
                                                            min_return = min_r,
                                                            min_weight=  min_weight,
                                                            max_weight = max_weight,
                                                            solver = solver)
            
            rows.append({
                "model": "Min variance",
                "k": k,
                "r_f": rf,
                "max_vol": None,
                "min_ret": min_r,
                "gamma": None,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })         

        df = pd.DataFrame(rows)

        print(df.sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        print(df[df["model"] == "EF"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        print(df[df["model"] == "MV"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        print(df[df["model"] == "Min variance"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        print(df[df["model"] == "Max return"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        print(df.sort_values(by="expected_annual_return", ascending=False, na_position="last"))


        r_f = 0.025
        print("EF")
        portfolio_ef = manager.create_portfolio_ef(r_f = r_f,
                                                      max_weight = max_weight)
        print("Max return")
        portfolio_max_ret = manager.create_portfolio_max_returns(k = k,
                                                               r_f = r_f,
                                                               max_vol = 0.15,
                                                               min_weight=  min_weight,
                                                               max_weight = max_weight,
                                                               solver = solver)
        print("Min variance")
        portfolio_min_var = manager.create_portfolio_min_var(k = k,
                                                            r_f = r_f,
                                                            min_return = 0.5,
                                                            min_weight=  min_weight,
                                                            max_weight = max_weight,
                                                            solver = solver)
        print("MV")
        portfolio_mv  = manager.create_portfolio_mv(k = k,
                                                    r_f = r_f,
                                                    gamma = 20,
                                                    min_weight=  min_weight,
                                                    max_weight = max_weight,
                                                    solver = solver)

        weights_df = pd.DataFrame({
            f"EF (S:{round(portfolio_ef[1]['sharpe_ratio'], 3)} - R:{round(portfolio_ef[1]['expected_annual_return'], 3)} - V:{round(portfolio_ef[1]['annual_volatility'], 3)})": portfolio_ef[0],
            f"Max_ret (S:{round(portfolio_max_ret[1]['sharpe_ratio'], 3)} - R:{round(portfolio_max_ret[1]['expected_annual_return'], 3)} - V:{round(portfolio_max_ret[1]['annual_volatility'], 3)})": portfolio_max_ret[0],
            f"Min_var (S:{round(portfolio_min_var[1]['sharpe_ratio'], 3)} - R:{round(portfolio_min_var[1]['expected_annual_return'], 3)} - V:{round(portfolio_min_var[1]['annual_volatility'], 3)})": portfolio_min_var[0],
            f"MV (S:{round(portfolio_mv[1]['sharpe_ratio'], 3)} - R:{round(portfolio_mv[1]['expected_annual_return'], 3)} - V:{round(portfolio_mv[1]['annual_volatility'], 3)})": portfolio_mv[0] 
        })

        weights_df = weights_df.loc[weights_df.sum(axis=1).sort_values(ascending=False).index]
        print(weights_df)

        
    def run_stock_analysis(self):
        

        try:

            reader = StockReader(tickers = self.tickers,
                                 period = "5y", interval = "1d")

            analyzer = StockAnalyzer(reader)
            visualizer = StockVisualizer()

            tickers = reader.get_tickers()
            prices = reader.get_price_data()

            sharp_ratios = analyzer.get_sharpe_ratio(r_f = 0.02, days_in_year=250, period=250)

            exchange_rates = reader.get_exchange_rates()
            #sharp_ratios = analyzer.get_sharpe_ratio(r_f = 0.02, days_in_year=250, period=250)

            summary = analyzer.get_summary(amount = self.amount,
                                           exchange_rates = exchange_rates)

            print(summary)

            print(f"Found {len(tickers)} stocks. Starting analysis")

            for ticker in tickers:
                print(f"Analyzing: {ticker}")

                title_name = self.names.get(ticker, ticker)
                visualizer.title = f"Analys: {ticker}"

                visualizer.plot_line_sma(
                    ticker, 
                    prices, 
                    analyzer.sma50, 
                    analyzer.sma200,
                    title = title_name
                    )

                visualizer.plot_line_sma_multiple(
                    ticker, 
                    prices, 
                    analyzer.sma50, 
                    analyzer.sma200,
                    title = title_name
                    )

                visualizer.hist_plot_log_returns_multiple(
                    ticker=ticker,
                    log_returns=analyzer.log_returns,
                    title=title_name,
                    bins=40
                )

                visualizer.hist_plot_log_returns(
                    ticker=ticker,
                    log_returns=analyzer.log_returns,
                    title=title_name,
                    bins=60,
                    show_density=True
                )


                visualizer.line_hist_multiple(ticker = ticker,
                                        data = prices,
                                        sma50 = analyzer.sma50, 
                                        sma200 = analyzer.sma200,
                                        log_returns = analyzer.log_returns,
                                        title = title_name,
                                        bins = 30)
            
            print(f"Analysis completed!")

        except Exception as e:
            print(f"ERROR IN RUNNER: {e}")
            raise e