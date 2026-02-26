# ============================================================
#  HR Analytics & Employee Attrition Dashboard
#  Single-Cell Google Colab Script
# ============================================================

# ── 0. Install / import ──────────────────────────────────────
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from IPython.display import display, HTML

# ── 1. Generate Realistic HR Data ────────────────────────────
np.random.seed(42)
N = 2500

departments = ['Engineering', 'Sales', 'Marketing', 'HR', 'Finance']

df = pd.DataFrame({
    'Emp_ID': [f'EMP{str(i).zfill(4)}' for i in range(1, N + 1)],
    'Department': np.random.choice(departments, size=N,
                                   p=[0.35, 0.25, 0.20, 0.10, 0.10]),
    'Monthly_Income_EGP': np.random.uniform(15000, 90000, N).round(2),
    'Performance_Rating': np.random.randint(1, 6, N),
    'Distance_From_Home_km': np.random.randint(1, 101, N),
    'Years_At_Company': np.random.randint(0, 21, N),
})

# Attrition logic: risk factors → weighted probability
def attrition_prob(row):
    base = 0.08
    if row['Distance_From_Home_km'] > 40:
        base += 0.12
    if row['Monthly_Income_EGP'] < 25000:
        base += 0.15
    if row['Performance_Rating'] <= 2:
        base += 0.10
    return min(base, 0.85)

probs = df.apply(attrition_prob, axis=1)
df['Attrition'] = np.where(np.random.random(N) < probs, 'Yes', 'No')

# Verify ~15-20 % attrition rate; nudge if needed
actual_rate = (df['Attrition'] == 'Yes').mean()
print(f"Overall Attrition Rate: {actual_rate:.1%}")

# ── 2. Calculate HR KPIs ──────────────────────────────────────
total_employees   = len(df)
attrition_rate    = (df['Attrition'] == 'Yes').mean() * 100
avg_income        = df['Monthly_Income_EGP'].mean()
avg_years         = df['Years_At_Company'].mean()

print(f"Total Employees   : {total_employees:,}")
print(f"Attrition Rate    : {attrition_rate:.1f}%")
print(f"Avg Monthly Income: EGP {avg_income:,.0f}")
print(f"Avg Years at Co.  : {avg_years:.1f} yrs")

# ── 3. Colour Palette ─────────────────────────────────────────
C_VIOLET  = '#7C3AED'   # Deep Violet
C_TEAL    = '#0D9488'   # Teal
C_SLATE   = '#475569'   # Slate
C_ROSE    = '#E11D48'   # accent for 'Yes'
C_BG      = '#1E1E2E'   # chart background
C_GRID    = '#2D2D44'
C_TEXT    = '#E2E8F0'
C_SUBTEXT = '#94A3B8'

LAYOUT_BASE = dict(
    paper_bgcolor=C_BG,
    plot_bgcolor=C_BG,
    font=dict(family='Segoe UI, Arial', color=C_TEXT, size=12),
    margin=dict(l=50, r=30, t=60, b=50),
    # NOTE: 'legend' is intentionally NOT in LAYOUT_BASE so each figure
    # can supply its own legend config without a duplicate-kwarg TypeError.
    xaxis=dict(gridcolor=C_GRID, zerolinecolor=C_GRID),
    yaxis=dict(gridcolor=C_GRID, zerolinecolor=C_GRID),
)
# Shared legend style applied per figure individually
LEGEND_STYLE = dict(bgcolor='rgba(0,0,0,0)', bordercolor=C_GRID)

# ── 4. Figure 1 – Attrition Rate by Department (Horiz Bar) ───
dept_stats = (df.groupby('Department')['Attrition']
               .apply(lambda s: (s == 'Yes').mean() * 100)
               .reset_index(name='Attrition_Rate')
               .sort_values('Attrition_Rate'))

fig_dept = go.Figure(go.Bar(
    x=dept_stats['Attrition_Rate'],
    y=dept_stats['Department'],
    orientation='h',
    marker=dict(
        color=dept_stats['Attrition_Rate'],
        colorscale=[[0, C_TEAL], [0.5, C_VIOLET], [1, C_ROSE]],
        showscale=False,
        line=dict(color='rgba(0,0,0,0)')
    ),
    text=dept_stats['Attrition_Rate'].round(1).astype(str) + '%',
    textposition='outside',
    textfont=dict(color=C_TEXT, size=11),
))
fig_dept.update_layout(
    **LAYOUT_BASE,
    legend=LEGEND_STYLE,
    title=dict(text='Attrition Risk by Department', font=dict(size=16, color=C_TEXT), x=0.02),
    xaxis_title='Attrition Rate (%)',
    yaxis_title='',
)

