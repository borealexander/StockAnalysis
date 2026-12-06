import pandas as pd
import  subprocess
from reader.StockReader import StockReader
from analyzer.StockAnalyzer import StockAnalyzer
from visualizer.StockVisualizer import StockVisualizer

import os
import pickle
import sys
import subprocess
from pathlib import Path

class StockReporter:
    def __init__(self, 
                 reader: StockReader,
                 analyzer: StockAnalyzer,
                 amount,
                 names):

        self.reader = reader
        self.analyzer = analyzer
        self.visualizer = StockVisualizer()
        self.amount = amount
        self.names = names

    def generate_portfolio_report(self, qmd_path = "src/reporter/portfolio_report.qmd", output_path = "reports"):

        print("Start printing report")

        # Hitta conda.exe (ligger två steg upp från envs/stockanalysis i anaconda3/Scripts/conda.exe)
        env_dir = Path(sys.executable).parent
        conda_exe = env_dir.parent.parent / "Scripts" / "conda.exe"
        env_name = env_dir.name  # "stockanalysis"

        temp_data_path = Path(qmd_path).parent / "temp_data.pkl"

        payload = {
            "analyzer": self.analyzer,
            "amount": self.amount,
            "names": self.names
        }

        with open(temp_data_path, "wb") as f:
            pickle.dump(payload, f)

        if conda_exe.exists():
            cmd = [str(conda_exe), "run", "-n", env_name, "quarto", "render", qmd_path, "--output-dir", output_path]
        else:
            cmd = ["conda", "run", "-n", env_name, "quarto", "render", qmd_path, "--output-dir", output_path]

        try:
            subprocess.run(
                cmd,
                check=True,
                shell=True
            )
            print(f"Report done in: {output_path}/")
        except Exception as e:
            print(f"Error generating report: {e}")
        


    def generate_create_portfolio_report(self, qmd_path = "", output_path = ""):

        print("Start printing report")

    def generate_update_portfolio_report(self, qmd_path = "", output_path = ""):

        print("Start printing report")
