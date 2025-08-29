#!/usr/bin/env python3
"""
Test script to verify OwlVest Chatbot setup
"""

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import requests
        print("✅ Requests imported successfully")
    except ImportError as e:
        print(f"❌ Requests import failed: {e}")
        return False
    
    try:
        import config
        print("✅ Config imported successfully")
        print(f"   - API Key configured: {config.OPENROUTER_API_KEY != 'your_openrouter_api_key_here'}")
        print(f"   - Host: {config.FLASK_HOST}")
        print(f"   - Port: {config.FLASK_PORT}")
    except ImportError as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    try:
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        print("✅ LangChain text splitter imported successfully")
    except ImportError as e:
        print(f"❌ LangChain text splitter import failed: {e}")
        print("   Note: This is only needed for the full app.py")
    
    try:
        from langchain_community.vectorstores import FAISS
        print("✅ FAISS vector store imported successfully")
    except ImportError as e:
        print(f"❌ FAISS import failed: {e}")
        print("   Note: This is only needed for the full app.py")
    
    return True

def test_data_files():
    """Test if data files exist"""
    print("\n📁 Testing data files...")
    
    import os
    data_dir = "data"
    required_files = [
        "clean_whitepaper.txt",
        "clean_pic_data.txt", 
        "website_data.txt",
        "owlvest_master_data.txt"
    ]
    
    if not os.path.exists(data_dir):
        print(f"❌ Data directory '{data_dir}' not found")
        return False
    
    print(f"✅ Data directory '{data_dir}' exists")
    
    for file in required_files:
        file_path = os.path.join(data_dir, file)
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"✅ {file} exists ({size} bytes)")
        else:
            print(f"❌ {file} not found")
    
    return True

def test_config():
    """Test configuration values"""
    print("\n⚙️ Testing configuration...")
    
    try:
        import config
        
        # Check if API key is configured
        if config.OPENROUTER_API_KEY == "your_openrouter_api_key_here":
            print("⚠️  API key not configured - edit config.py")
        else:
            print("✅ API key configured")
        
        # Check Flask settings
        print(f"✅ Flask host: {config.FLASK_HOST}")
        print(f"✅ Flask port: {config.FLASK_PORT}")
        print(f"✅ Debug mode: {config.FLASK_DEBUG}")
        
        # Check model settings
        print(f"✅ Model: {config.MODEL_NAME}")
        print(f"✅ Temperature: {config.TEMPERATURE}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🦉 OwlVest Chatbot Setup Test\n")
    
    tests = [
        test_imports,
        test_data_files,
        test_config
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! You're ready to run the chatbot.")
        print("\n🚀 Next steps:")
        print("1. Edit config.py with your API key")
        print("2. Run: python basic_chatbot.py")
        print("3. Open: http://127.0.0.1:5001")
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\n💡 Tips:")
        print("- Install missing dependencies: pip install -r requirements.txt")
        print("- Check if data files exist in the data/ directory")
        print("- Verify your configuration in config.py")

if __name__ == "__main__":
    main()
