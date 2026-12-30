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

    def run_create_portfolio(self,
                             r_f = 0.0225,
                             r_fs = (0, 0.0225),
                             ks = (5,6),
                             max_vols = (0.15, 0.16),
                             min_rets = (0.2, 0.3),
                             gammas = (10,15),
                             min_weight = 0.05,
                             max_weight = 0.5,
                             solver = "SCIP",
                             title = "test"):

        reader = StockReader(tickers = self.tickers,
                                         period = "5y", interval = "1d")
        analyzer = StockAnalyzer(reader)
        visualizer = StockVisualizer()
        
        #tickers = reader.get_tickers()
        prices = reader.get_price_data()
        
        manager = PortfolioManager(reader = reader, analyzer = analyzer, include_days = 250)

        rows = []

        print("Start testing EF")
        for r_f in r_fs:
            pf, metrics = manager.create_portfolio_ef(r_f = r_f,
                                                      max_weight = max_weight)

            rows.append({
                "model": "EF",
                "k": None,
                "r_f": r_f,
                "max_vol": None,
                "min_ret": None,
                "gamma": None,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })

        print("Start testing max returns")
        #for max_v, r_f, k in product(max_vols, r_fs, ks):
        for max_v, k in product(max_vols, ks):
            print(f"{max_v} {r_f} {k}")

            pf, metrics = manager.create_portfolio_max_returns(k = k,
                                                               r_f = r_f,
                                                               max_vol = max_v,
                                                               min_weight=  min_weight,
                                                               max_weight = max_weight,
                                                               solver = solver)
            
            rows.append({
                "model": "Max return",
                "k": k,
                "r_f": r_f,
                "max_vol": max_v,
                "min_ret": None,
                "gamma": None,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })

        print("Start testing min var")
        #for min_r, r_f, k in product(min_rets, r_fs, ks):
        for min_r, k in product(min_rets, ks):
            print(f"{min_r} {r_f} {k}")

            pf, metrics = manager.create_portfolio_min_var(k = k,
                                                            r_f = r_f,
                                                            min_return = min_r,
                                                            min_weight=  min_weight,
                                                            max_weight = max_weight,
                                                            solver = solver)
            
            rows.append({
                "model": "Min variance",
                "k": k,
                "r_f": r_f,
                "max_vol": None,
                "min_ret": min_r,
                "gamma": None,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })     


        print("Start testing mv")
        #for gam, r_f, k in product(gammas, r_fs, ks):
        for gam, k in product(gammas, ks):
            print(f"{gam} {r_f} {k}")

            pf, metrics = manager.create_portfolio_mv(k = k,
                                                      r_f = r_f,
                                                      gamma = gam,
                                                      min_weight=  min_weight,
                                                      max_weight = max_weight,
                                                      solver = solver)
            
            rows.append({
                "model": "MV",
                "k": k,
                "r_f": r_f,
                "max_vol": None,
                "min_ret": None,
                "gamma": gam,
                "expected_annual_return": float(metrics["expected_annual_return"]),
                "annual_volatility": float(metrics["annual_volatility"]),
                "sharpe_ratio": float(metrics["sharpe_ratio"])
            })              


        print("Done!")    

        df = pd.DataFrame(rows)

        #print(df.sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        #print(df[df["model"] == "EF"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        #print(df[df["model"] == "MV"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        #print(df[df["model"] == "Min variance"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        #print(df[df["model"] == "Max return"].sort_values(by="sharpe_ratio", ascending=False, na_position="last"))
        #print(df.sort_values(by="expected_annual_return", ascending=False, na_position="last"))

        visualizer.line_portfolio_measure(data = df, measure = "sharpe_ratio", x_variable = "gamma", plot_title = title)
        visualizer.line_portfolio_measure(data = df, measure = "expected_annual_return", x_variable = "gamma", plot_title = title)
        visualizer.line_portfolio_measure(data = df, measure = "annual_volatility", x_variable = "gamma", plot_title = title)

        visualizer.line_portfolio_measure(data = df, measure = "sharpe_ratio", x_variable = "max_vol", plot_title = title)
        visualizer.line_portfolio_measure(data = df, measure = "expected_annual_return", x_variable = "max_vol", plot_title = title)
        visualizer.line_portfolio_measure(data = df, measure = "annual_volatility", x_variable = "max_vol", plot_title = title)

        visualizer.line_portfolio_measure(data = df, measure = "sharpe_ratio", x_variable = "min_ret", plot_title = title)
        visualizer.line_portfolio_measure(data = df, measure = "expected_annual_return", x_variable = "min_ret", plot_title = title)
        visualizer.line_portfolio_measure(data = df, measure = "annual_volatility", x_variable = "min_ret", plot_title = title)

        r_f = 0.0225
        for k in ks:
            best_gamma = df.loc[df[(df["model"] == "MV") & (df["r_f"] == r_f) & (df["k"] == k)]["sharpe_ratio"].idxmax(), "gamma"]
            best_max_vol = df.loc[df[(df["model"] == "Max return") & (df["r_f"] == r_f) & (df["k"] == k)]["sharpe_ratio"].idxmax(), "max_vol"]
            best_min_ret = df.loc[df[(df["model"] == "Min variance") & (df["r_f"] == r_f) & (df["k"] == k)]["sharpe_ratio"].idxmax(), "min_ret"]

            print("EF")
            portfolio_ef = manager.create_portfolio_ef(r_f = r_f,
                                                          max_weight = max_weight)
            print("Max return")
            portfolio_max_ret = manager.create_portfolio_max_returns(k = k,
                                                                r_f = r_f,
                                                                max_vol = best_max_vol,
                                                                min_weight=  min_weight,
                                                                max_weight = max_weight,
                                                                solver = solver)
            print("Min variance")
            portfolio_min_var = manager.create_portfolio_min_var(k = k,
                                                                r_f = r_f,
                                                                min_return = best_min_ret,
                                                                min_weight=  min_weight,
                                                                max_weight = max_weight,
                                                                solver = solver)
            print("MV")
            portfolio_mv  = manager.create_portfolio_mv(k = k,
                                                        r_f = r_f,
                                                        gamma = best_gamma,
                                                        min_weight=  min_weight,
                                                        max_weight = max_weight,
                                                        solver = solver)

            weights_df = pd.DataFrame({
                f"EF (S:{round(portfolio_ef[1]['sharpe_ratio'], 3)} - R:{round(portfolio_ef[1]['expected_annual_return'], 3)} - V:{round(portfolio_ef[1]['annual_volatility'], 3)})": portfolio_ef[0],
                f"Max_ret ({best_max_vol} - S:{round(portfolio_max_ret[1]['sharpe_ratio'], 3)} - R:{round(portfolio_max_ret[1]['expected_annual_return'], 3)} - V:{round(portfolio_max_ret[1]['annual_volatility'], 3)})": portfolio_max_ret[0],
                f"Min_var ({best_min_ret} S:{round(portfolio_min_var[1]['sharpe_ratio'], 3)} - R:{round(portfolio_min_var[1]['expected_annual_return'], 3)} - V:{round(portfolio_min_var[1]['annual_volatility'], 3)})": portfolio_min_var[0],
                f"MV ({best_gamma} - S:{round(portfolio_mv[1]['sharpe_ratio'], 3)} - R:{round(portfolio_mv[1]['expected_annual_return'], 3)} - V:{round(portfolio_mv[1]['annual_volatility'], 3)})": portfolio_mv[0] 
            })

            weights_df = weights_df.loc[weights_df.sum(axis=1).sort_values(ascending=False).index]
            #print(weights_df)
            weights_df.to_csv(f"results/{title}_portfolio_weights_k{k}.csv", sep=";", decimal=",", encoding="utf-8-sig")

            tickers = weights_df.max(axis=1).sort_values(ascending=False).index

        for ticker in tickers:
            print(f"Analyzing: {ticker}")
            
            title_name = self.names.get(ticker, ticker)
            visualizer.title = f"Analys: {ticker}"
            
            visualizer.line_hist(ticker = ticker,
                                data = prices,
                                sma50 = analyzer.sma50, 
                                sma200 = analyzer.sma200,
                                log_returns = analyzer.log_returns,
                                plot_years = 1,
                                title = title_name,
                                bins = 30)
                        
        print(f"Plots completed!")

        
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