# Quick Start Guide

## 🚀 GitHub Repository Q&A System

### Getting Started

1. **Installation** (Already completed for you!)
   ```bash
   pip install streamlit pandas numpy pathlib2 python-dotenv
   ```

2. **Run the Application**
   ```bash
   python -m streamlit run app.py
   ```
   
3. **Open in Browser**
   - Navigate to: `http://localhost:8501`

### How to Use

#### Step 1: Enter Repository URL
In the sidebar, paste a GitHub repository URL. Examples:
- `https://github.com/microsoft/vscode`
- `https://github.com/facebook/react`  
- `https://github.com/tensorflow/tensorflow`
- `microsoft/vscode` (shorthand format also works)

#### Step 2: Clone & Analyze
Click the "Clone & Analyze Repository" button and wait for:
- ✅ Repository cloned
- ✅ Repository analyzed

#### Step 3: Explore Repository
View the repository overview showing:
- Total files and code files
- Language distribution 
- Repository structure
- File statistics

#### Step 4: Ask Questions
Type natural language questions about the codebase:

**Example Questions:**
- "What does the main function do?"
- "How is user authentication handled?"
- "What are the main classes in this project?"
- "Explain the project structure"
- "What programming languages are used?"
- "How does the routing work?"
- "What dependencies does this project use?"

#### Step 5: Review Answers
- Get detailed answers about the code
- View relevant source files
- See code snippets and examples
- Browse conversation history

### Features Available

✅ **Basic Features** (Currently Active)
- Repository cloning from GitHub
- Code analysis and structure overview  
- Language and file type detection
- Simple text-based search
- Basic Q&A functionality
- Chat history
- File content viewing

⚠️ **Advanced Features** (Optional - Requires Additional Setup)
- Vector-based similarity search (install `sentence-transformers` and `faiss-cpu`)
- AI-powered answers (requires OpenAI API key)
- Enhanced code understanding

### Installing Advanced Features

To enable vector search and AI-powered answers:

1. **Install ML Libraries:**
   ```bash
   pip install sentence-transformers faiss-cpu
   ```

2. **Add OpenAI API Key** (Optional):
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=your_api_key_here
     ```

### Troubleshooting

**Common Issues:**

1. **Repository not found/access denied**
   - Make sure the repository URL is correct
   - Ensure the repository is public
   - Check your internet connection

2. **Git command not found**
   - Install Git from https://git-scm.com/
   - Make sure Git is in your system PATH

3. **Out of memory errors**
   - Try smaller repositories first
   - Close other applications
   - Restart the application

4. **Slow performance**
   - Large repositories take more time
   - Consider using WiFi instead of mobile data

### Tips for Better Results

1. **Use specific questions** rather than general ones
2. **Ask about particular files or functions** for detailed answers
3. **Try different phrasings** if you don't get the expected result
4. **Start with smaller repositories** to test functionality
5. **Check repository structure** before asking complex questions

### Example Workflow

1. **Start with a simple repo:** `https://github.com/microsoft/calculator`
2. **Wait for analysis to complete**
3. **Ask:** "What does this calculator application do?"
4. **Follow up:** "Show me the main calculation functions"
5. **Explore:** "What programming language is used?"
6. **Deep dive:** "How are the mathematical operations implemented?"

### Support

If you encounter issues:
1. Run the test script: `python test_installation.py`
2. Check the console output for error messages
3. Ensure all prerequisites are installed
4. Try with a different, smaller repository

**Happy coding and exploring! 🔍✨**
