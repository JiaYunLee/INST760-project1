import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# --- Load & prep ---
df = pd.read_csv("big_box_home_improvement_dataset.csv")
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")
df = df.dropna(subset=["purchase_date", "total_after_discount"])
df = df[df["purchase_date"].dt.year == 2024].copy()  # keep 2024 (remove if not needed)

df["date"] = df["purchase_date"].dt.date
df["hour"] = df["purchase_date"].dt.hour
df["day_type"] = np.where(df["purchase_date"].dt.dayofweek >= 5, "Weekend", "Weekday")

# Revenue per day × hour
by_dh = (df.groupby(["day_type", "date", "hour"], as_index=False)["total_after_discount"]
           .sum()
           .rename(columns={"total_after_discount": "revenue"}))

# Within each date, convert to hourly share of that day’s revenue
day_totals = (by_dh.groupby(["day_type", "date"], as_index=False)["revenue"]
                .sum()
                .rename(columns={"revenue": "day_total"}))
by_dh = by_dh.merge(day_totals, on=["day_type", "date"], how="left")
by_dh["share"] = by_dh["revenue"] / by_dh["day_total"]

# Average share per hour for each day_type
mean_share = (by_dh.groupby(["day_type", "hour"], as_index=False)["share"]
              .mean()
              .sort_values(["day_type", "hour"]))

# --- Plot (seaborn FacetGrid bars) ---
sns.set_style("whitegrid")
g = sns.FacetGrid(mean_share, col="day_type", col_wrap=2, sharey=True, height=4, aspect=1.2)

# neutral color for most bars, accent for peak
neutral_color = "#808080"
accent_color = "#e74c3c"  # red accent for peak hour

def barpanel(data, **kwargs):
    # Find peak hour for this day type
    peak_hour = data.loc[data["share"].idxmax(), "hour"]
    
    # Create color list: accent for peak, neutral for others
    colors = [accent_color if hour == peak_hour else neutral_color for hour in data["hour"]]
    
    sns.barplot(data=data, x="hour", y="share", hue="hour", palette=colors, legend=False, **kwargs)

g.map_dataframe(barpanel, order=list(range(24)))

# Format each panel
ymax = mean_share["share"].max() * 1.15
for ax, (day,) in zip(g.axes.flat, mean_share[["day_type"]].drop_duplicates().itertuples(index=False, name=None)):
    sub = mean_share[mean_share["day_type"] == day]
    ax.set_ylim(0, ymax)
    ax.set_xlabel("Hour of day (0–23)")
    ax.set_ylabel("Share of daily revenue")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.set_xticks(range(0, 24, 2))
    # Light y-grid, hide extra spines
    ax.grid(axis="y", alpha=0.15)
    sns.despine(ax=ax, top=True, right=True)
    # Annotate the peak hour
    peak_row = sub.loc[sub["share"].idxmax()]
    ax.annotate(f"Peak {int(peak_row['hour'])}:00\n{peak_row['share']*100:.1f}%",
                xy=(peak_row["hour"], peak_row["share"]),
                xytext=(peak_row["hour"] + 0.6, peak_row["share"] + ymax*0.07),
                arrowprops=dict(arrowstyle="->", linewidth=1),
                fontsize=10)

g.set_titles("{col_name}")
g.fig.suptitle("Weekend revenue concentrates 18–22h; peak 21:00 (45%) vs Weekday peak 20:00 (33%)", y=1, fontsize=14)
plt.savefig("plot 4.png", dpi=300, bbox_inches="tight")
plt.tight_layout()
plt.show()
