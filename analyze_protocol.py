import json
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# Load the JSON data
with open('/Users/acd/FIGR/PROTOCOL.json', 'r') as f:
    data = json.load(f)

# Extract the time series points
points = data[0]['result']['data']['results'][0]['points']

# Create a DataFrame
df = pd.DataFrame(points, columns=['date', 'value'])
df['date'] = pd.to_datetime(df['date'])
df = df.sort_values('date').reset_index(drop=True)

# Calculate year-over-year % change
# For each date, find the value from one year ago
df['value_1y_ago'] = df['value'].shift(365)
df['yoy_pct_change'] = ((df['value'] - df['value_1y_ago']) / df['value_1y_ago']) * 100

# Calculate month-over-month % change (30 days ago)
df['value_1m_ago'] = df['value'].shift(30)
df['mom_pct_change'] = ((df['value'] - df['value_1m_ago']) / df['value_1m_ago']) * 100

# Calculate absolute dollar change (day-over-day)
df['value_change'] = df['value'].diff()

# Apply 7-day (1 week) rolling average to all metrics
df['yoy_pct_change_7d_avg'] = df['yoy_pct_change'].rolling(window=7, min_periods=1).mean()
df['mom_pct_change_7d_avg'] = df['mom_pct_change'].rolling(window=7, min_periods=1).mean()
df['value_change_7d_avg'] = df['value_change'].rolling(window=7, min_periods=1).mean()

# Calculate quarterly dollars added
df['quarter'] = df['date'].dt.to_period('Q')
quarterly_data = []

for quarter in df['quarter'].unique():
    quarter_df = df[df['quarter'] == quarter]
    if len(quarter_df) > 0:
        start_value = quarter_df.iloc[0]['value']
        end_value = quarter_df.iloc[-1]['value']
        dollars_added = end_value - start_value
        end_date = quarter_df['date'].max()

        # Check if this is the current incomplete quarter
        is_current_quarter = quarter == df['quarter'].max()

        quarterly_data.append({
            'quarter': quarter,
            'end_date': end_date,
            'dollars_added': dollars_added,
            'is_current': is_current_quarter,
            'days_in_quarter': len(quarter_df)
        })

quarterly_df = pd.DataFrame(quarterly_data)
quarterly_df['is_estimate'] = False

# Estimate the current quarter if it's incomplete
if len(quarterly_df) > 0 and quarterly_df.iloc[-1]['is_current']:
    current_q = quarterly_df.iloc[-1]
    quarter_period = current_q['quarter']

    # Get the actual start and end dates of the quarter
    quarter_start = quarter_period.start_time
    quarter_end = quarter_period.end_time
    total_days_in_quarter = (quarter_end - quarter_start).days + 1

    # Days elapsed so far
    days_elapsed = current_q['days_in_quarter']

    # Only estimate if quarter is incomplete
    if days_elapsed > 0 and days_elapsed < total_days_in_quarter:
        # Calculate daily average based on actual dollars added so far
        daily_avg = current_q['dollars_added'] / days_elapsed
        # Project for the entire quarter
        quarterly_df.loc[quarterly_df.index[-1], 'dollars_added'] = daily_avg * total_days_in_quarter
        quarterly_df.loc[quarterly_df.index[-1], 'is_estimate'] = True

# Filter quarterly data to 2024 onwards
quarterly_df_plot = quarterly_df[quarterly_df['end_date'] >= '2024-01-01'].copy()

# Filter out NaN values and start from 2024-01-01
df_plot = df[df['yoy_pct_change_7d_avg'].notna()].copy()
df_plot = df_plot[df_plot['date'] >= '2024-01-01']

# Create the plot with two y-axes
fig, ax1 = plt.subplots(figsize=(14, 8))

# Add alternating background colors for each quarter
quarters_for_shading = quarterly_df[quarterly_df['end_date'] >= '2024-01-01']
for idx, row in quarters_for_shading.iterrows():
    quarter_period = row['quarter']
    quarter_start = quarter_period.start_time
    quarter_end = quarter_period.end_time

    # Alternate between white (no color) and light grey
    if idx % 2 == 0:
        ax1.axvspan(quarter_start, quarter_end, facecolor='lightgrey', alpha=0.15, zorder=0)

# Left y-axis for percentage changes
ax1.plot(df_plot['date'], df_plot['yoy_pct_change_7d_avg'], linewidth=2, color='#013220', label='Year-over-Year %')
ax1.plot(df_plot['date'], df_plot['mom_pct_change_7d_avg'], linewidth=2, color='#FF6B35', label='Month-over-Month %')
ax1.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
ax1.set_xlabel('Date', fontsize=12)
ax1.set_ylabel('% Change', fontsize=12, color='black')
ax1.tick_params(axis='y', labelcolor='black')
ax1.grid(True, alpha=0.3)