# ── 5. Figure 2 – Salary Distribution vs Attrition (Box) ─────
fig_salary = go.Figure()
for label, color in [('No', C_TEAL), ('Yes', C_ROSE)]:
    subset = df[df['Attrition'] == label]['Monthly_Income_EGP']
    fig_salary.add_trace(go.Box(
        y=subset,
        name='Stayed' if label == 'No' else 'Left',
        marker_color=color,
        line_color=color,
        fillcolor=color.replace(')', ', 0.25)').replace('rgb', 'rgba') if 'rgb' in color else color,
        boxmean='sd',
    ))
fig_salary.update_layout(
    **LAYOUT_BASE,
    legend=LEGEND_STYLE,
    title=dict(text='Salary Distribution vs Attrition', font=dict(size=16, color=C_TEXT), x=0.02),
    yaxis_title='Monthly Income (EGP)',
    xaxis_title='',
    showlegend=True,
)

# ── 6. Figure 3 – Commute vs Tenure Scatter ──────────────────
fig_scatter = go.Figure()
for label, color, name in [('No', C_TEAL, 'Stayed'), ('Yes', C_ROSE, 'Left (Flight Risk)')]:
    subset = df[df['Attrition'] == label]
    fig_scatter.add_trace(go.Scatter(
        x=subset['Distance_From_Home_km'],
        y=subset['Years_At_Company'],
        mode='markers',
        name=name,
        marker=dict(
            color=color,
            size=5,
            opacity=0.55,
            line=dict(width=0)
        ),
    ))
fig_scatter.update_layout(
    **LAYOUT_BASE,
    legend=dict(**LEGEND_STYLE, x=0.01, y=0.98),
    title=dict(text='Flight Risk: Commute vs Tenure', font=dict(size=16, color=C_TEXT), x=0.02),
    xaxis_title='Distance From Home (km)',
    yaxis_title='Years at Company',
)

# ── 7. Convert figures to HTML fragments ─────────────────────
dept_html    = fig_dept.to_html(full_html=False, include_plotlyjs=False)
salary_html  = fig_salary.to_html(full_html=False, include_plotlyjs=False)
scatter_html = fig_scatter.to_html(full_html=False, include_plotlyjs=False)

# ── 8. Build full HTML dashboard ─────────────────────────────
kpi_cards = f"""
  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-icon">👥</div>
      <div class="kpi-value">{total_employees:,}</div>
      <div class="kpi-label">Total Employees</div>
    </div>
    <div class="kpi-card kpi-danger">
      <div class="kpi-icon">📉</div>
      <div class="kpi-value">{attrition_rate:.1f}%</div>
      <div class="kpi-label">Attrition Rate</div>
    </div>
    <div class="kpi-card kpi-teal">
      <div class="kpi-icon">💰</div>
      <div class="kpi-value">EGP {avg_income:,.0f}</div>
      <div class="kpi-label">Avg Monthly Income</div>
    </div>
    <div class="kpi-card kpi-violet">
      <div class="kpi-icon">🏢</div>
      <div class="kpi-value">{avg_years:.1f} yrs</div>
      <div class="kpi-label">Avg Tenure</div>
    </div>
  </div>
"""

