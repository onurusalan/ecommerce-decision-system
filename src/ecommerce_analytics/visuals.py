from __future__ import annotations

import base64
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter


BG = "#F5F3EE"
INK = "#242424"
MUTED = "#70757D"
TEAL = "#218A82"
CORAL = "#C45B4B"
BLUE = "#4D67E8"
GRID = "#D9D7D0"


def _money_axis(value: float, _position: int) -> str:
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:.1f}m"
    if abs(value) >= 1_000:
        return f"£{value / 1_000:.0f}k"
    return f"£{value:.0f}"


def build_dashboard(
    metrics: dict[str, object],
    monthly: pd.DataFrame,
    countries: pd.DataFrame,
    products: pd.DataFrame,
    output_path: Path,
) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.titleweight": "bold"})
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    grid = fig.add_gridspec(12, 24, left=0.04, right=0.98, top=0.92, bottom=0.08, hspace=1.4, wspace=1.4)
    fig.text(0.04, 0.955, "E-COMMERCE DECISION SYSTEM", fontsize=11, color=TEAL, weight="bold")
    fig.text(0.04, 0.915, "Sales, cancellations and customer value", fontsize=24, color=INK, weight="bold")
    fig.text(0.98, 0.955, f"{metrics['date_min']}  →  {metrics['date_max']}", ha="right", fontsize=10, color=MUTED)

    cards = [
        ("NET SALES", f"£{float(metrics['net_sales']) / 1_000_000:.2f}m", TEAL),
        ("COMPLETED ORDERS", f"{int(metrics['completed_orders']):,}", BLUE),
        ("AVERAGE ORDER VALUE", f"£{float(metrics['average_order_value']):,.0f}", INK),
        ("CANCELLATION / GROSS", f"{float(metrics['cancellation_value_rate']):.1%}", CORAL),
    ]
    for index, (label, value, colour) in enumerate(cards):
        ax = fig.add_subplot(grid[0:2, index * 6 : (index + 1) * 6])
        ax.set_facecolor("#FFFFFF")
        ax.text(0.05, 0.72, label, transform=ax.transAxes, fontsize=9, color=MUTED, weight="bold")
        ax.text(0.05, 0.20, value, transform=ax.transAxes, fontsize=24, color=colour, weight="bold")
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#E4E1DA")

    ax_trend = fig.add_subplot(grid[3:8, 0:15])
    x = np.arange(len(monthly))
    ax_trend.plot(x, monthly["net_sales"], color=TEAL, linewidth=2.5, marker="o", markersize=3)
    ax_trend.fill_between(x, monthly["net_sales"], color=TEAL, alpha=0.10)
    ax_trend.set_title("Monthly net sales", loc="left", color=INK, fontsize=13)
    tick_step = max(1, len(monthly) // 8)
    ax_trend.set_xticks(x[::tick_step], monthly["month"].iloc[::tick_step], rotation=30, ha="right")
    ax_trend.yaxis.set_major_formatter(FuncFormatter(_money_axis))
    ax_trend.grid(axis="y", color=GRID, linewidth=0.8)

    ax_country = fig.add_subplot(grid[3:8, 16:24])
    top_countries = countries.head(7).sort_values("net_sales")
    ax_country.barh(top_countries["country"], top_countries["net_sales"], color=BLUE, alpha=0.85)
    ax_country.set_title("Top markets by net sales", loc="left", color=INK, fontsize=13)
    ax_country.xaxis.set_major_formatter(FuncFormatter(_money_axis))
    ax_country.grid(axis="x", color=GRID, linewidth=0.8)

    ax_cancel = fig.add_subplot(grid[9:12, 0:10])
    cancel_month = monthly.copy()
    ax_cancel.bar(np.arange(len(cancel_month)), cancel_month["cancellation_value_rate"] * 100, color=CORAL, alpha=0.85)
    ax_cancel.set_title("Cancellation value rate by month", loc="left", color=INK, fontsize=13)
    ax_cancel.set_xticks(x[::tick_step], monthly["month"].iloc[::tick_step], rotation=30, ha="right")
    ax_cancel.set_ylabel("% of gross sales")
    ax_cancel.grid(axis="y", color=GRID, linewidth=0.8)

    ax_products = fig.add_subplot(grid[9:12, 11:24])
    top_products = products.head(6).sort_values("net_sales")
    labels = top_products["stock_code"].astype(str).tolist()
    ax_products.barh(labels, top_products["net_sales"], color=TEAL, alpha=0.9)
    ax_products.set_title("Top stock codes by net sales", loc="left", color=INK, fontsize=13)
    ax_products.xaxis.set_major_formatter(FuncFormatter(_money_axis))
    ax_products.grid(axis="x", color=GRID, linewidth=0.8)

    for ax in (ax_trend, ax_country, ax_cancel, ax_products):
        ax.set_facecolor(BG)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=8)
    fig.text(0.04, 0.025, "Source: UCI Online Retail II · Net sales = gross sales − cancellation amount · Not profit", fontsize=9, color=MUTED)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180, facecolor=BG)
    plt.close(fig)


def build_html_dashboard(
    metrics: dict[str, object], dashboard_png: Path, output_path: Path
) -> None:
    encoded = base64.b64encode(dashboard_png.read_bytes()).decode("ascii")
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>E-Commerce Decision System</title>
  <style>
    :root {{ color-scheme: light; --bg:#f5f3ee; --ink:#242424; --muted:#70757d; --teal:#218a82; }}
    * {{ box-sizing:border-box; }} body {{ margin:0; background:var(--bg); color:var(--ink); font-family:Inter,Arial,sans-serif; }}
    main {{ max-width:1440px; margin:auto; padding:32px; }}
    .eyebrow {{ color:var(--teal); font-weight:700; letter-spacing:.08em; font-size:13px; }}
    h1 {{ margin:.35rem 0 .5rem; font-size:clamp(30px,5vw,58px); line-height:1.05; }}
    p {{ color:var(--muted); max-width:820px; line-height:1.6; }}
    img {{ width:100%; display:block; margin-top:28px; border:1px solid #dedbd4; box-shadow:0 16px 50px rgba(32,32,32,.08); }}
    footer {{ margin-top:18px; font-size:13px; color:var(--muted); }}
  </style>
</head>
<body><main>
  <div class="eyebrow">ONUR USALAN · BUSINESS ANALYSIS PORTFOLIO</div>
  <h1>E-Commerce Sales, Cancellations &amp; Customer Value</h1>
  <p>A reproducible decision-support view of {int(metrics['source_rows']):,} transaction lines. The analysis separates gross sales, cancellation value and net sales, and explicitly avoids presenting net sales as profit.</p>
  <img alt="Executive analytics dashboard" src="data:image/png;base64,{encoded}">
  <footer>Source: UCI Online Retail II · Analysis period {metrics['date_min']}–{metrics['date_max']}</footer>
</main></body></html>"""
    output_path.write_text(html, encoding="utf-8")
