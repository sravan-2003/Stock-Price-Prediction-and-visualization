from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objs as go
import plotly.utils
import json
import ta
from datetime import datetime, timedelta
import secrets
import requests
from bs4 import BeautifulSoup
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stock_advisor.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Optional: set your Google OAuth Client ID here or via environment in production
app.config['GOOGLE_CLIENT_ID'] = ''

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FavoriteStock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

class Portfolio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    buy_price = db.Column(db.Float, nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Stock Data and Analysis Functions
class StockAnalyzer:
    def __init__(self):
        self.nse_stocks = self._load_nse_stocks()
        self.global_stocks = {
            'AAPL': 'Apple Inc.',
            'MSFT': 'Microsoft Corporation',
            'GOOGL': 'Alphabet Inc.',
            'AMZN': 'Amazon.com Inc.',
            'TSLA': 'Tesla Inc.',
            'META': 'Meta Platforms Inc.',
            'NVDA': 'NVIDIA Corporation',
            'JPM': 'JPMorgan Chase & Co.',
            'JNJ': 'Johnson & Johnson',
            'V': 'Visa Inc.',
            'WMT': 'Walmart Inc.',
            'PG': 'Procter & Gamble Co.',
            'UNH': 'UnitedHealth Group Inc.',
            'HD': 'Home Depot Inc.',
            'MA': 'Mastercard Inc.'
        }
    
    def _load_nse_stocks(self):
        """Load NSE stock symbols and names"""
        # Fallback to a basic list for reliability
        return {
            'RELIANCE': 'Reliance Industries',
            'TCS': 'Tata Consultancy Services',
            'HDFCBANK': 'HDFC Bank',
            'INFY': 'Infosys',
            'HINDUNILVR': 'Hindustan Unilever',
            'ITC': 'ITC Limited',
            'SBIN': 'State Bank of India',
            'BHARTIARTL': 'Bharti Airtel',
            'KOTAKBANK': 'Kotak Mahindra Bank',
            'LT': 'Larsen & Toubro',
            'WIPRO': 'Wipro Limited',
            'ASIANPAINT': 'Asian Paints',
            'NESTLEIND': 'Nestle India',
            'ULTRACEMCO': 'UltraTech Cement',
            'TITAN': 'Titan Company'
        }
    
    def get_stock_data(self, symbol, period='1y'):
        """Fetch stock data with multiple fallback strategies"""
        print(f"Getting data for symbol: {symbol}")
        
        # Always use mock data for reliability in demo
        print(f"Using mock data for {symbol} (demo mode)")
        return self._generate_mock_data(symbol)
    
    def _generate_mock_data(self, symbol):
        """Generate mock stock data for demonstration"""
        import pandas as pd
        import numpy as np
        from datetime import datetime, timedelta
        
        # Generate 252 days of data (1 year)
        dates = pd.date_range(end=datetime.now(), periods=252, freq='D')
        
        # Generate realistic stock price data
        np.random.seed(hash(symbol) % 2**32)  # Consistent seed based on symbol
        
        # Starting price based on symbol (in INR)
        base_prices = {
            'AAPL': 15000, 'MSFT': 30000, 'GOOGL': 250000, 'TSLA': 20000, 
            'AMZN': 300000, 'META': 30000, 'RELIANCE': 2500, 'TCS': 3500,
            'HDFCBANK': 1500, 'INFY': 1500, 'WIPRO': 400, 'ASIANPAINT': 3000,
            'NESTLEIND': 20000, 'ULTRACEMCO': 6000, 'TITAN': 2500,
            'NVDA': 50000, 'JPM': 20000, 'JNJ': 15000, 'V': 25000,
            'WMT': 40000, 'PG': 15000, 'UNH': 50000, 'HD': 35000, 'MA': 40000
        }
        start_price = base_prices.get(symbol.upper(), 100)
        
        # Generate price series with trend and volatility
        returns = np.random.normal(0.0005, 0.02, 252)  # Daily returns
        prices = [start_price]
        
        for ret in returns[1:]:
            new_price = prices[-1] * (1 + ret)
            prices.append(max(new_price, 1))  # Ensure positive prices
        
        # Generate volume data
        base_volume = 1000000
        volume = np.random.lognormal(13, 0.5, 252).astype(int)
        
        # Create DataFrame
        data = pd.DataFrame({
            'Open': prices,
            'High': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'Low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'Close': prices,
            'Volume': volume
        }, index=dates)
        
        # Ensure High >= Low and High >= Close >= Low
        data['High'] = data[['Open', 'High', 'Close']].max(axis=1)
        data['Low'] = data[['Open', 'Low', 'Close']].min(axis=1)
        
        print(f"Generated mock data for {symbol}, shape: {data.shape}")
        return data
    
    def calculate_technical_indicators(self, data):
        """Calculate technical indicators using simple pandas operations"""
        print(f"Calculating indicators for {len(data)} data points")
        
        if data is None or len(data) < 20:
            print(f"Insufficient data: {len(data) if data is not None else 'None'}")
            return None
        
        try:
            df = data.copy()
            
            # Ensure we have Close column
            if 'Close' not in df.columns:
                print("Missing Close column")
                return None
            
            # Simple Moving Averages
            df['SMA_20'] = df['Close'].rolling(window=20).mean()
            df['SMA_50'] = df['Close'].rolling(window=50).mean()
            print("SMA calculated")
            
            # RSI Calculation
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))
            print("RSI calculated")
            
            # MACD Calculation
            exp1 = df['Close'].ewm(span=12).mean()
            exp2 = df['Close'].ewm(span=26).mean()
            df['MACD'] = exp1 - exp2
            df['MACD_signal'] = df['MACD'].ewm(span=9).mean()
            df['MACD_histogram'] = df['MACD'] - df['MACD_signal']
            print("MACD calculated")
            
            # Bollinger Bands
            df['BB_middle'] = df['Close'].rolling(window=20).mean()
            bb_std = df['Close'].rolling(window=20).std()
            df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
            df['BB_lower'] = df['BB_middle'] - (bb_std * 2)
            print("Bollinger Bands calculated")
            
            print("All indicators calculated successfully")
            return df
            
        except Exception as e:
            print(f"Error calculating indicators: {e}")
            return None
    
    def generate_signals(self, df):
        """Generate BUY/SELL/HOLD signals with confidence scores and detailed predictions"""
        print("Generating signals...")
        
        if df is None or len(df) < 50:
            print(f"Insufficient data for signals: {len(df) if df is not None else 'None'}")
            return None
        
        try:
            # Get the latest data point
            latest = df.iloc[-1]
            signals = []
            confidence = 0
            reasons = []
            
            # RSI Signal
            rsi = latest.get('RSI', 50)
            if rsi < 30:
                signals.append('BUY')
                confidence += 0.3
                reasons.append(f"RSI is oversold ({rsi:.1f}) - Good buying opportunity")
            elif rsi > 70:
                signals.append('SELL')
                confidence -= 0.3
                reasons.append(f"RSI is overbought ({rsi:.1f}) - Consider selling")
            else:
                signals.append('HOLD')
                reasons.append(f"RSI is neutral ({rsi:.1f}) - No clear signal")
            
            # MACD Signal
            macd = latest.get('MACD', 0)
            macd_signal = latest.get('MACD_signal', 0)
            if macd > macd_signal:
                signals.append('BUY')
                confidence += 0.25
                reasons.append("MACD above signal line - Bullish momentum")
            elif macd < macd_signal:
                signals.append('SELL')
                confidence -= 0.25
                reasons.append("MACD below signal line - Bearish momentum")
            else:
                signals.append('HOLD')
                reasons.append("MACD neutral - No clear trend")
            
            # SMA Signal
            close = latest.get('Close', 0)
            sma_20 = latest.get('SMA_20', close)
            sma_50 = latest.get('SMA_50', close)
            
            if close > sma_20 > sma_50:
                signals.append('BUY')
                confidence += 0.2
                reasons.append("Price above both SMAs - Strong uptrend")
            elif close < sma_20 < sma_50:
                signals.append('SELL')
                confidence -= 0.2
                reasons.append("Price below both SMAs - Strong downtrend")
            else:
                signals.append('HOLD')
                reasons.append("Mixed SMA signals - Sideways movement")
            
            # Bollinger Bands Signal
            bb_upper = latest.get('BB_upper', close)
            bb_lower = latest.get('BB_lower', close)
            bb_middle = latest.get('BB_middle', close)
            
            if close < bb_lower:
                signals.append('BUY')
                confidence += 0.15
                reasons.append("Price below lower Bollinger Band - Oversold")
            elif close > bb_upper:
                signals.append('SELL')
                confidence -= 0.15
                reasons.append("Price above upper Bollinger Band - Overbought")
            else:
                signals.append('HOLD')
                reasons.append("Price within Bollinger Bands - Normal range")
            
            # Determine final signal
            buy_count = signals.count('BUY')
            sell_count = signals.count('SELL')
            
            if buy_count > sell_count:
                final_signal = 'BUY'
                prediction = "STRONG BUY" if buy_count >= 3 else "BUY"
            elif sell_count > buy_count:
                final_signal = 'SELL'
                prediction = "STRONG SELL" if sell_count >= 3 else "SELL"
            else:
                final_signal = 'HOLD'
                prediction = "HOLD"
            
            # Normalize confidence to 0-100
            confidence = max(0, min(100, (confidence + 1) * 50))
            
            # Generate price target
            price_target = self._calculate_price_target(close, final_signal, confidence)
            
            print(f"Final signal: {final_signal}, Confidence: {confidence}%")
            
            return {
                'signal': final_signal,
                'prediction': prediction,
                'confidence': round(confidence, 2),
                'reasons': reasons,
                'price_target': price_target,
                'rsi': round(rsi, 2),
                'macd': round(macd, 4),
                'sma_20': round(sma_20, 2),
                'sma_50': round(sma_50, 2),
                'bb_upper': round(bb_upper, 2),
                'bb_lower': round(bb_lower, 2),
                'bb_middle': round(bb_middle, 2),
                'current_price': round(close, 2)
            }
            
        except Exception as e:
            print(f"Error in generate_signals: {e}")
            return None
    
    def _calculate_price_target(self, current_price, signal, confidence):
        """Calculate price target based on signal and confidence"""
        if signal == 'BUY':
            # Bullish target: 5-15% upside
            target_percent = 5 + (confidence / 100) * 10
            target_price = current_price * (1 + target_percent / 100)
            return {
                'target_price': round(target_price, 2),
                'upside_percent': round(target_percent, 2),
                'description': f"Target: ₹{target_price:,.2f} (+{target_percent:.1f}%)"
            }
        elif signal == 'SELL':
            # Bearish target: 5-15% downside
            target_percent = 5 + (confidence / 100) * 10
            target_price = current_price * (1 - target_percent / 100)
            return {
                'target_price': round(target_price, 2),
                'downside_percent': round(target_percent, 2),
                'description': f"Target: ₹{target_price:,.2f} (-{target_percent:.1f}%)"
            }
        else:
            # Hold: small range
            return {
                'target_price': round(current_price, 2),
                'range_percent': 5,
                'description': f"Range: ₹{current_price * 0.975:,.2f} - ₹{current_price * 1.025:,.2f}"
            }
    
    def search_stocks(self, query):
        """Search for stocks by symbol or name"""
        query = query.upper()
        results = []
        
        # Search NSE stocks
        for symbol, name in self.nse_stocks.items():
            if query in symbol or query in name.upper():
                results.append({
                    'symbol': symbol,
                    'name': name,
                    'exchange': 'NSE'
                })
        
        # Search global stocks
        for symbol, name in self.global_stocks.items():
            if query in symbol or query in name.upper():
                results.append({
                    'symbol': symbol,
                    'name': name,
                    'exchange': 'NYSE/NASDAQ'
                })
        
        return results[:10]  # Limit to 10 results

