import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# ---- Load & prep ----
df = pd.read_csv("big_box_home_improvement_dataset.csv")
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")
df = df.dropna(subset=["purchase_date"])

# use all available data
df_all = df.copy()
df_all["month_per"] = df_all["purchase_date"].dt.to_period("M")

# ensure all months in the dataset appear (even if 0 txns)
min_date = df_all["purchase_date"].min()
max_date = df_all["purchase_date"].max()
all_months = pd.period_range(min_date.to_period("M"), max_date.to_period("M"), freq="M")

# flag discount per transaction
df_all["discount_applied"] = (df_all["bulk_discount_applied_%"].fillna(0) > 0).astype(int)

# monthly adoption rate
adopt = (df_all.groupby("month_per")["discount_applied"]
           .mean()
           .reindex(all_months, fill_value=0)
           .rename("adoption_rate"))
# monthly volume (txn count)
vol = (df_all.groupby("month_per")
         .size()
         .reindex(all_months, fill_value=0)
         .rename("txns"))

m = pd.concat([adopt, vol], axis=1).reset_index(names="month_per")
m["month_label"] = m["month_per"].dt.strftime("%b %Y")

# Create labels for every other month
m["display_label"] = ""
for i in range(len(m)):
    if i % 2 == 0:  # Every other month
        m.loc[m.index[i], "display_label"] = m.loc[m.index[i], "month_label"]
    else:
        m.loc[m.index[i], "display_label"] = ""

# ---- Plot ----
sns.set_style("whitegrid")
fig, ax = plt.subplots(1, 1, figsize=(10, 6))

# Calculate annual average for reference line
annual_avg = m["adoption_rate"].mean()

# Adoption rate line plot
sns.lineplot(
    data=m, x="month_label", y="adoption_rate",
    marker="o", linewidth=2, color="#2f6db3", ax=ax
)

# Set custom x-axis labels (every other month)
ax.set_xticks(range(len(m)))
ax.set_xticklabels(m["display_label"])

# Add horizontal reference line for annual average
ax.axhline(y=annual_avg, color="#d62728", linestyle="--", linewidth=1, alpha=0.7)

ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.grid(axis="y", alpha=0.05, linewidth=0.5)  
ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False) 

# Set y-axis to have max 5 ticks
ax.yaxis.set_major_locator(plt.MaxNLocator(nbins=5))
ax.set_ylabel("Discount adoption (%)")
ax.set_xlabel("")
plt.xticks(rotation=30)  

# Add direct label to the average line at the right edge
ax.annotate(f"Avg {annual_avg*100:.1f}%",
            xy=(len(m)-1, annual_avg),
            xytext=(5, 0), textcoords="offset points",
            va="center", ha="left", color="#d62728", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8))
# Find min and max months
min_idx = m['adoption_rate'].idxmin()
max_idx = m['adoption_rate'].idxmax()

# Label min point
min_month = m['month_label'].iloc[min_idx]
ax.annotate(f"Min: {m['adoption_rate'].iloc[min_idx]*100:.1f}%, {min_month}",
            xy=(min_idx, m['adoption_rate'].iloc[min_idx]),
            xytext=(10, -10), textcoords="offset points",
            va="top", ha="center", color="blue", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.1", facecolor="white", alpha=0.8))

# Label max point
max_month = m['month_label'].iloc[max_idx]
ax.annotate(f"Max: {m['adoption_rate'].iloc[max_idx]*100:.1f}%, {max_month}",
            xy=(max_idx, m['adoption_rate'].iloc[max_idx]),
            xytext=(10, 10), textcoords="offset points",
            va="bottom", ha="center", color="blue", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.1", facecolor="white", alpha=0.8))

# Title
fig.suptitle("Discount adoption dips in Nov ’24, rebounds to ~65% by Mar/Jul ’25.", y=0.98, fontsize=14, weight="bold")

plt.tight_layout()
plt.savefig("plot 5.png", dpi=300, bbox_inches="tight")
plt.show()
