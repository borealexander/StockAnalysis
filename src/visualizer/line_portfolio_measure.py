import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def plot_line_portfolio_measure(data, 
                                measure,
                                x_variable,
                                ax = None,
                                plot_title = "test",
                                save_fig = True):

    labels = {"sharpe_ratio": "Sharpe ratio",
                 "expected_annual_return": "Expected annual return",
                 "annual_volatility": "Annual volatility",
                 "gamma": "Gamma",
                 "max_vol": "Maximum volatility",
                 "min_ret": "Minimal return"}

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
        line, = ax.plot(grp[x_variable], grp[measure], marker="o", label=line_name)
        color = line.get_color()

        valid = grp.dropna(subset=[measure])
        if valid.empty:
            continue

        max_row = valid.loc[valid[measure].idxmax()]
        min_row = valid.loc[valid[measure].idxmin()]

        ax.scatter([max_row[x_variable]], [max_row[measure]],
            marker="^", s=110, color=color, edgecolors="black", linewidths=0.8, zorder=5)
        ax.scatter([min_row[x_variable]], [min_row[measure]],
            marker="v", s=110, color=color, edgecolors="black", linewidths=0.8, zorder=5)


    x_label = labels.get(x_variable, x_variable)
    y_label = labels.get(measure, measure)

    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.legend(title="Model")

    if is_standalone:
            
        file_path = f"plots/{plot_title}_portfolio_measure_{x_variable}_{measure}.png"
        if save_fig:
            plt.savefig(file_path)
        plt.close()
