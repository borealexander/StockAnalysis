# main file to run stock analysis
import os
import sys
import matplotlib
#matplotlib.use('Qt5Agg') 
if sys.platform == "win32":
    matplotlib.use("Qt5Agg")
else:
    matplotlib.use("Agg")
from runner.StockRunner import StockRunner


def main():

    #current_dir = os.path.dirname(os.path.abspath(__file__))
    #json_path = os.path.join(current_dir, "setup.json")
    #runner = StockRunner(source_type = "json", json_path = json_path, category = "stocks")
    #runner.run_stock_analysis()

    #current_dir = os.path.dirname(os.path.abspath(__file__))
    #json_path = os.path.join(current_dir, "setup.json")




    # Large-cap Stockholm
    runner = StockRunner(source_type = "googlesheets", ticker_col = "Ticker", name_col = "Aktie", amount_col = "Antal",
                         sheet_url = "https://docs.google.com/spreadsheets/d/1GDWvx2OEvFGUsPXciL8WMBd6D_q-pYSVmPUW8qKQW4s/export?format=csv&gid=137904825")


    #runner.run_create_portfolio(title = "LargeCapTEST",
     #                           r_f = 0.0225,
      #                           r_fs = (0, 0.0225),
       #                          ks = (5,6),
        #                         max_vols = (0.15, 0.16),
         #                        min_rets = (0.5, 0.55),
          #                       gammas = (10,15))


    runner.run_create_portfolio(title = "LargeCap",
                                r_f = 0.0225,
                                 r_fs = (0, 0.0225),
                                 ks = (4,5,6,7,8),
                                 max_vols = (0.11, 0.115, 0.12, 0.125, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155, 0.16, 0.165, 0.17, 0.175, 0.18, 0.19, 0.20),
                                 min_rets = (0.40, 0.45, 0.475, 0.50, 0.525, 0.55, 0.575, 0.60, 0.625, 0.65),
                                 gammas = (1,5,10,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35),
                                 min_weight = 0.05,
                                 max_weight = 0.5)





    # OMXS30
    runner = StockRunner(source_type = "googlesheets", ticker_col = "Ticker", name_col = "Aktie", amount_col = "Antal",
                         sheet_url = "https://docs.google.com/spreadsheets/d/1GDWvx2OEvFGUsPXciL8WMBd6D_q-pYSVmPUW8qKQW4s/export?format=csv&gid=1194066390")

    runner.run_create_portfolio(title = "OMXS30")


    # my portfolio
    runner = StockRunner(source_type = "googlesheets", ticker_col = "Ticker", name_col = "Aktie", amount_col = "Antal",
                         sheet_url = "https://docs.google.com/spreadsheets/d/1GDWvx2OEvFGUsPXciL8WMBd6D_q-pYSVmPUW8qKQW4s/export?format=csv&gid=171477467")
    
    runner.run_stock_analysis()

    

    # my portfolio
    runner = StockRunner(source_type = "googlesheets", ticker_col = "Ticker", name_col = "Aktie", amount_col = "Antal",
                         sheet_url = "https://docs.google.com/spreadsheets/d/1GDWvx2OEvFGUsPXciL8WMBd6D_q-pYSVmPUW8qKQW4s/export?format=csv&gid=171477467")
    
    runner.run_generate_report()
    
    runner.run_stock_analysis()



if __name__ == "__main__":
    main()
