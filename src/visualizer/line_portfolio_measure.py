import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def plot_line_portfolio_measure(data, 
                                measure,
                                x_variable,
                                ax = None,
                                save_fig = True):

    if ax is None:
            fig, ax = plt.subplots(figsize = (15,9))
            is_standalone = True
    else:
            fig = ax.get_figure()
            is_standalone = False

    plot_df = data.dropna(subset=[x_variable]).copy()

    def fmt_val(val):
        if val is None or pd.isna(val):
            return "NA"
        if isinstance(val, (int, float, np.number)) and not isinstance(val, bool):
            return f"{val:g}"
        text = str(val).strip()
        return "NA" if text == "" or text.lower() in {"nan", "none", "na"} else text # eller str(val) om du vill behålla exakt format

    plot_df["line_name"] = plot_df.apply(
        lambda r: (f"{fmt_val(r['model'])} | "
            f"r_f = {fmt_val(r['r_f'])} | "
            f"k = {fmt_val(r['k'])}"),
        axis=1)


    for line_name, grp in plot_df.groupby("line_name", sort=False):
        grp = grp.sort_values(by=x_variable)
        ax.plot(grp[x_variable], grp[measure], marker="o", label=line_name)

    ax.set_xlabel(x_variable)
    ax.set_ylabel(measure)
    ax.legend(title="Model")

    if is_standalone:
            
        file_path = f"plots/portfolio_measure_{x_variable}_{measure}.png"
        plt.savefig(file_path)
        plt.close()
