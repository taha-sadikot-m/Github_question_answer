# GitHub Repository Q&A System

A Streamlit-based application that allows users to upload GitHub repository links, clone them, and perform intelligent Q&A on the codebase using natural language processing.

## Features

- 🔗 **Repository Cloning**: Clone any public GitHub repository
- 📊 **Code Analysis**: Analyze repository structure, languages, and metrics
- 🤖 **Intelligent Q&A**: Ask questions about the codebase in natural language
- 🔍 **Smart Search**: Vector-based similarity search with fallback to text search
- 📈 **Repository Insights**: View language distribution, file statistics, and structure
- 💬 **Chat Interface**: Conversational interface with chat history
- 📱 **User-Friendly UI**: Clean and intuitive Streamlit interface

## Prerequisites

- Python 3.8+
- Git (must be installed and accessible from command line)
- Internet connection for cloning repositories

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd Github_Q_and_A
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up OpenAI API for enhanced answers:
```bash
export OPENAI_API_KEY="your-openai-api-key"
```
Or create a `.env` file:
```
OPENAI_API_KEY=your-openai-api-key
```

## Usage

1. Start the Streamlit application:
```bash
streamlit run app.py
```

2. Open your web browser and navigate to `http://localhost:8501`

3. Enter a GitHub repository URL in the sidebar (examples):
   - `https://github.com/microsoft/vscode`
   - `https://github.com/facebook/react`
   - `https://github.com/tensorflow/tensorflow`

4. Click "Clone & Analyze Repository" and wait for the process to complete

5. Once analyzed, start asking questions about the codebase:
   - "What does the main function do?"
   - "How is authentication handled?"
   - "What are the main classes in this project?"
   - "Explain the project structure"

## Supported Repository Types

The system works with repositories containing:
- **Programming Languages**: Python, JavaScript, TypeScript, Java, C++, C, C#, Go, Rust, PHP, Ruby, Swift, Kotlin, and many more
- **Documentation**: Markdown, text files, README files
- **Configuration**: JSON, YAML, XML, TOML files
- **Web Technologies**: HTML, CSS, SCSS, Vue.js, React, Angular

## How It Works

1. **Repository Cloning**: Uses Git to clone the repository to a temporary directory
2. **Code Analysis**: Parses all supported files and extracts:
   - Functions and classes
   - Import statements
   - File structure and metrics
   - Language distribution
3. **Embedding Generation**: Creates vector embeddings using SentenceTransformers
4. **Vector Search**: Uses FAISS for efficient similarity search
5. **Answer Generation**: Combines relevant code snippets with AI-powered responses

## Architecture

```
├── app.py                 # Main Streamlit application
├── github_analyzer.py     # Repository analysis and metrics
├── code_processor.py      # Code parsing and extraction
├── qa_system.py          # Q&A system with vector search
└── requirements.txt      # Python dependencies
```

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: OpenAI API key for enhanced answer generation (optional)

### Customization

You can customize the system by modifying:
- Supported file extensions in `code_processor.py`
- Embedding model in `qa_system.py`
- UI layout and styling in `app.py`
- Analysis depth in `github_analyzer.py`

## Limitations

- Only works with public repositories (unless you have access credentials)
- Large repositories may take longer to process
- Vector search requires additional memory for embeddings
- Some repositories may have permission or access restrictions

## Troubleshooting

### Common Issues

1. **Git not found**: Ensure Git is installed and in your PATH
2. **Repository access denied**: Make sure the repository is public or you have access
3. **Out of memory**: For very large repositories, the system may run out of memory
4. **Slow processing**: Large repositories take more time to clone and analyze

### Performance Tips

- Use smaller repositories for faster processing
- Ensure stable internet connection for cloning
- Close other applications if memory is limited

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Uses [SentenceTransformers](https://www.sbert.net/) for embeddings
- Powered by [FAISS](https://faiss.ai/) for vector search
- Enhanced with [OpenAI GPT](https://openai.com/) for answer generation
