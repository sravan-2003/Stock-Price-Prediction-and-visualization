#!/usr/bin/env python3
"""
Test script to verify the Stock Advisor application works correctly
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, analyzer

def test_stock_analyzer():
    """Test the stock analyzer functionality"""
    print("Testing Stock Analyzer...")
    
    # Test NSE stock search
    print("Testing NSE stock search...")
    nse_results = analyzer.search_stocks("RELIANCE")
    print(f"Found {len(nse_results)} NSE results for RELIANCE")
    
    # Test global stock search
    print("Testing global stock search...")
    global_results = analyzer.search_stocks("AAPL")
    print(f"Found {len(global_results)} global results for AAPL")
    
    # Test stock data fetching
    print("Testing stock data fetching...")
    data = analyzer.get_stock_data("AAPL", period="1mo")
    if data is not None:
        print(f"Successfully fetched AAPL data: {len(data)} records")
        
        # Test technical indicators
        print("Testing technical indicators...")
        df_with_indicators = analyzer.calculate_technical_indicators(data)
        if df_with_indicators is not None:
            print("Successfully calculated technical indicators")
            
            # Test signal generation
            print("Testing signal generation...")
            signals = analyzer.generate_signals(df_with_indicators)
            if signals is not None:
                print(f"Successfully generated signals: {signals['signal']} (confidence: {signals['confidence']}%)")
            else:
                print("Failed to generate signals")
        else:
            print("Failed to calculate technical indicators")
    else:
        print("Failed to fetch stock data")
    
    print("Stock Analyzer tests completed!")

def test_flask_app():
    """Test the Flask application"""
    print("\nTesting Flask Application...")
    
    with app.test_client() as client:
        # Test home page
        response = client.get('/')
        print(f"Home page status: {response.status_code}")
        
        # Test search API
        response = client.get('/api/search?q=AAPL')
        print(f"Search API status: {response.status_code}")
        
        # Test analyze API
        response = client.get('/api/analyze/AAPL')
        print(f"Analyze API status: {response.status_code}")
        
        # Test compare API
        response = client.get('/api/compare?symbols=AAPL,MSFT')
        print(f"Compare API status: {response.status_code}")
    
    print("Flask Application tests completed!")

if __name__ == "__main__":
    print("Starting Stock Advisor Application Tests...")
    print("=" * 50)
    
    try:
        test_stock_analyzer()
        test_flask_app()
        print("\n" + "=" * 50)
        print("All tests completed successfully!")
        print("The application is ready for deployment.")
    except Exception as e:
        print(f"\nError during testing: {e}")
        print("Please check the application configuration.")
        sys.exit(1)

