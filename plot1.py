import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime

# Load the dataset
df = pd.read_csv('big_box_home_improvement_dataset.csv')

# Convert purchase_date to datetime
df['purchase_date'] = pd.to_datetime(df['purchase_date'])

# Create quarter mapping
def get_quarter(date):
    """Convert date to quarter (Q1, Q2, Q3, Q4)"""
    month = date.month
    if month in [1, 2, 3]:
        return 'Q1'
    elif month in [4, 5, 6]:
        return 'Q2'
    elif month in [7, 8, 9]:
        return 'Q3'
    else:
        return 'Q4'

# Add quarter column
df['quarter'] = df['purchase_date'].apply(get_quarter)

# Filter for 2024 data only
df_2024 = df[df['purchase_date'].dt.year == 2024]

# Remove rows with missing project_type
df_clean = df_2024.dropna(subset=['project_type'])

# Group by project_type and quarter, calculate total revenue
revenue_by_quarter = df_clean.groupby(['project_type', 'quarter'])['total_after_discount'].sum().reset_index()

# Get unique project types for faceting, ordered by total revenue (descending)
project_revenue_totals = df_clean.groupby('project_type')['total_after_discount'].sum().sort_values(ascending=False)
project_types = project_revenue_totals.index.tolist()

# Create the visualization
fig, axes = plt.subplots(4, 5, figsize=(20, 16))
fig.suptitle('Q2 Shows Peak Revenue Across Most Project Types', fontsize=20, fontweight='bold', y=1)
fig.text(0.5, 0.97, 'Total Revenue by Project Type Across Quarters in 2024', fontsize=14, ha='center', style='italic', color='gray')

# Flatten axes for easier iteration
axes_flat = axes.flatten()

for i, project_type in enumerate(project_types):
    ax = axes_flat[i]
    
    # Filter data for current project type
    project_data = revenue_by_quarter[revenue_by_quarter['project_type'] == project_type]
    
    # Ensure all quarters are present (fill missing with 0)
    quarters = ['Q1', 'Q2', 'Q3', 'Q4']
    quarter_revenue = []
    quarter_labels = []
    
    for q in quarters:
        q_data = project_data[project_data['quarter'] == q]
        if len(q_data) > 0:
            quarter_revenue.append(q_data['total_after_discount'].iloc[0])
        else:
            quarter_revenue.append(0)
        quarter_labels.append(q)
    
    # Create bar chart with neutral colors
    bars = ax.bar(quarter_labels, quarter_revenue, 
                  color='#3877BA', alpha=0.7, edgecolor='white', linewidth=0.5)
    
    # Add value labels inside bars (white text) or at end if bar is too small
    for bar, value in zip(bars, quarter_revenue):
        if value > 0:  # Only show labels for non-zero values
            bar_height = bar.get_height()
            max_height = max(quarter_revenue)
            
            # If bar is tall enough, put label inside (white text)
            if bar_height > max_height * 0.15:
                ax.text(bar.get_x() + bar.get_width()/2, bar_height/2,
                       f'${value:,.0f}', ha='center', va='center', 
                       fontsize=8, fontweight='bold', color='white')
            else:
                # If bar is too small, put label above
                ax.text(bar.get_x() + bar.get_width()/2, bar_height + max_height*0.02,
                       f'${value:,.0f}', ha='center', va='bottom', 
                       fontsize=8, fontweight='bold', color='black')
    
    # Customize the subplot
    ax.set_title(project_type, fontsize=10, fontweight='semibold', pad=10)
    
    # Only add y-axis label to the leftmost column
    if i % 5 == 0:
        ax.set_ylabel('Revenue ($)', fontsize=10)
    
    # xlabel
    ax.set_xlabel('', fontsize=10)
    
    # Lighten gridlines and borders for better chart-ink ratio
    ax.grid(True, alpha=0.15, linestyle='-', linewidth=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.3)
    ax.spines['bottom'].set_linewidth(0.3)
    
    # Lighten tick marks and reduce frequency
    ax.tick_params(axis='y', labelsize=8, colors='gray', length=3)
    ax.tick_params(axis='x', labelsize=9)
    
    # Set y-axis to start from 0
    ax.set_ylim(bottom=0)

# Hide unused subplots
for i in range(len(project_types), len(axes_flat)):
    axes_flat[i].set_visible(False)

# Adjust layout to prevent overlap
plt.tight_layout()
plt.subplots_adjust(top=0.95, hspace=0.3, wspace=0.3)

# Save the plot
plt.savefig('plot 1.png', dpi=300, bbox_inches='tight')
plt.show()

# Print summary statistics
print("Summary Statistics - 2024 Data:")
print("=" * 50)
for project_type in project_types:
    project_data = revenue_by_quarter[revenue_by_quarter['project_type'] == project_type]
    total_revenue = project_data['total_after_discount'].sum()
    print(f"{project_type}: ${total_revenue:,.2f}")

print(f"\nTotal Revenue Across All Projects (2024): ${df_clean['total_after_discount'].sum():,.2f}")
