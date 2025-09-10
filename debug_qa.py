#!/usr/bin/env python3
"""
Debug script to test Q&A functionality
"""

import os
import sys
from pathlib import Path
import tempfile

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_qa_system():
    """Test the Q&A system with a simple example"""
    print("🔍 Testing Q&A System...")
    
    try:
        from qa_system import QASystem
        from code_processor import CodeProcessor
        
        # Create a simple test repository
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create test files
            test_py = temp_path / "test.py"
            test_py.write_text('''
def hello_world():
    """A simple greeting function"""
    print("Hello, World!")
    return "Hello, World!"

class Calculator:
    """A simple calculator class"""
    
    def __init__(self):
        self.result = 0
    
    def add(self, x, y):
        """Add two numbers"""
        self.result = x + y
        return self.result
    
    def multiply(self, x, y):
        """Multiply two numbers"""
        self.result = x * y
        return self.result

if __name__ == "__main__":
    calc = Calculator()
    print(calc.add(5, 3))
    hello_world()
''')
            
            readme_md = temp_path / "README.md"
            readme_md.write_text('''
# Test Repository

This is a simple test repository with:
- A hello_world function
- A Calculator class
- Basic mathematical operations

## Usage
Run the test.py file to see the calculator in action.
''')
            
            print("✅ Test repository created")
            
            # Process the code
            processor = CodeProcessor(str(temp_path))
            documents = processor.process_codebase()
            print(f"✅ Processed {len(documents)} documents")
            
            # Initialize Q&A system
            qa_system = QASystem()
            if qa_system.initialize_vectorstore(documents):
                print("✅ QA system initialized")
            else:
                print("❌ QA system initialization failed")
                return False
            
            # Test questions
            test_questions = [
                "What does this repository do?",
                "What functions are available?",
                "How do I use the calculator?",
                "What classes are defined?"
            ]
            
            print("\n" + "="*50)
            print("Testing Q&A with sample questions:")
            print("="*50)
            
            for i, question in enumerate(test_questions, 1):
                print(f"\n🙋 Question {i}: {question}")
                try:
                    response = qa_system.answer_question(question)
                    print(f"🤖 Answer: {response['answer'][:200]}...")
                    if response.get('model_used'):
                        print(f"📊 Model used: {response['model_used']}")
                    print(f"📄 Sources found: {len(response.get('sources', []))}")
                except Exception as e:
                    print(f"❌ Error answering question: {e}")
            
            return True
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error testing Q&A system: {e}")
        return False

def check_environment():
    """Check environment variables and API keys"""
    print("🔍 Checking environment...")
    
    # Check .env file
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file found")
        
        # Load environment variables
        try:
            from dotenv import load_dotenv
            load_dotenv()
            print("✅ Environment variables loaded")
        except ImportError:
            print("⚠️ python-dotenv not available, using system env vars")
    else:
        print("⚠️ .env file not found")
    
    # Check API keys
    gemini_key = os.getenv('GEMINI_API_KEY')
    openai_key = os.getenv('OPENAI_API_KEY')
    
    if gemini_key:
        print(f"✅ Gemini API key found: {gemini_key[:10]}...")
    else:
        print("⚠️ Gemini API key not found")
    
    if openai_key:
        print(f"✅ OpenAI API key found: {openai_key[:10]}...")
    else:
        print("⚠️ OpenAI API key not found")
    
    # Test Gemini API
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            # Simple test
            response = model.generate_content("Hello, can you respond with 'API test successful'?")
            if response.text:
                print("✅ Gemini API test successful")
                print(f"   Response: {response.text.strip()}")
                return True
            else:
                print("❌ Gemini API test failed - no response")
                return False
                
        except Exception as e:
            print(f"❌ Gemini API test failed: {e}")
            return False
    
    return False

def main():
    """Main debug function"""
    print("🚀 GitHub Repository Q&A System - Debug Mode")
    print("=" * 60)
    
    # Check environment
    api_working = check_environment()
    
    print("\n" + "=" * 60)
    
    # Test Q&A system
    qa_working = test_qa_system()
    
    print("\n" + "=" * 60)
    print("📊 Debug Results:")
    print(f"   API Status: {'✅ Working' if api_working else '❌ Issues detected'}")
    print(f"   Q&A System: {'✅ Working' if qa_working else '❌ Issues detected'}")
    
    if not api_working:
        print("\n💡 To fix API issues:")
        print("   1. Check your .env file contains GEMINI_API_KEY")
        print("   2. Verify the API key is valid")
        print("   3. Ensure you have internet connection")
    
    if not qa_working:
        print("\n💡 To fix Q&A issues:")
        print("   1. Check all Python packages are installed")
        print("   2. Verify repository data is being processed")
        print("   3. Check console output for error messages")

if __name__ == "__main__":
    main()
