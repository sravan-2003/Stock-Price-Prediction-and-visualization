# Stock Market Visualizer & Advisor

A comprehensive web application for stock market analysis, technical indicators, and investment recommendations.

## Features

- **Real-time Stock Data**: Fetch data for both Indian (NSE) and global stocks
- **Technical Analysis**: SMA, RSI, MACD, and Bollinger Bands indicators
- **Smart Signals**: BUY/SELL/HOLD recommendations with confidence scores
- **Interactive Charts**: Visual representation of stock data and indicators
- **Stock Comparison**: Compare multiple stocks with ranking system
- **Portfolio Tracking**: Track holdings with automatic P&L calculations
- **User Authentication**: Secure login/signup system
- **Search Suggestions**: Auto-complete stock search functionality

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd stock-advisor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to `http://localhost:5000`

## Usage

### Single Stock Analysis
1. Enter a stock symbol in the search box
2. Click "Analyze" to get technical analysis
3. View signals, confidence scores, and interactive charts

### Stock Comparison
1. Enter multiple stock symbols separated by commas
2. Click "Compare" to see ranked comparison
3. View which stock is the best buy based on confidence scores

### Portfolio Management
1. Sign up for an account
2. Add stocks to your portfolio with quantity and buy price
3. Track automatic profit/loss calculations and ROI

## API Endpoints

- `GET /api/search?q=query` - Search for stocks
- `GET /api/analyze/<symbol>` - Analyze single stock
- `GET /api/compare?symbols=sym1,sym2` - Compare multiple stocks
- `GET /api/portfolio` - Get user portfolio
- `POST /api/portfolio` - Add to portfolio
- `GET /api/favorites` - Get favorite stocks
- `POST /api/favorites` - Add to favorites

## Technical Indicators

- **SMA (Simple Moving Average)**: 20-day and 50-day moving averages
- **RSI (Relative Strength Index)**: 14-day RSI for overbought/oversold signals
- **MACD**: Moving Average Convergence Divergence
- **Bollinger Bands**: 20-day Bollinger Bands with 2 standard deviations

## Signal Generation

The system generates BUY/SELL/HOLD signals based on:
- RSI levels (oversold/overbought)
- MACD crossovers
- SMA trend analysis
- Bollinger Band position

Confidence scores range from 0-100% based on signal agreement.

## Deployment

The application is configured for deployment on Render.com:

1. Connect your GitHub repository to Render
2. The application will automatically deploy using the provided `render.yaml`
3. Access your live application at the provided Render URL

## Requirements

- Python 3.9+
- Flask
- yfinance
- pandas
- numpy
- plotly
- ta (Technical Analysis library)

## License

This project is open source and available under the MIT License.

