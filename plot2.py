import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# --- Load & prep ---
df = pd.read_csv("big_box_home_improvement_dataset.csv")
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")

# filter 2024 data only
df_2024 = df[df["purchase_date"].dt.year == 2024]

# aggregate revenue by retailer
rev_by_retailer = (
    df_2024.groupby("retailer", as_index=False)["total_after_discount"]
           .sum()
           .rename(columns={"total_after_discount": "revenue"})
           .sort_values("revenue", ascending=False)   # descending to show highest revenue first
)

# --- Plot ---
sns.set_style("whitegrid")
fig, ax = plt.subplots(figsize=(8, 5))

sns.barplot(
    data=rev_by_retailer, 
    x="revenue", y="retailer", 
    color="steelblue", ax=ax
)

# add direct labels
for i, v in enumerate(rev_by_retailer["revenue"]):
    ax.text(v, i, f" ${v:,.0f}", va="center", fontsize=9)

# declutter
ax.set_title("Costco Leads 2024 Revenue, Followed by Menards and 84 Lumber", fontsize=14, weight="bold")
ax.set_xlabel("Revenue (USD)")
ax.set_ylabel("")

# Remove redundant tick labels, keep only baseline 0
ax.set_xticks([0])  # Only show baseline at 0
ax.set_xticklabels(["0"])  # Label the baseline
ax.tick_params(axis='x', which='major', length=0)  # Remove tick marks

sns.despine(left=True, bottom=True)

plt.tight_layout()
plt.savefig("plot 2.png", dpi=300, bbox_inches="tight")
plt.show()
