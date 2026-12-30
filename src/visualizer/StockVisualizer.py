import pandas as pd
import matplotlib.pyplot as plt
from visualizer.line_plot import line_plot
from visualizer.line_plot_sma import line_plot_sma
from visualizer.line_plot_sma_multiple import line_plot_sma_multiple
from visualizer.hist_plot_returns import plot_hist_returns
from visualizer.hist_plot_returns_multiple import plot_hist_returns_multiple
from visualizer.line_hist import plot_line_hist
from visualizer.line_hist_multiple import plot_line_hist_multiple
from visualizer.line_portfolio_measure import plot_line_portfolio_measure


class StockVisualizer:
    def __init__(self):
        self.style = "ggplot"
        self.title = "Price"
        self.colors = {"price": "#2E5A88",
                       "sma50": "darkorange",
                       "sma200": "firebrick",
                       "log_return": "darkgreen",
                       "log_return_normal": "indianred"}

    
    def plot_line(self, ticker, data):
        
        line_plot(ticker, data, self.title)

    def plot_line_sma(self, ticker, data, sma50, sma200, colors = None, title = None):

        if colors is None:
            colors = self.colors
        
        plot_title = title if title else self.title

        line_plot_sma(ticker, data, sma50, sma200, colors = self.colors, title = plot_title)

    def plot_line_sma_multiple(self, ticker, data, sma50, sma200, colors = None, title = None):

        if colors is None:
            colors = self.colors

        plot_title = title if title else self.title

        line_plot_sma_multiple(ticker, data, sma50, sma200, colors = self.colors, title = plot_title)

    def hist_plot_log_returns(self, ticker, log_returns, colors = None, title = None, bins = 30, show_density = True):

        if colors is None:
            colors = self.colors

        plot_hist_returns(ticker = ticker, 
                          log_returns_data = log_returns[ticker], 
                          colors = colors,
                          title = title, 
                          bins = bins,
                          show_density = show_density,
                          ax = None)

    def hist_plot_log_returns_multiple(self, ticker, log_returns, colors = None, title = None, bins = 30, show_density = True):

        if colors is None:
            colors = self.colors

        plot_hist_returns_multiple(ticker = ticker, 
                                   log_returns_data = log_returns, 
                                   colors = colors, 
                                   title = title, 
                                   bins = bins,
                                     show_density = show_density)
        
    def line_hist(self, ticker, data, sma50, sma200, log_returns, plot_years = 1, colors = None, title = None, bins = 30, show_density = True, save_fig = True):
        
        if colors is None:
            colors = self.colors

        plot_line_hist(ticker = ticker,
                                price_data = data,
                                sma50 = sma50,
                                sma200 = sma200,
                                log_returns = log_returns,
                                plot_years = plot_years,
                                colors = colors,
                                title = title,
                                bins = bins,
                                show_density = show_density,
                                save_fig = save_fig)

    def line_hist_multiple(self, ticker, data, sma50, sma200, log_returns, colors = None, title = None, bins = 30, show_density = True, save_fig = True):
            
            if colors is None:
                colors = self.colors
    
            plot_line_hist_multiple(ticker = ticker,
                                    price_data = data,
                                    sma50 = sma50,
                                    sma200 = sma200,
                                    log_returns = log_returns,
                                    colors = colors,
                                    title = title,
                                    bins = bins,
                                    show_density = show_density,
                                    save_fig = save_fig)

    def line_portfolio_measure(self, data, measure, x_variable, plot_title = "test", save_fig = True):

        plot_line_portfolio_measure(data = data, 
                                    measure = measure, 
                                    x_variable = x_variable,
                                    plot_title = plot_title,
                                    save_fig = save_fig)

        



        