# Initialize stock analyzer
analyzer = StockAnalyzer()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password')
    
    return render_template('login.html', google_client_id=app.config.get('GOOGLE_CLIENT_ID'))


@app.route('/api/auth/google', methods=['POST'])
def auth_google():
    data = request.get_json() or {}
    id_token = data.get('id_token') or data.get('credential')
    if not id_token:
        return jsonify({'error': 'id_token required'}), 400

    # Verify token with Google's tokeninfo endpoint
    try:
        resp = requests.get('https://oauth2.googleapis.com/tokeninfo', params={'id_token': id_token}, timeout=5)
        if not resp.ok:
            return jsonify({'error': 'Invalid token'}), 400

        info = resp.json()
        # Optionally verify audience if GOOGLE_CLIENT_ID configured
        client_id = app.config.get('GOOGLE_CLIENT_ID')
        if client_id and info.get('aud') != client_id:
            return jsonify({'error': 'Token audience mismatch'}), 400

        email = info.get('email')
        name = info.get('name') or email.split('@')[0]
        if not email:
            return jsonify({'error': 'Email not found in token'}), 400

        user = User.query.filter_by(email=email).first()
        if not user:
            # create user with random password hash
            random_pw = secrets.token_urlsafe(16)
            user = User(username=name, email=email, password_hash=generate_password_hash(random_pw))
            db.session.add(user)
            db.session.commit()

        # Log the user in
        login_user(user)
        return jsonify({'success': True, 'username': user.username})

    except requests.RequestException as e:
        return jsonify({'error': 'Failed to verify token'}), 500


