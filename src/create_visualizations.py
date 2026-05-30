"""
Script to generate multi‑dimensional data visualizations for the
CMP_SC‑8630 data visualization assignment.  The script loads three
real‑world datasets related to climate and hydrology and produces
visualizations that explore patterns across multiple variables and
dimensions.  The resulting figures are saved to the ``output``
directory.  The datasets used here include:

* ``weather_data.csv`` – daily weather observations for multiple
  cities in New Zealand (2016–2017) containing temperature,
  humidity, wind, pressure and precipitation variables.  Source:
  mosaicData package within the Rdatasets collection.
* ``global_temp.csv`` – NASA Goddard Institute for Space Studies
  (GISTEMP) global land–ocean temperature anomalies from 1880 to
  2025.  Monthly anomalies relative to the 1951–1980 baseline are
  provided.  Source: NASA GISS via data.giss.nasa.gov.
* ``minnesota_weather.csv`` – monthly weather summary for six
  Minnesota agricultural sites (1927–1936) including cooling and
  heating degree days, precipitation and temperature extremes.
  Source: agridat package within Rdatasets.

The visualizations include heatmaps, scatter plots and line charts
to illustrate how variables such as temperature, humidity and
precipitation vary over time and across different locations.
"""

import os
from typing import List

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import seaborn as sns
import numpy as np


def ensure_output_dir(path: str) -> None:
    """Ensure that the output directory exists."""
    os.makedirs(path, exist_ok=True)


