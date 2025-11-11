#!/usr/bin/env python3
"""
Simple test to verify the Stock Advisor works
"""

from app import analyzer

def test_basic_functionality():
    print("Testing Stock Advisor...")
    
    # Test 1: Generate mock data
    print("\n1. Testing mock data generation...")
    data = analyzer.get_stock_data("AAPL")
    if data is not None:
        print(f"✅ Mock data generated: {data.shape}")
    else:
        print("❌ Failed to generate mock data")
        return False
    
    # Test 2: Calculate technical indicators
    print("\n2. Testing technical indicators...")
    df_with_indicators = analyzer.calculate_technical_indicators(data)
    if df_with_indicators is not None:
        print(f"✅ Technical indicators calculated: {df_with_indicators.shape}")
        print(f"   Columns: {list(df_with_indicators.columns)}")
    else:
        print("❌ Failed to calculate technical indicators")
        return False
    
    # Test 3: Generate signals
    print("\n3. Testing signal generation...")
    signals = analyzer.generate_signals(df_with_indicators)
    if signals is not None:
        print(f"✅ Signals generated: {signals['signal']} (confidence: {signals['confidence']}%)")
    else:
        print("❌ Failed to generate signals")
        return False
    
    # Test 4: Search functionality
    print("\n4. Testing search functionality...")
    search_results = analyzer.search_stocks("AAPL")
    if search_results:
        print(f"✅ Search works: Found {len(search_results)} results")
    else:
        print("❌ Search failed")
        return False
    
    print("\n🎉 All tests passed! The Stock Advisor is working correctly.")
    return True

if __name__ == "__main__":
    test_basic_functionality()

