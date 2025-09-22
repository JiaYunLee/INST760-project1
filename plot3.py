import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from math import ceil

# --- Load & prep ---
df = pd.read_csv("big_box_home_improvement_dataset.csv")
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")
df_2024 = df[df["purchase_date"].dt.year == 2024]

# Sum revenue by Department x Brand and rank within department
rev = (df_2024.groupby(["department", "brand"], as_index=False)["total_after_discount"]
               .sum()
               .rename(columns={"total_after_discount":"revenue"}))

# keep top 3 per department
rev["rank_in_dept"] = rev.sort_values(["department","revenue"], ascending=[True, False]) \
                         .groupby("department")["revenue"].rank(method="first", ascending=False)
top3 = rev[rev["rank_in_dept"] <= 3].copy()

# Calculate total revenue per department for ordering
dept_totals = top3.groupby("department")["revenue"].sum().sort_values(ascending=False)
dept_order = dept_totals.index.tolist()

# Keep only top 8 departments
top8_depts = dept_order[:8]
top3 = top3[top3["department"].isin(top8_depts)].copy()

# Order departments by total revenue
top3["department"] = pd.Categorical(top3["department"], categories=top8_depts, ordered=True)

# sort bars (low→high so longest sits at top of each facet after invert_yaxis)
top3["brand_order"] = top3.groupby("department")["revenue"].rank(method="first", ascending=False)

# --- Plot (FacetGrid small multiples, horizontal bars) ---
sns.set_style("whitegrid")
palette_accent = "#3776b6"   # accent color for rank 1
palette_muted  = "#bfbfbf"   # muted gray for rank 2–3

# Create 2x4 grid layout for top 8 departments
g = sns.FacetGrid(top3, col="department", col_wrap=4, sharex=True, sharey=False, height=2.5, aspect=1.0)

def panel_barplot(data, color=None, **kwargs):
    # order brands within this department
    data = data.sort_values("brand_order")
    # color mapping: top brand accent, others gray
    bar_colors = [palette_accent if r == 1 else palette_muted for r in data["rank_in_dept"]]
    ax = sns.barplot(data=data, y="brand", x="revenue", palette=bar_colors)
    # Make bars closer together by reducing spacing
    ax.set_ylim(-0.5, len(data)-0.5)
    # labels at bar ends + rank badges like "1 of 3"
    for p, r in zip(ax.patches, data["rank_in_dept"]):
        w = p.get_width()
        y = p.get_y() + p.get_height()/2
        ax.text(w, y, f" {int(w):,}", va="center", fontsize=8)    # declutter
    sns.despine(ax=ax, left=False, bottom=True)
    ax.set_ylabel("") ; ax.set_xlabel("")
    # put longest bar on top
    ax.invert_yaxis()

g.map_dataframe(panel_barplot)

# Titles & axis
g.set_titles("{col_name}", fontweight='semibold')
g.fig.suptitle('Makita and Samsung Dominate Top Department Revenues in 2024', fontsize=20, fontweight='bold', y=1)
g.fig.text(0.5, 0.92, 'Top 3 Brands by Department (Revenue, 2024)', fontsize=14, ha='center', style='italic', color='gray')
for ax in g.axes.flatten():
    ax.grid(False)
    # Format x-axis labels with commas
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
g.fig.supxlabel("Revenue (USD)")

# Reduce spacing between subplots for grid layout
plt.subplots_adjust(hspace=0.4, wspace=0.3)
plt.tight_layout()
plt.savefig("plot 3.png", dpi=300, bbox_inches="tight")
plt.show()
