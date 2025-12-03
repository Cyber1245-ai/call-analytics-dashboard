"""
charts.py — Generate charts from call analytics data using matplotlib.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime


def plot_calls_by_day(calls_by_day: dict, output_path: str):
    """
    Plot a bar chart of call volume per day.

    Args:
        calls_by_day: Dict mapping date strings to call counts
        output_path: File path to save the PNG chart
    """
    dates = [datetime.strptime(d, "%Y-%m-%d") for d in calls_by_day.keys()]
    counts = list(calls_by_day.values())

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.bar(dates, counts, color="#00C48C", width=0.8)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    fig.autofmt_xdate()
    ax.set_title("Call Volume by Day", fontsize=14, fontweight="bold")
    ax.set_ylabel("Calls")
    ax.set_xlabel("Date")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_status_breakdown(status_breakdown: dict, output_path: str):
    """
    Plot a pie chart of call status breakdown.

    Args:
        status_breakdown: Dict mapping status strings to counts
        output_path: File path to save the PNG chart
    """
    colors = {
        "answered": "#00C48C",
        "no-answer": "#FFA500",
        "failed": "#FF4444",
        "dry-run": "#AAAAAA",
    }
    labels = list(status_breakdown.keys())
    sizes = list(status_breakdown.values())
    chart_colors = [colors.get(l, "#888888") for l in labels]

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(sizes, labels=labels, colors=chart_colors, autopct="%1.1f%%", startangle=140)
    ax.set_title("Call Status Breakdown", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_calls_by_hour(calls_by_hour: dict, output_path: str):
    """
    Plot a bar chart of call distribution by hour of day.

    Args:
        calls_by_hour: Dict mapping hour (0-23) to call counts
        output_path: File path to save the PNG chart
    """
    hours = list(calls_by_hour.keys())
    counts = list(calls_by_hour.values())
    labels = [f"{h}:00" for h in hours]

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.bar(hours, counts, color="#4A90D9", width=0.7)
    ax.set_xticks(hours[::2])
    ax.set_xticklabels(labels[::2], rotation=45)
    ax.set_title("Call Distribution by Hour", fontsize=14, fontweight="bold")
    ax.set_ylabel("Calls")
    ax.set_xlabel("Hour of Day")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