html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>HR Attrition Dashboard</title>
  <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap" rel="stylesheet"/>
  <style>
    :root {{
      --bg:        #121212;
      --surface:   #1E1E2E;
      --surface2:  #252538;
      --border:    #2D2D44;
      --violet:    #7C3AED;
      --teal:      #0D9488;
      --rose:      #E11D48;
      --text:      #E2E8F0;
      --subtext:   #94A3B8;
      --radius:    14px;
    }}
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: 'DM Sans', sans-serif;
      min-height: 100vh;
      padding: 0 0 48px;
    }}

    /* ── Header ── */
    header {{
      background: linear-gradient(135deg, #0f0f1a 0%, #1a1030 60%, #0e1a20 100%);
      border-bottom: 1px solid var(--border);
      padding: 28px 40px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .header-left h1 {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 1.75rem;
      font-weight: 700;
      background: linear-gradient(90deg, #a78bfa, #2dd4bf);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      letter-spacing: -0.5px;
    }}
    .header-left p {{
      color: var(--subtext);
      font-size: 0.85rem;
      margin-top: 4px;
    }}
    .header-badge {{
      background: rgba(124,58,237,0.15);
      border: 1px solid rgba(124,58,237,0.35);
      color: #a78bfa;
      font-size: 0.78rem;
      font-weight: 600;
      padding: 6px 14px;
      border-radius: 20px;
      letter-spacing: 0.5px;
    }}

    /* ── Main wrapper ── */
    main {{
      max-width: 1400px;
      margin: 0 auto;
      padding: 32px 40px 0;
    }}

    /* ── Section label ── */
    .section-label {{
      font-size: 0.72rem;
      font-weight: 600;
      letter-spacing: 1.5px;
      text-transform: uppercase;
      color: var(--subtext);
      margin-bottom: 14px;
    }}

    /* ── KPI Grid ── */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 18px;
      margin-bottom: 32px;
    }}
    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px 24px;
      position: relative;
      overflow: hidden;
      transition: transform 0.2s, box-shadow 0.2s;
    }}
    .kpi-card::before {{
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3px;
      background: var(--teal);
      border-radius: var(--radius) var(--radius) 0 0;
    }}
    .kpi-card.kpi-danger::before  {{ background: var(--rose); }}
    .kpi-card.kpi-teal::before    {{ background: var(--teal); }}
    .kpi-card.kpi-violet::before  {{ background: var(--violet); }}
    .kpi-card:hover {{
      transform: translateY(-3px);
      box-shadow: 0 8px 30px rgba(0,0,0,0.4);
    }}
    .kpi-icon {{ font-size: 1.4rem; margin-bottom: 10px; }}
    .kpi-value {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 1.6rem;
      font-weight: 700;
      color: var(--text);
      line-height: 1;
    }}
    .kpi-label {{
      font-size: 0.8rem;
      color: var(--subtext);
      margin-top: 6px;
      font-weight: 400;
    }}

    /* ── Chart Grid ── */
    .charts-row {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 20px;
    }}
    .chart-full {{ margin-bottom: 0; }}
    .chart-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 6px 6px 2px;
      overflow: hidden;
    }}

    /* ── Footer ── */
    footer {{
      text-align: center;
      color: var(--subtext);
      font-size: 0.78rem;
      margin-top: 40px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
    }}

    @media (max-width: 900px) {{
      .kpi-grid, .charts-row {{ grid-template-columns: 1fr 1fr; }}
    }}
    @media (max-width: 560px) {{
      .kpi-grid {{ grid-template-columns: 1fr; }}
      main {{ padding: 20px 16px 0; }}
    }}
  </style>
</head>
<body>

<header>
  <div class="header-left">
    <h1>HR Analytics &amp; Attrition Dashboard</h1>
    <p>People Analytics · 2,500 Employees · FY 2024</p>
  </div>
  <span class="header-badge">LIVE REPORT</span>
</header>

<main>
  <div class="section-label">Key Performance Indicators</div>
  {kpi_cards}

  <div class="section-label">Attrition Analysis</div>
  <div class="charts-row">
    <div class="chart-card">{dept_html}</div>
    <div class="chart-card">{salary_html}</div>
  </div>

  <div class="section-label">Flight Risk Mapping</div>
  <div class="chart-card chart-full">{scatter_html}</div>

  <footer>
    Generated by People Analytics Team &nbsp;·&nbsp; Powered by Python + Plotly
  </footer>
</main>

</body>
</html>
"""

# ── 9. Save HTML ──────────────────────────────────────────────
output_file = 'HR_Attrition_Dashboard.html'
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html_template)

print(f"\n✅ Dashboard saved → {output_file}")

# ── 10. Auto-download in Colab ────────────────────────────────
try:
    from google.colab import files
    files.download(output_file)
    print("⬇️  Download triggered automatically.")
except ImportError:
    print("ℹ️  Not running in Colab – open the saved HTML file manually.")
