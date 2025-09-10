"""
Test script for GitHub Repository Q&A System
Run this to verify your installation is working correctly
"""

import sys
import subprocess
import tempfile
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported"""
    print("🧪 Testing imports...")
    
    required_packages = [
        'streamlit',
        'pandas',
        'numpy',
        'pathlib',
    ]
    
    optional_packages = [
        'sentence_transformers',
        'faiss',
        'google.generativeai',
        'openai',
    ]
    
    # Test required packages
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            return False
    
    # Test optional packages
    for package in optional_packages:
        try:
            __import__(package)
            print(f"✅ {package} (optional)")
        except ImportError:
            print(f"⚠️ {package} (optional - not available)")
    
    return True

def test_git():
    """Test if Git is available and working"""
    print("\n🔧 Testing Git...")
    
    try:
        result = subprocess.run(['git', '--version'], capture_output=True, text=True, check=True)
        print(f"✅ Git: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"❌ Git not found: {e}")
        return False

def test_modules():
    """Test if our custom modules can be imported"""
    print("\n📦 Testing custom modules...")
    
    modules = [
        'github_analyzer',
        'code_processor',
        'qa_system',
        'config'
    ]
    
    for module in modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            return False
    
    return True

def test_basic_functionality():
    """Test basic functionality of the system"""
    print("\n⚙️ Testing basic functionality...")
    
    try:
        # Test GitHub analyzer
        from github_analyzer import GitHubAnalyzer
        
        # Create a temporary directory with some test files
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create test files
            (temp_path / "test.py").write_text("""
def hello_world():
    print("Hello, World!")

class TestClass:
    def __init__(self):
        self.name = "test"
""")
            
            (temp_path / "README.md").write_text("# Test Repository\nThis is a test.")
            
            # Test analyzer
            analyzer = GitHubAnalyzer(str(temp_path))
            result = analyzer.analyze_repository()
            
            if result and result.get('total_files', 0) > 0:
                print("✅ Repository analysis")
            else:
                print("❌ Repository analysis failed")
                return False
        
        # Test code processor
        from code_processor import CodeProcessor
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            (temp_path / "test.py").write_text("def test(): pass")
            
            processor = CodeProcessor(str(temp_path))
            documents = processor.process_codebase()
            
            if documents:
                print("✅ Code processing")
            else:
                print("❌ Code processing failed")
                return False
        
        # Test QA system
        from qa_system import QASystem
        
        qa_system = QASystem()
        if qa_system.initialize_vectorstore(documents):
            print("✅ QA system initialization")
        else:
            print("❌ QA system initialization failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        return False

def test_streamlit():
    """Test if Streamlit can run"""
    print("\n🌐 Testing Streamlit...")
    
    try:
        # Test if we can import streamlit and run a basic command
        import streamlit as st
        print("✅ Streamlit import successful")
        
        # Test if we can validate the app file
        app_file = Path("app.py")
        if app_file.exists():
            print("✅ app.py found")
        else:
            print("❌ app.py not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Streamlit test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 GitHub Repository Q&A System - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Import Test", test_imports),
        ("Git Test", test_git),
        ("Module Test", test_modules),
        ("Functionality Test", test_basic_functionality),
        ("Streamlit Test", test_streamlit),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
    
    print("\n" + "="*60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your installation is ready to use.")
        print("\nNext steps:")
        print("1. Run: streamlit run app.py")
        print("2. Open your browser to http://localhost:8501")
        print("3. Enter a GitHub repository URL and start exploring!")
        return 0
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Make sure all dependencies are installed: pip install -r requirements.txt")
        print("2. Ensure Git is installed and in your PATH")
        print("3. Check that all Python modules are in the correct directory")
        return 1

if __name__ == "__main__":
    sys.exit(main())
