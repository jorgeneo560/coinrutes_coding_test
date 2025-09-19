import requests
import time
import argparse
import threading
from functools import wraps

# ------------------------------
# Color Constants
# ------------------------------

GREEN = '\033[92m'
RED = '\033[91m'
RESET = '\033[0m'

# ------------------------------
# Rate Limiter Decorator
# ------------------------------

def rate_limiter(min_interval_sec):
    last_called = {}

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            name = func.__name__
            now = time.time()
            if name not in last_called or now - last_called[name] >= min_interval_sec:
                last_called[name] = now
                return func(*args, **kwargs)
            else:
                raise Exception(f"Rate limit exceeded for {name}")
        return wrapper
    return decorator

# ------------------------------
# Fetch and Normalize Order Books
# ------------------------------

@rate_limiter(2)
def fetch_coinbase():
    url = "https://api.exchange.coinbase.com/products/BTC-USD/book?level=2"
    resp = requests.get(url, timeout=5)
    data = resp.json()

    bids = [[float(price), float(size)] for price, size, _ in data.get("bids", [])]
    asks = [[float(price), float(size)] for price, size, _ in data.get("asks", [])]

    bids.sort(reverse=True)
    asks.sort()

    return bids, asks

@rate_limiter(2)
def fetch_gemini():
    url = "https://api.gemini.com/v1/book/BTCUSD?limit_bids=2000&limit_asks=2000"
    resp = requests.get(url, timeout=5)
    data = resp.json()

    bids = [[float(entry["price"]), float(entry["amount"])] for entry in data.get("bids", [])]
    asks = [[float(entry["price"]), float(entry["amount"])] for entry in data.get("asks", [])]

    bids.sort(reverse=True)
    asks.sort()

    return bids, asks

# ------------------------------
# Merge Order Books
# ------------------------------

def merge_books(*books):
    merged_bids = []
    merged_asks = []

    for bids, asks in books:
        merged_bids.extend(bids)
        merged_asks.extend(asks)

    merged_bids.sort(reverse=True)
    merged_asks.sort()

    return merged_bids, merged_asks

# ------------------------------
# Execution Price Calculation
# ------------------------------

def calc_execution_price(order_book, qty, is_buy):
    book = order_book[1] if is_buy else order_book[0]
    remaining = qty
    cost = 0.0

    for price, size in book:
        if remaining <= 0:
            break
        trade_size = min(size, remaining)
        cost += trade_size * price
        remaining -= trade_size

    if remaining > 0:
        return None  # Not enough liquidity

    return cost

# ------------------------------
# Parallel Fetch Functions
# ------------------------------

def fetch_coinbase_parallel(result_dict):
    """Fetch Coinbase data and store in result_dict"""
    try:
        cb_bids, cb_asks = fetch_coinbase()
        result_dict['cb_bids'] = cb_bids
        result_dict['cb_asks'] = cb_asks
    except Exception as e:
        print(f"[!] Error fetching Coinbase: {e}")
        result_dict['cb_bids'] = []
        result_dict['cb_asks'] = []

def fetch_gemini_parallel(result_dict):
    """Fetch Gemini data and store in result_dict"""
    try:
        gm_bids, gm_asks = fetch_gemini()
        result_dict['gm_bids'] = gm_bids
        result_dict['gm_asks'] = gm_asks
    except Exception as e:
        print(f"[!] Error fetching Gemini: {e}")
        result_dict['gm_bids'] = []
        result_dict['gm_asks'] = []

# ------------------------------
# Main Logic
# ------------------------------

def main():
    parser = argparse.ArgumentParser(description="BTC-USD Order Book Aggregator")
    parser.add_argument('--qty', type=float, default=10, help="Quantity of BTC to buy/sell (default: 10)")
    parser.add_argument('--interval', type=int, default=2, help="Update interval in seconds (default: 2)")
    args = parser.parse_args()
    qty = args.qty
    interval = args.interval

    print(f"BTC-USD Order Book Aggregator")
    print(f"Quantity: {qty} BTC")
    print(f"Update interval: {interval} seconds")
    print("Press Enter to stop...\n")

    # Flag to control the loop
    stop_flag = threading.Event()
    
    # Thread to monitor for Enter key press
    def wait_for_enter():
        input()
        stop_flag.set()
    
    enter_thread = threading.Thread(target=wait_for_enter, daemon=True)
    enter_thread.start()

    while not stop_flag.is_set():
        
        # Initialize shared dictionary to store results
        results = {}
        
        # Start both fetch operations in parallel
        coinbase_thread = threading.Thread(target=fetch_coinbase_parallel, args=(results,))
        gemini_thread = threading.Thread(target=fetch_gemini_parallel, args=(results,))
        
        coinbase_thread.start()
        gemini_thread.start()
        
        # Wait for both threads to complete
        coinbase_thread.join()
        gemini_thread.join()
        
        # Extract results
        cb_bids = results.get('cb_bids', [])
        cb_asks = results.get('cb_asks', [])
        gm_bids = results.get('gm_bids', [])
        gm_asks = results.get('gm_asks', [])

        # Merge all books
        bids, asks = merge_books((cb_bids, cb_asks), (gm_bids, gm_asks))

        # Calculate execution prices
        buy_price = calc_execution_price((bids, asks), qty, is_buy=True)
        sell_price = calc_execution_price((bids, asks), qty, is_buy=False)

        if buy_price is not None:
            print(f"{GREEN}To buy {qty} BTC: ${buy_price:,.2f}{RESET}")
        else:
            print(f"{RED}Not enough liquidity to buy {qty} BTC{RESET}")

        if sell_price is not None:
            print(f"{GREEN}To sell {qty} BTC: ${sell_price:,.2f}{RESET}")
        else:
            print(f"{RED}Not enough liquidity to sell {qty} BTC{RESET}")
        
        print("-" * 40)
        
        
        # Wait for the specified interval or until stop flag is set
        if stop_flag.wait(timeout=interval):
            break

    print("\nStopped by user.")



if __name__ == "__main__":
    main()