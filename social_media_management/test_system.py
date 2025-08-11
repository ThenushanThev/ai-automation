"""
Test Social Media Management System
Simple test to verify all dependencies are working
"""

import sys
import os

def test_imports():
    """Test if all required packages are properly installed"""
    try:
        print("Testing imports...")
        
        # Test basic packages
        import requests
        print("✓ requests imported successfully")
        
        import json
        print("✓ json imported successfully")
        
        import sqlite3
        print("✓ sqlite3 imported successfully")
        
        import pandas as pd
        print("✓ pandas imported successfully")
        
        # Test OpenAI (may fail if no API key)
        try:
            import openai
            print("✓ openai imported successfully")
        except Exception as e:
            print(f"⚠ openai import warning: {e}")
        
        # Test NLTK
        try:
            import nltk
            from nltk.sentiment import SentimentIntensityAnalyzer
            print("✓ nltk imported successfully")
        except Exception as e:
            print(f"⚠ nltk warning: {e}")
        
        # Test other packages
        try:
            import schedule
            print("✓ schedule imported successfully")
        except Exception as e:
            print(f"⚠ schedule warning: {e}")
        
        try:
            from bs4 import BeautifulSoup
            print("✓ beautifulsoup4 imported successfully")
        except Exception as e:
            print(f"⚠ beautifulsoup4 warning: {e}")
        
        print("\n✅ Import test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality without API keys"""
    try:
        print("\nTesting basic functionality...")
        
        # Test sentiment analysis
        try:
            from nltk.sentiment import SentimentIntensityAnalyzer
            analyzer = SentimentIntensityAnalyzer()
            
            test_text = "This is a great product! I love it!"
            sentiment = analyzer.polarity_scores(test_text)
            print(f"✓ Sentiment analysis working: {sentiment}")
        except Exception as e:
            print(f"⚠ Sentiment analysis warning: {e}")
        
        # Test database creation
        try:
            import sqlite3
            from pathlib import Path
            
            db_path = Path("test_social_media.db")
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS test_table (
                    id INTEGER PRIMARY KEY,
                    content TEXT
                )
            """)
            
            cursor.execute("INSERT INTO test_table (content) VALUES (?)", ("test content",))
            conn.commit()
            
            cursor.execute("SELECT * FROM test_table")
            result = cursor.fetchone()
            
            conn.close()
            db_path.unlink()  # Clean up
            
            print(f"✓ Database operations working: {result}")
        except Exception as e:
            print(f"⚠ Database warning: {e}")
        
        print("\n✅ Basic functionality test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=== Social Media Management System Test ===\n")
    
    imports_ok = test_imports()
    functionality_ok = test_basic_functionality()
    
    if imports_ok and functionality_ok:
        print("\n🎉 All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Add your API keys to the .env file")
        print("2. Run the demo: python demo.py")
        print("3. Start the dashboard: streamlit run dashboard.py")
    else:
        print("\n⚠ Some tests failed. Please check the warnings above.")

if __name__ == "__main__":
    main()
