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

    runner.run_create_portfolio()

    # OMXS30
    runner = StockRunner(source_type = "googlesheets", ticker_col = "Ticker", name_col = "Aktie", amount_col = "Antal",
                         sheet_url = "https://docs.google.com/spreadsheets/d/1GDWvx2OEvFGUsPXciL8WMBd6D_q-pYSVmPUW8qKQW4s/export?format=csv&gid=1194066390")

    runner.run_create_portfolio()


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
