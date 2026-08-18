import json
import urllib.request
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker


def fetch_order_book(symbol="BTCUSDT", depth=500):
    url = f"https://api.binance.com/api/v3/depth?symbol={symbol}&limit={depth}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        print(f"❌ Error fetching order book: {e}")
        return None, None

    bids = [[float(price), float(qty)] for price, qty in data["bids"]]
    asks = [[float(price), float(qty)] for price, qty in data["asks"]]

    return bids, asks


def aggregate_depth_by_step(orders, step_size=10.0, is_bid=True):
    binned_orders = {}

    for price, qty in orders:
        if is_bid:
            bucket_price = (price // step_size) * step_size
        else:
            bucket_price = ((price // step_size) + 1) * step_size

        binned_orders[bucket_price] = (
            binned_orders.get(bucket_price, 0.0) + qty
        )

    sorted_prices = sorted(binned_orders.keys())
    sorted_volumes = [binned_orders[p] for p in sorted_prices]

    return sorted_prices, sorted_volumes


def plot_liquidity_levels(
    bids, asks, symbol, asset_unit, bin_step=10.0
):
    bid_prices, bid_vols = aggregate_depth_by_step(
        bids, step_size=bin_step, is_bid=True
    )
    ask_prices, ask_vols = aggregate_depth_by_step(
        asks, step_size=bin_step, is_bid=False
    )

    current_price = (bids[0][0] + asks[0][0]) / 2

    plt.figure(figsize=(12, 7))

    bar_height = bin_step * 0.85

    plt.barh(
        bid_prices,
        bid_vols,
        color="#26a69a",
        alpha=0.75,
        height=bar_height,
        label="Buy Liquidity (Bids)",
    )
    plt.barh(
        ask_prices,
        ask_vols,
        color="#ef5350",
        alpha=0.75,
        height=bar_height,
        label="Sell Liquidity (Asks)",
    )

    plt.axhline(
        current_price,
        color="black",
        linestyle="--",
        linewidth=1.8,
        label=f"Current Price: ${current_price:,.2f}",
    )

    max_bid_idx = bid_vols.index(max(bid_vols)) if bid_vols else 0
    max_ask_idx = ask_vols.index(max(ask_vols)) if ask_vols else 0

    max_bid_p, max_bid_v = bid_prices[max_bid_idx], bid_vols[max_bid_idx]
    max_ask_p, max_ask_v = ask_prices[max_ask_idx], ask_vols[max_ask_idx]

    plt.text(
        max_bid_v * 1.02,
        max_bid_p,
        f"  Wall: {max_bid_v:,.2f} {asset_unit} @ ${max_bid_p:,.2f}",
        color="#00695c",
        fontweight="bold",
        verticalalignment="center",
    )
    plt.text(
        max_ask_v * 1.02,
        max_ask_p,
        f"  Wall: {max_ask_v:,.2f} {asset_unit} @ ${max_ask_p:,.2f}",
        color="#c62828",
        fontweight="bold",
        verticalalignment="center",
    )

    ax = plt.gca()

    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("${x:,.2f}"))
    ax.xaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.2f}"))

    plt.title(
        f"Order Book Liquidity Walls — {symbol} (Grouped by ${bin_step:,.0f} Buckets)",
        fontsize=13,
        fontweight="bold",
    )
    plt.xlabel(f"Total Limit Volume Waiting ({asset_unit})")
    plt.ylabel("Price Level (USD)")
    plt.legend(loc="upper right")
    plt.grid(True, linestyle=":", alpha=0.5)
    plt.tight_layout()

    print("📊 Plotting clean Order Book Liquidity...")
    plt.show()


if __name__ == "__main__":
    symbol_input = (
        input("Enter symbol (default BTCUSDT): ").strip().upper() or "BTCUSDT"
    )
    step_input = (
        input(
            "Enter price grouping step in USD (e.g., 5, 10, 50, 100) [default 10]: "
        ).strip()
        or "10"
    )

    base_asset = (
        symbol_input.replace("USDT", "")
        .replace("BUSD", "")
        .replace("USDC", "")
    )

    bids_data, asks_data = fetch_order_book(
        symbol=symbol_input, depth=500
    )

    if bids_data and asks_data:
        plot_liquidity_levels(
            bids_data,
            asks_data,
            symbol_input,
            base_asset,
            bin_step=float(step_input),
        )