"""
Alerts Dashboard - Summarizes number of alerts per region with different timeframes
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
import os

# Determine the correct path
if os.path.exists('data/alarms.csv'):
    data_path = 'data/alarms.csv'
    output_dir = 'data'
else:
    data_path = '../data/alarms.csv'
    output_dir = '../data'

# Load data
df = pd.read_csv(data_path)

# Parse timestamp
df['time'] = pd.to_datetime(df['time'])
df['date'] = df['time'].dt.date
df['week'] = df['time'].dt.isocalendar().week
df['year'] = df['time'].dt.year
df['month'] = df['time'].dt.to_period('M')
df['hour'] = df['time'].dt.hour
df['date_week'] = df['time'].dt.to_period('W').astype(str)

print(f"Total alerts: {len(df)}")
print(f"Date range: {df['time'].min()} to {df['time'].max()}")
print(f"Unique cities: {df['cities'].nunique()}")
print(f"Unique origins: {df['origin'].nunique()}")

# Get top regions
top_regions = df['cities'].value_counts().head(15)
print(f"\nTop 15 regions:")
print(top_regions)

# ============================================================
# 1. Alerts per Region - Overall
# ============================================================
alerts_by_city = df['cities'].value_counts().head(20)
fig1 = px.bar(
    x=alerts_by_city.values,
    y=alerts_by_city.index,
    orientation='h',
    title='Total Alerts by Region (Top 20)',
    labels={'x': 'Number of Alerts', 'y': 'Region'},
    color=alerts_by_city.values,
    color_continuous_scale='Reds'
)
fig1.update_layout(height=600, showlegend=False)
fig1.write_html(f'{output_dir}/dashboard_1_alerts_by_region.html')
print("\n✓ Dashboard 1 created: alerts_by_region.html")

# ============================================================
# 2. Daily Alerts Over Time (Last 90 days)
# ============================================================
last_90_days = df[df['time'] >= df['time'].max() - timedelta(days=90)]
daily_alerts = last_90_days.groupby('date').size()

fig2 = px.line(
    x=daily_alerts.index,
    y=daily_alerts.values,
    title='Daily Alerts (Last 90 Days)',
    labels={'x': 'Date', 'y': 'Number of Alerts'},
    markers=True
)
fig2.update_layout(height=400, hovermode='x unified')
fig2.write_html(f'{output_dir}/dashboard_2_daily_alerts.html')
print("✓ Dashboard 2 created: daily_alerts.html")

# ============================================================
# 3. Weekly Alerts Over Time
# ============================================================
weekly_alerts = last_90_days.groupby('date_week').size()

fig3 = px.bar(
    x=weekly_alerts.index,
    y=weekly_alerts.values,
    title='Weekly Alerts (Last 90 Days)',
    labels={'x': 'Week', 'y': 'Number of Alerts'},
    color=weekly_alerts.values,
    color_continuous_scale='Blues'
)
fig3.update_layout(height=400, showlegend=False)
fig3.write_html(f'{output_dir}/dashboard_3_weekly_alerts.html')
print("✓ Dashboard 3 created: weekly_alerts.html")

# ============================================================
# 4. Hourly Distribution
# ============================================================
hourly_alerts = df.groupby('hour').size()

fig4 = px.bar(
    x=hourly_alerts.index,
    y=hourly_alerts.values,
    title='Alerts by Hour of Day',
    labels={'x': 'Hour (24h)', 'y': 'Number of Alerts'},
    color=hourly_alerts.values,
    color_continuous_scale='Greens'
)
fig4.update_layout(height=400, showlegend=False)
fig4.write_html(f'{output_dir}/dashboard_4_hourly_distribution.html')
print("✓ Dashboard 4 created: hourly_distribution.html")

# ============================================================
# 5. Top Regions - Daily Trend (Last 30 days)
# ============================================================
last_30_days = df[df['time'] >= df['time'].max() - timedelta(days=30)]
top_5_cities = last_30_days['cities'].value_counts().head(5).index

daily_by_region = last_30_days[last_30_days['cities'].isin(top_5_cities)].groupby(['date', 'cities']).size().reset_index(name='count')

fig5 = px.line(
    daily_by_region,
    x='date',
    y='count',
    color='cities',
    title='Daily Alerts - Top 5 Regions (Last 30 Days)',
    labels={'date': 'Date', 'count': 'Number of Alerts', 'cities': 'Region'},
    markers=True
)
fig5.update_layout(height=500, hovermode='x unified')
fig5.write_html(f'{output_dir}/dashboard_5_top_regions_trend.html')
print("✓ Dashboard 5 created: top_regions_trend.html")

# ============================================================
# 6. Alerts by Origin
# ============================================================
alerts_by_origin = df['origin'].value_counts()

fig6 = px.pie(
    values=alerts_by_origin.values,
    names=alerts_by_origin.index,
    title='Alerts by Origin/Threat Source'
)
fig6.write_html(f'{output_dir}/dashboard_6_alerts_by_origin.html')
print("✓ Dashboard 6 created: alerts_by_origin.html")

# ============================================================
# 7. Comprehensive Multi-Panel Dashboard
# ============================================================
fig7 = make_subplots(
    rows=2, cols=2,
    subplot_titles=('Top 10 Regions', 'Daily Trend (Last 30 Days)',
                    'Alerts by Origin', 'Hourly Distribution'),
    specs=[[{"type": "bar"}, {"type": "scatter"}],
           [{"type": "pie"}, {"type": "bar"}]]
)

# Top 10 regions
top_10 = df['cities'].value_counts().head(10)
fig7.add_trace(
    go.Bar(x=top_10.values, y=top_10.index, orientation='h', name='Alerts'),
    row=1, col=1
)

# Daily trend
daily_last30 = last_30_days.groupby('date').size()
fig7.add_trace(
    go.Scatter(x=daily_last30.index, y=daily_last30.values, mode='lines+markers', name='Daily'),
    row=1, col=2
)

# Alerts by origin
fig7.add_trace(
    go.Pie(labels=alerts_by_origin.index, values=alerts_by_origin.values, name='Origin'),
    row=2, col=1
)

# Hourly distribution
fig7.add_trace(
    go.Bar(x=hourly_alerts.index, y=hourly_alerts.values, name='Hourly'),
    row=2, col=2
)

fig7.update_xaxes(title_text="Number of Alerts", row=1, col=1)
fig7.update_yaxes(title_text="Region", row=1, col=1)
fig7.update_xaxes(title_text="Date", row=1, col=2)
fig7.update_yaxes(title_text="Alerts", row=1, col=2)
fig7.update_xaxes(title_text="Hour", row=2, col=2)
fig7.update_yaxes(title_text="Alerts", row=2, col=2)

fig7.update_layout(height=800, showlegend=False, title_text="Alerts Dashboard - Comprehensive Overview")
fig7.write_html(f'{output_dir}/dashboard_7_comprehensive.html')
print("✓ Dashboard 7 created: comprehensive.html")

# ============================================================
# 8. Heatmap: Regions vs Month
# ============================================================
heatmap_data = df.groupby(['month', 'cities']).size().reset_index(name='count')
top_regions_heatmap = df['cities'].value_counts().head(10).index
heatmap_filtered = heatmap_data[heatmap_data['cities'].isin(top_regions_heatmap)]
heatmap_pivot = heatmap_filtered.pivot(index='cities', columns='month', values='count').fillna(0)

fig8 = go.Figure(data=go.Heatmap(
    z=heatmap_pivot.values,
    x=heatmap_pivot.columns.astype(str),
    y=heatmap_pivot.index,
    colorscale='YlOrRd'
))
fig8.update_layout(
    title='Alerts Heatmap - Top 10 Regions Over Time',
    xaxis_title='Month',
    yaxis_title='Region',
    height=500
)
fig8.write_html(f'{output_dir}/dashboard_8_heatmap_regions.html')
print("✓ Dashboard 8 created: heatmap_regions.html")

# ============================================================
# Summary Statistics
# ============================================================
print("\n" + "="*50)
print("SUMMARY STATISTICS")
print("="*50)
print(f"Total Alerts: {len(df):,}")
print(f"Unique Regions: {df['cities'].nunique()}")
print(f"Unique Origins: {df['origin'].nunique()}")
print(f"Date Range: {df['time'].min().date()} to {df['time'].max().date()}")
print(f"Average Alerts per Day: {len(df) / (df['time'].max().date() - df['time'].min().date()).days:.1f}")
print(f"Peak Alerts (Single Day): {daily_alerts.max()}")
print(f"Most Alert-Prone Region: {top_regions.index[0]} ({top_regions.iloc[0]} alerts)")
print(f"Most Common Origin: {alerts_by_origin.index[0]} ({alerts_by_origin.iloc[0]} alerts)")

print("\n" + "="*50)
print("All dashboards created successfully!")
print("="*50)