def plot_weather_heatmap(df: pd.DataFrame, outdir: str) -> str:
    """Create a heatmap of average temperature by city and month."""

    # 1. Compute average monthly temperature for each city
    monthly_avg = df.groupby(["city", "month"])["avg_temp"].mean().reset_index()

    # 2. Pivot to matrix: rows = city, columns = month
    pivot = monthly_avg.pivot(index="city", columns="month", values="avg_temp")

    # 3. Sort columns in calendar order
    pivot = pivot.sort_index(axis=1)

    # 4. Create heatmap
    fig, ax = plt.subplots(figsize=(10, 4))
    hm = sns.heatmap(
        pivot,
        ax=ax,
        cmap="coolwarm",
        annot=True,
        fmt=".1f",
        cbar_kws={"label": "Average temperature"},
    )

    # 5. Labels and title
    ax.set_title("Average monthly temperature by city")
    ax.set_xlabel("Month")
    ax.set_ylabel("City")

    # 6. Save
    out_path = os.path.join(outdir, "weather_heatmap.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    return out_path


def plot_weather_scatter(df: pd.DataFrame, outdir: str) -> str:
    """Create a scatter plot exploring relationships between humidity,
    temperature and precipitation."""

    # 1. Clean 'precip' column
    df = df.copy()
    df["precip"] = pd.to_numeric(df["precip"], errors="coerce").fillna(0.0)

    # 2. Set up figure
    fig, ax = plt.subplots(figsize=(9, 6))

    # 3. Marker size range
    size_range = (20, 300)

    # 4. Scatter plot (hide default legend)
    sns.scatterplot(
        data=df,
        x="avg_humidity",
        y="avg_temp",
        hue="city",
        size="precip",
        sizes=size_range,
        alpha=0.65,
        ax=ax,
        legend=False,
    )

    # 5. Custom legend for cities (hue)
    palette = sns.color_palette()
    cities = df["city"].unique()
    city_handles = [
        mlines.Line2D(
            [], [],
            marker="o",
            color="w",
            markerfacecolor=palette[i % len(palette)],
            markersize=8,
            label=city,
        )
        for i, city in enumerate(sorted(cities))
    ]
    legend_city = ax.legend(
        handles=city_handles,
        title="City",
        loc="upper left",
        bbox_to_anchor=(1.02, 1.0),
    )
    ax.add_artist(legend_city)

    # 6. Custom legend for precipitation sizes
    precip_vals = np.linspace(0, df["precip"].max(), 4)
    precip_sizes = np.interp(precip_vals, [0, df["precip"].max()], size_range)
    precip_handles = [
        plt.scatter([], [], s=s, color="gray", alpha=0.6, label=f"{v:.2f}")
        for v, s in zip(precip_vals, precip_sizes)
    ]
    ax.legend(
        handles=precip_handles,
        title="Precipitation",
        loc="lower left",
        bbox_to_anchor=(1.02, 0.0),
    )

    # 7. Title and axis labels
    ax.set_title("Daily weather: temperature vs humidity with precipitation (size)")
    ax.set_xlabel("Average relative humidity (%)")
    ax.set_ylabel("Average temperature (°F)")

    # 8. Save
    out_path = os.path.join(outdir, "weather_scatter.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    return out_path


def plot_global_temp_heatmap(df: pd.DataFrame, outdir: str) -> str:
    """Create a heatmap of global temperature anomalies by year and month."""

    month_cols = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # 1. Reshape wide → long
    long_df = df.melt(id_vars="Year", value_vars=month_cols,
                      var_name="Month", value_name="Anomaly")

    # 2. Map month abbreviations → numbers for chronological sort
    month_map = {m: i + 1 for i, m in enumerate(month_cols)}
    long_df["MonthNum"] = long_df["Month"].map(month_map)

    # 3. Pivot back to Year × MonthNum matrix
    matrix = long_df.pivot(index="Year", columns="MonthNum", values="Anomaly")

    # 4. Sort by year ascending
    matrix = matrix.sort_index()

    # 5. Figure
    fig, ax = plt.subplots(figsize=(10, 8))

    # 6. Heatmap
    sns.heatmap(
        matrix,
        ax=ax,
        cmap="coolwarm",
        vmin=-1.5,
        vmax=1.5,
        cbar_kws={"label": "Temperature anomaly (°C relative to 1951–1980)"},
        linewidths=0,
        linecolor="white",
    )

    # 7. X-ticks → month abbreviations rotated 45°
    ax.set_xticks(np.arange(len(month_cols)) + 0.5)
    ax.set_xticklabels(month_cols, rotation=45, ha="right")

    # 8. Labels and title
    ax.set_title("Global land–ocean temperature anomalies (1880–2025)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")

    # 9. Save
    out_path = os.path.join(outdir, "global_temp_heatmap.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    return out_path


def plot_minnesota_precip_line(df: pd.DataFrame, outdir: str) -> str:
    """Create a line chart of monthly precipitation by site over time."""

    df = df.copy()

    # 1. Create datetime column from year + month
    df["date"] = pd.to_datetime(
        df["year"].astype(str) + "-" + df["mo"].astype(str) + "-01"
    )

    # 2. Figure
    fig, ax = plt.subplots(figsize=(10, 6))

    # 3. Line plot
    sns.lineplot(
        data=df,
        x="date",
        y="precip",
        hue="site",
        ax=ax,
    )

    # 4. Title and axis labels
    ax.set_title("Monthly precipitation by Minnesota site (1927–1936)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Precipitation (inches)")

    # 5. Legend outside plot
    ax.legend(
        bbox_to_anchor=(1.05, 1),
        loc="upper left",
        title="Site",
    )

    # 6. Save
    out_path = os.path.join(outdir, "minnesota_precip_line.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    return out_path


def main() -> List[str]:
    """Run all visualizations and return a list of generated file paths."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    out_dir = os.path.join(base_dir, "output")
    ensure_output_dir(out_dir)
    figures: List[str] = []

    # Load and plot weather data
    weather_path = os.path.join(data_dir, "weather_data.csv")
    weather_df = pd.read_csv(weather_path)
    figures.append(plot_weather_heatmap(weather_df, out_dir))
    figures.append(plot_weather_scatter(weather_df, out_dir))

    # Load and plot global temperature anomalies
    global_path = os.path.join(data_dir, "global_temp.csv")
    global_df = pd.read_csv(global_path, skiprows=1)
    global_df = global_df.replace("***", pd.NA)
    for col in global_df.columns[1:]:
        global_df[col] = pd.to_numeric(global_df[col], errors="coerce")
    figures.append(plot_global_temp_heatmap(global_df, out_dir))

    # Load and plot Minnesota weather data
    minn_path = os.path.join(data_dir, "minnesota_weather.csv")
    minn_df = pd.read_csv(minn_path)
    figures.append(plot_minnesota_precip_line(minn_df, out_dir))

    return figures


if __name__ == "__main__":
    generated = main()
    print("Generated figures:")
    for path in generated:
        print(path)