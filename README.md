# BTC-USD Order Book Aggregator

A real-time cryptocurrency order book aggregator that combines data from multiple exchanges (Coinbase and Gemini) to provide optimal execution prices for Bitcoin trading.

## Features

- **Multi-Exchange Aggregation**: Combines order books from Coinbase and Gemini
- **Parallel Data Fetching**: Simultaneous API calls for improved performance
- **Real-time Updates**: Continuous monitoring with configurable intervals
- **Execution Price Calculation**: Calculate costs for buying/selling specific quantities
- **Rate Limiting**: Built-in protection against API rate limits
- **Colored Output**: Visual indicators for price information 

## Prerequisites

- Python 3.7 or higher
- Internet connection for API access

## Installation


1. **Install required dependencies**:
   ```bash
   pip install requests
   ```

   Or install from requirements file:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

Run with default settings (1 BTC quantity, 2-second intervals):
```bash
python coinrutes.py
```

### Advanced Usage

**Specify custom quantity**:
```bash
python coinrutes.py --qty 10.0
```

**Change update interval**:
```bash
python coinrutes.py --interval 5
```

**Combine options**:
```bash
python coinrutes.py --qty 5.0 --interval 10
```

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--qty` | Quantity of BTC to buy/sell | 10 |
| `--interval` | Update interval in seconds | 2 |

### Stopping the Application

Press `Enter` at any time to stop the monitoring loop.

## Output Explanation

The application displays:

1. **Exchange Data Counts**: Number of orders fetched from each exchange
2. **Buy Price**: Cost to purchase the specified BTC quantity
3. **Sell Price**: Revenue from selling the specified BTC quantity


### Sample Output

```
BTC-USD Order Book Aggregator
Quantity: 1.0 BTC
Update interval: 2 seconds
Press Enter to stop...

To buy 1.0 BTC: $110,250.50
To sell 1.0 BTC: $110,200.25


## API Information

### Exchanges Used

1. **Coinbase Pro**: 
   - Endpoint: `https://api.exchange.coinbase.com/products/BTC-USD/book?level=2`
   - Provides full order book depth

2. **Gemini**: 
   - Endpoint: `https://api.gemini.com/v1/book/BTCUSD?limit_bids=2000&limit_asks=2000`
   - Limited to 2000 orders per side

### Rate Limiting

- Both exchanges are rate-limited to 1 request per 2 seconds
- Parallel execution ensures optimal performance within limits

## Technical Details

### Architecture

- **Modular Design**: Separate functions for fetching, merging, and calculating
- **Thread-Safe**: Uses threading for parallel API calls
- **Error Handling**: Graceful handling of API failures
- **Data Validation**: Ensures order book integrity

### Order Book Merging

1. Fetches bids and asks from both exchanges
2. Combines all orders into unified books
3. Sorts bids (highest to lowest) and asks (lowest to highest)
4. Calculates execution prices across merged liquidity

### Execution Price Calculation

The application simulates market orders by:
1. Walking through the order book
2. Filling orders at available prices
3. Calculating total cost/revenue
4. Handling insufficient liquidity scenarios

## Troubleshooting

### Common Issues

**No data displayed**:
- Check internet connection
- Verify API endpoints are accessible
- Wait for rate limiting cooldown

**Rate limit errors**:
- Increase the interval between updates
- Default 2-second rate limiting should prevent this

**Installation issues**:
```bash
# Update pip
pip install --upgrade pip

# Install requests
pip install requests
```

### Error Messages

- `Rate limit exceeded`: Wait and try again
- `Error fetching [Exchange]`: Temporary API issue
- `Not enough liquidity`: Insufficient orders for the quantity

## Development

### Project Structure

```
coinrutes/
├── coinrutes.py        # Main application
├── README.md          # This file
└── requirements.txt   # Dependencies
```


## License

This project is open source. See LICENSE file for details.

## Disclaimer

This tool is for educational and informational purposes only. Always verify prices and execute trades through official exchange interfaces. The authors are not responsible for any trading decisions or losses.