@app.route('/set_currency/<currency>')
def set_currency(currency):
    currency = currency.upper()
    if currency not in ('INR', 'USD'):
        return jsonify({'error': 'Unsupported currency'}), 400
    session['currency'] = currency
    return jsonify({'success': True, 'currency': currency})

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('signup.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken')
            return render_template('signup.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return redirect(url_for('dashboard'))
    
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/analysis')
def analysis():
    return render_template('analysis.html')

@app.route('/comparison')
def comparison():
    return render_template('comparison.html')

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/api/search')
def search_stocks():
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
    
    results = analyzer.search_stocks(query)
    return jsonify(results)

@app.route('/api/analyze/<symbol>')
def analyze_stock(symbol):
    print(f"Analyzing stock: {symbol}")
    
    try:
        # Get stock data
        data = analyzer.get_stock_data(symbol)
        if data is None:
            return jsonify({'error': f'Unable to fetch data for {symbol}'}), 404
        
        print(f"Data shape: {data.shape}")
        
        # Calculate technical indicators
        df_with_indicators = analyzer.calculate_technical_indicators(data)
        if df_with_indicators is None:
            return jsonify({'error': 'Failed to calculate technical indicators'}), 400
        
        # Generate signals
        signals = analyzer.generate_signals(df_with_indicators)
        if signals is None:
            return jsonify({'error': 'Failed to generate signals'}), 400
        
        # Prepare chart data
        chart_data = {
            'dates': df_with_indicators.index.strftime('%Y-%m-%d').tolist(),
            'close': df_with_indicators['Close'].fillna(0).tolist(),
            'sma_20': df_with_indicators['SMA_20'].fillna(0).tolist(),
            'sma_50': df_with_indicators['SMA_50'].fillna(0).tolist(),
            'bb_upper': df_with_indicators['BB_upper'].fillna(0).tolist(),
            'bb_lower': df_with_indicators['BB_lower'].fillna(0).tolist(),
            'volume': df_with_indicators['Volume'].fillna(0).tolist()
        }
        
        print(f"Analysis completed successfully for {symbol}")
        return jsonify({
            'symbol': symbol,
            'signals': signals,
            'chart_data': chart_data
        })
        
    except Exception as e:
        print(f"Error in analyze_stock: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error analyzing stock: {str(e)}'}), 500

@app.route('/api/compare')
def compare_stocks():
    symbols = request.args.get('symbols', '').split(',')
    if not symbols or symbols == ['']:
        return jsonify({'error': 'No symbols provided'}), 400
    
    results = []
    for symbol in symbols:
        symbol = symbol.strip()
        if not symbol:
            continue
            
        data = analyzer.get_stock_data(symbol)
        if data is None:
            continue
            
        df_with_indicators = analyzer.calculate_technical_indicators(data)
        if df_with_indicators is None:
            continue
            
        signals = analyzer.generate_signals(df_with_indicators)
        if signals is None:
            continue
        
        # Get stock name
        name = analyzer.nse_stocks.get(symbol, symbol)
        if symbol.endswith('.NS'):
            name = analyzer.nse_stocks.get(symbol[:-3], symbol)
        
        results.append({
            'symbol': symbol,
            'name': name,
            'signals': signals
        })
    
    # Sort by BUY confidence (highest first)
    results.sort(key=lambda x: x['signals']['confidence'] if x['signals']['signal'] == 'BUY' else -x['signals']['confidence'], reverse=True)
    
    # Add ranking
    for i, result in enumerate(results):
        result['rank'] = i + 1
    
    return jsonify(results)

@app.route('/api/portfolio')
@login_required
def get_portfolio():
    holdings = Portfolio.query.filter_by(user_id=current_user.id).all()
    portfolio_data = []
    
    for holding in holdings:
        data = analyzer.get_stock_data(holding.symbol)
        if data is not None:
            current_price = data['Close'].iloc[-1]
            profit_loss = (current_price - holding.buy_price) * holding.quantity
            roi = ((current_price - holding.buy_price) / holding.buy_price) * 100
            
            portfolio_data.append({
                'id': holding.id,
                'symbol': holding.symbol,
                'quantity': holding.quantity,
                'buy_price': holding.buy_price,
                'current_price': round(current_price, 2),
                'profit_loss': round(profit_loss, 2),
                'roi': round(roi, 2),
                'total_value': round(current_price * holding.quantity, 2)
            })
    
    return jsonify(portfolio_data)


@app.route('/api/portfolio/<int:holding_id>', methods=['DELETE'])
@login_required
def delete_holding(holding_id):
    holding = Portfolio.query.get(holding_id)
    if not holding:
        return jsonify({'error': 'Holding not found'}), 404

    # Ensure the current user owns this holding
    if holding.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        db.session.delete(holding)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete holding'}), 500

@app.route('/api/portfolio', methods=['POST'])
@login_required
def add_to_portfolio():
    data = request.get_json()
    symbol = data.get('symbol')
    quantity = float(data.get('quantity', 0))
    buy_price = float(data.get('buy_price', 0))
    
    if not symbol or quantity <= 0 or buy_price <= 0:
        return jsonify({'error': 'Invalid data'}), 400
    
    # Check if already exists
    existing = Portfolio.query.filter_by(user_id=current_user.id, symbol=symbol).first()
    if existing:
        return jsonify({'error': 'Stock already in portfolio'}), 400
    
    holding = Portfolio(
        user_id=current_user.id,
        symbol=symbol,
        quantity=quantity,
        buy_price=buy_price
    )
    db.session.add(holding)
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/api/favorites')
@login_required
def get_favorites():
    favorites = FavoriteStock.query.filter_by(user_id=current_user.id).all()
    return jsonify([{'symbol': f.symbol, 'name': f.name} for f in favorites])

@app.route('/api/favorites', methods=['POST'])
@login_required
def add_favorite():
    data = request.get_json()
    symbol = data.get('symbol')
    name = data.get('name', symbol)
    
    if not symbol:
        return jsonify({'error': 'Symbol required'}), 400
    
    # Check if already exists
    existing = FavoriteStock.query.filter_by(user_id=current_user.id, symbol=symbol).first()
    if existing:
        return jsonify({'error': 'Already in favorites'}), 400
    
    favorite = FavoriteStock(
        user_id=current_user.id,
        symbol=symbol,
        name=name
    )
    db.session.add(favorite)
    db.session.commit()
    
    return jsonify({'success': True})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

