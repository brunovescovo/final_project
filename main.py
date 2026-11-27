import os
import random
import statistics

import matplotlib
matplotlib.use("Agg")  # save the figures to files without opening windows
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from final_project.city import City

SEED = 2026
SIZE = 10
STEPS = 180  # 15 years of monthly steps
AREA_RATES = {0: (100, 200), 1: (50, 250), 2: (250, 350), 3: (150, 450)}
AREA_COLORS = {0: "#4C72B0", 1: "#DD8452", 2: "#55A868", 3: "#C44E52"}
AREA_NAMES = {0: "Area 0 (bottom-left)", 1: "Area 1 (bottom-right)",
              2: "Area 2 (top-left)", 3: "Area 3 (top-right)"}
REPORTS = "reports"


def last_price(place):
    """Most recent sale price of a place."""
    return place.price[max(place.price)]


def run_simulation(rule):
    """Runs the full simulation with the given rule and returns the city and its history."""
    random.seed(SEED)  # same seed -> same results every time
    city = City(SIZE, AREA_RATES, rule=rule)
    city.initialize()

    history = []  # one row per month: median listing price and number of sales
    for _ in range(STEPS):
        transactions = city.iterate()
        median_price = statistics.median(last_price(p) for p in city.places)
        history.append({"step": city.step, "median_price": median_price,
                        "sales": len(transactions)})
    return city, history


def host_wealth(city):
    """Wealth of each host: current profits + most recent price of every owned place."""
    wealth = []
    for host in city.hosts:
        value = host.profits
        for place_id in host.assets:
            value = value + last_price(city.places[place_id])
        wealth.append((value, host.area))
    return wealth


def plot_graph1(city):
    """Bar chart of host wealth, sorted from smallest to largest, coloured by area of origin."""
    wealth = sorted(host_wealth(city))
    values = [w / 1e6 for w, area in wealth]
    colors = [AREA_COLORS[area] for w, area in wealth]

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(range(len(values)), values, color=colors, width=0.85)
    for area in AREA_COLORS:
        ax.bar(0, 0, color=AREA_COLORS[area], label=AREA_NAMES[area])  # legend entries
    ax.set_xlabel("Hosts (sorted from smallest to largest wealth)")
    ax.set_ylabel("Wealth after 15 years (million €)")
    ax.set_title("Wealth of each host after 15 years, by area of origin")
    ax.set_xticks([])
    ax.legend(title="Area of origin", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(REPORTS, "graph1.png"), dpi=150)
    plt.close(fig)


def plot_graph2(history, version, initial_median):
    """Median listing price (top) and number of sales per year (bottom)."""
    years = [h["step"] / 12 for h in history]
    prices = [h["median_price"] / 1000 for h in history]
    sales_per_year = [sum(h["sales"] for h in history[y * 12:(y + 1) * 12]) for y in range(STEPS // 12)]

    if version == "v0":
        title = "Original rule (v0): buyers pay ALL their funds"
    else:
        title = "Modified rule (v1): buyers pay the asking price + 5%"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 2]})
    fig.suptitle(title, fontsize=14, fontweight="bold")

    # Top: price of a typical listing (median of the 100 most recent sale prices)
    ax1.plot(years, prices, color="#8B1A2B", linewidth=2.5, label="Median listing price")
    ax1.axhline(initial_median / 1000, color="grey", linestyle="--", linewidth=1,
                label="Initial median price")
    ax1.set_yscale("log")
    ax1.set_ylim(100, 20000)
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, pos: f"{v:,.0f}"))
    ax1.set_ylabel("Median listing price\n(thousand €, log scale)")
    ax1.annotate(f"x{prices[-1] * 1000 / initial_median:.1f} after 15 years",
                 xy=(years[-1], prices[-1]), xytext=(years[-1] - 4.5, prices[-1] * 2.2),
                 arrowprops=dict(arrowstyle="->", color="black"), fontsize=11)
    ax1.legend(loc="upper left", frameon=False)
    ax1.spines[["top", "right"]].set_visible(False)

    # Bottom: market activity
    ax2.bar([y + 0.5 for y in range(len(sales_per_year))], sales_per_year,
            width=0.8, color="#4C72B0")
    ax2.set_ylim(0, 600)
    last5 = sum(sales_per_year[-5:]) / 5
    ax2.text(STEPS / 12 - 0.2, 520, f"Last 5 years: {last5:.0f} sales per year (out of 100 listings)",
             ha="right", fontsize=11)
    ax2.set_ylabel("Sales per year")
    ax2.set_xlabel("Years of simulation")
    ax2.set_xlim(0, STEPS / 12)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(os.path.join(REPORTS, f"graph2_{version}.png"), dpi=150)
    plt.close(fig)


def main():
    os.makedirs(REPORTS, exist_ok=True)

    # Original model (v0): graph1 and graph2_v0
    city_v0, history_v0 = run_simulation("v0")
    initial_median = statistics.median(p.price[0] for p in city_v0.places)
    plot_graph1(city_v0)
    plot_graph2(history_v0, "v0", initial_median)

    # Modified rule (v1): graph2_v1 (same seed, so the same initial city)
    city_v1, history_v1 = run_simulation("v1")
    plot_graph2(history_v1, "v1", initial_median)

    print("Saved reports/graph1.png, reports/graph2_v0.png and reports/graph2_v1.png")


if __name__ == "__main__":
    main()
