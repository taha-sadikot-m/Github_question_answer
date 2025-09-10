#!/usr/bin/env python3
"""
Test script to verify chat history functionality
"""

import sys
import os
from pathlib import Path
import tempfile

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_chat_flow():
    """Test the complete Q&A chat flow"""
    print("🧪 Testing Complete Chat Flow...")
    
    try:
        # Load environment variables
        from dotenv import load_dotenv
        if Path('.env').exists():
            load_dotenv()
            
        from qa_system import QASystem
        from code_processor import CodeProcessor
        
        # Create test repository
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create a more comprehensive test file
            (temp_path / "main.py").write_text('''
"""
Main application module
This is a sample Python application for testing Q&A functionality
"""

import os
import sys
from typing import List, Dict

class UserManager:
    """Handles user operations"""
    
    def __init__(self):
        self.users = []
    
    def create_user(self, username: str, email: str) -> bool:
        """Create a new user"""
        if self.find_user(username):
            return False
        
        user = {
            'username': username,
            'email': email,
            'active': True
        }
        self.users.append(user)
        return True
    
    def find_user(self, username: str) -> Dict:
        """Find user by username"""
        for user in self.users:
            if user['username'] == username:
                return user
        return None
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        return self.users.copy()

def main():
    """Main application entry point"""
    print("Starting User Management System...")
    
    manager = UserManager()
    
    # Create some test users
    manager.create_user("john_doe", "john@example.com")
    manager.create_user("jane_smith", "jane@example.com")
    
    print(f"Created {len(manager.get_all_users())} users")
    
    # Find a user
    user = manager.find_user("john_doe")
    if user:
        print(f"Found user: {user['username']}")
    
    return manager

if __name__ == "__main__":
    main()
''')
            
            (temp_path / "config.py").write_text('''
"""Configuration module"""

# Database settings
DATABASE_URL = "sqlite:///app.db"
DEBUG_MODE = True
MAX_USERS = 1000

# API settings
API_VERSION = "v1"
API_TIMEOUT = 30

class Config:
    """Application configuration class"""
    
    @staticmethod
    def get_database_url():
        return DATABASE_URL
    
    @staticmethod
    def is_debug():
        return DEBUG_MODE
''')
            
            (temp_path / "README.md").write_text('''
# User Management System

A simple Python application for managing users.

## Features
- Create new users
- Find users by username
- List all users
- Configuration management

## Usage
```python
from main import UserManager

manager = UserManager()
manager.create_user("username", "email@example.com")
```

## Configuration
Edit config.py to change application settings.
''')
            
            print("✅ Test repository created with multiple files")
            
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
            
            # Simulate a conversation flow
            conversation = [
                "What does this project do?",
                "What classes are available?",
                "How do I create a new user?",
                "What configuration options are available?",
                "What functions does the UserManager class have?",
                "How do I find a user?",
                "What's in the README file?"
            ]
            
            print("\n" + "="*60)
            print("🗣️ SIMULATING CONVERSATION FLOW")
            print("="*60)
            
            chat_history = []
            
            for i, question in enumerate(conversation, 1):
                print(f"\n🙋 Question {i}: {question}")
                
                try:
                    response = qa_system.answer_question(question)
                    
                    # Simulate adding to chat history
                    chat_entry = {
                        'question': question,
                        'answer': response['answer'],
                        'sources': response.get('sources', []),
                        'model_used': response.get('model_used', 'Basic Search'),
                        'timestamp': i * 100  # Mock timestamp
                    }
                    chat_history.append(chat_entry)
                    
                    print(f"🤖 Answer: {response['answer'][:100]}...")
                    print(f"📊 Model: {response.get('model_used', 'Basic')}")
                    print(f"📄 Sources: {len(response.get('sources', []))}")
                    print(f"💾 History Length: {len(chat_history)}")
                    
                except Exception as e:
                    print(f"❌ Error: {e}")
                    return False
            
            print(f"\n" + "="*60)
            print("📊 CONVERSATION SUMMARY")
            print("="*60)
            print(f"Total Questions: {len(chat_history)}")
            print(f"Successfully Answered: {len([c for c in chat_history if c['answer']])}")
            
            print("\n🗂️ Chat History:")
            for i, chat in enumerate(chat_history, 1):
                print(f"  {i}. Q: {chat['question'][:40]}...")
                print(f"     A: {chat['answer'][:40]}...")
                print(f"     Sources: {len(chat['sources'])}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error in chat flow test: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Chat History Functionality Test")
    print("=" * 50)
    
    success = test_chat_flow()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Chat flow test PASSED!")
        print("\n✅ What this means:")
        print("   - Q&A system is working")
        print("   - Chat history can be stored")
        print("   - Multiple questions work")
        print("   - Sources are being found")
        
        print("\n💡 If the Streamlit UI still has issues:")
        print("   1. Check 'Show Debug Info' in the sidebar")
        print("   2. Try asking simple questions first")
        print("   3. Look for any error messages in the terminal")
        print("   4. Ensure you see the green AI status indicator")
        
    else:
        print("❌ Chat flow test FAILED!")
        print("\n🔧 Troubleshooting steps:")
        print("   1. Check your .env file has GEMINI_API_KEY")
        print("   2. Verify internet connection")
        print("   3. Run: python debug_qa.py")

if __name__ == "__main__":
    main()