# Right y-axis for absolute dollar changes and quarterly additions
ax2 = ax1.twinx()

# Plot absolute value change as a line
ax2.plot(df_plot['date'], df_plot['value_change_7d_avg'], linewidth=2, color='#10A19D',
         label='Daily $ Change', linestyle='-', alpha=0.8)

# Add is_estimate column if it doesn't exist
if 'is_estimate' not in quarterly_df_plot.columns:
    quarterly_df_plot['is_estimate'] = False

completed_q = quarterly_df_plot[quarterly_df_plot['is_estimate'] == False]
estimated_q = quarterly_df_plot[quarterly_df_plot['is_estimate'] == True]

if len(completed_q) > 0:
    ax2.scatter(completed_q['end_date'], completed_q['dollars_added'],
                color='#7B2CBF', s=100, marker='o', label='$ Added per Quarter', zorder=5)
if len(estimated_q) > 0:
    ax2.scatter(estimated_q['end_date'], estimated_q['dollars_added'],
                color='#7B2CBF', s=100, marker='o', facecolors='none',
                edgecolors='#7B2CBF', linewidths=2, label='$ Added (Est.)', zorder=5)

ax2.set_ylabel('Dollars (Daily Change & Quarterly Total)', fontsize=12, color='#7B2CBF')
ax2.tick_params(axis='y', labelcolor='#7B2CBF')

# Format y-axis to show values in millions/billions
def format_dollars(x, p):
    if abs(x) >= 1e9:
        return f'${x/1e9:.1f}B'
    else:
        return f'${x/1e6:.0f}M'

ax2.yaxis.set_major_formatter(plt.FuncFormatter(format_dollars))

# Combine legends
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='best', fontsize=11, framealpha=0.9)

plt.title('Outstanding Capital (Dollar) - % Change with 1-Week Sliding Average',
          fontsize=16, fontweight='bold')

# Format the plot
plt.tight_layout()

# Save the figure
plt.savefig('/Users/acd/FIGR/protocol_yoy_analysis.png', dpi=300, bbox_inches='tight')
print("Graph saved as 'protocol_yoy_analysis.png'")

# Print some summary statistics
print("\n=== Summary Statistics ===")
print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")
print(f"\nYoY % Change (7-day avg):")
print(f"  Mean: {df_plot['yoy_pct_change_7d_avg'].mean():.2f}%")
print(f"  Min: {df_plot['yoy_pct_change_7d_avg'].min():.2f}% (on {df_plot.loc[df_plot['yoy_pct_change_7d_avg'].idxmin(), 'date'].date()})")
print(f"  Max: {df_plot['yoy_pct_change_7d_avg'].max():.2f}% (on {df_plot.loc[df_plot['yoy_pct_change_7d_avg'].idxmax(), 'date'].date()})")

print(f"\nMoM % Change (7-day avg):")
print(f"  Mean: {df_plot['mom_pct_change_7d_avg'].mean():.2f}%")
print(f"  Min: {df_plot['mom_pct_change_7d_avg'].min():.2f}% (on {df_plot.loc[df_plot['mom_pct_change_7d_avg'].idxmin(), 'date'].date()})")
print(f"  Max: {df_plot['mom_pct_change_7d_avg'].max():.2f}% (on {df_plot.loc[df_plot['mom_pct_change_7d_avg'].idxmax(), 'date'].date()})")

print(f"\nDaily $ Change (7-day avg):")
print(f"  Mean: ${df_plot['value_change_7d_avg'].mean()/1e6:.1f}M per day")
print(f"  Min: ${df_plot['value_change_7d_avg'].min()/1e6:.1f}M (on {df_plot.loc[df_plot['value_change_7d_avg'].idxmin(), 'date'].date()})")
print(f"  Max: ${df_plot['value_change_7d_avg'].max()/1e6:.1f}M (on {df_plot.loc[df_plot['value_change_7d_avg'].idxmax(), 'date'].date()})")

# Show latest values
print(f"\nLatest data points:")
print(df_plot[['date', 'value', 'yoy_pct_change_7d_avg', 'mom_pct_change_7d_avg', 'value_change_7d_avg']].tail(10).to_string(index=False))

# Show quarterly data
print(f"\n=== Quarterly Dollars Added (from 2024) ===")
for _, row in quarterly_df_plot.iterrows():
    est_label = " (Estimated)" if row.get('is_estimate', False) else ""
    print(f"{row['quarter']}: ${row['dollars_added']/1e9:.2f}B{est_label}")

# Output in TSV format for easy copy/paste to Google Sheets
print(f"\n=== TSV Format (copy and paste into Google Sheets) ===")
print("Quarter\tDollars Added\tStatus")
for _, row in quarterly_df_plot.iterrows():
    status = "Estimated" if row.get('is_estimate', False) else "Actual"
    print(f"{row['quarter']}\t${row['dollars_added']/1e9:.2f}B\t{status}")
