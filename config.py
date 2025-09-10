"""
Configuration settings for GitHub Repository Q&A System
"""

import os
from pathlib import Path

# Load environment variables if .env file exists
try:
    from dotenv import load_dotenv
    if Path('.env').exists():
        load_dotenv()
except ImportError:
    pass

class Config:
    """Application configuration"""
    
    # Google Gemini settings (replaces OpenAI)
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash')
    GEMINI_MAX_TOKENS = int(os.getenv('GEMINI_MAX_TOKENS', '1000'))
    GEMINI_TEMPERATURE = float(os.getenv('GEMINI_TEMPERATURE', '0.3'))
    
    # Legacy OpenAI settings (kept for backward compatibility)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '800'))
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.3'))
    
    # Embedding settings
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    EMBEDDING_DIMENSION = int(os.getenv('EMBEDDING_DIMENSION', '384'))
    
    # File processing settings
    MAX_FILE_SIZE_MB = int(os.getenv('MAX_FILE_SIZE_MB', '10'))
    MAX_REPO_SIZE_MB = int(os.getenv('MAX_REPO_SIZE_MB', '500'))
    CHUNK_SIZE_LINES = int(os.getenv('CHUNK_SIZE_LINES', '100'))
    
    # Search settings
    SEARCH_TOP_K = int(os.getenv('SEARCH_TOP_K', '5'))
    SIMILARITY_THRESHOLD = float(os.getenv('SIMILARITY_THRESHOLD', '0.1'))
    
    # Repository settings
    CLONE_TIMEOUT = int(os.getenv('CLONE_TIMEOUT', '300'))  # 5 minutes
    TEMP_DIR_PREFIX = os.getenv('TEMP_DIR_PREFIX', 'github_qa_')
    
    # UI settings
    PAGE_TITLE = os.getenv('PAGE_TITLE', 'GitHub Repository Q&A')
    PAGE_ICON = os.getenv('PAGE_ICON', '🔍')
    SIDEBAR_STATE = os.getenv('SIDEBAR_STATE', 'expanded')
    
    # Supported file extensions
    SUPPORTED_EXTENSIONS = {
        '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h',
        '.cs', '.go', '.rs', '.php', '.rb', '.swift', '.kt', '.scala',
        '.r', '.m', '.sh', '.bash', '.sql', '.html', '.css', '.scss',
        '.less', '.vue', '.svelte', '.dart', '.lua', '.perl', '.groovy',
        '.clj', '.elm', '.ex', '.erl', '.hs', '.ml', '.fs', '.vb',
        '.md', '.txt', '.json', '.yaml', '.yml', '.xml', '.toml', '.ini'
    }
    
    # Directories to skip during analysis
    SKIP_DIRECTORIES = {
        '.git', '.vscode', '.idea', '__pycache__', 'node_modules', 
        'build', 'dist', 'target', 'coverage', '.pytest_cache',
        '.mypy_cache', '.tox', 'venv', 'env', '.env'
    }
    
    # Files to prioritize (important files)
    IMPORTANT_FILES = {
        'readme.md', 'readme.txt', 'readme', 'readme.rst',
        'license', 'license.txt', 'license.md', 'license.rst',
        'contributing.md', 'contributing.txt',
        'changelog.md', 'changelog.txt', 'changes.md',
        'package.json', 'requirements.txt', 'setup.py',
        'dockerfile', 'docker-compose.yml', 'makefile',
        '.gitignore', '.env.example', 'config.yml', 'config.yaml'
    }
    
    @classmethod
    def is_gemini_available(cls) -> bool:
        """Check if Gemini is configured and available"""
        return bool(cls.GEMINI_API_KEY and cls.GEMINI_API_KEY.strip())
    
    @classmethod
    def is_openai_available(cls) -> bool:
        """Check if OpenAI is configured and available"""
        return bool(cls.OPENAI_API_KEY and cls.OPENAI_API_KEY.strip())
    
    @classmethod
    def get_max_file_size_bytes(cls) -> int:
        """Get maximum file size in bytes"""
        return cls.MAX_FILE_SIZE_MB * 1024 * 1024
    
    @classmethod
    def get_max_repo_size_bytes(cls) -> int:
        """Get maximum repository size in bytes"""
        return cls.MAX_REPO_SIZE_MB * 1024 * 1024
    
    @classmethod
    def should_skip_directory(cls, dir_name: str) -> bool:
        """Check if directory should be skipped"""
        return dir_name.lower() in cls.SKIP_DIRECTORIES or dir_name.startswith('.')
    
    @classmethod
    def is_supported_extension(cls, ext: str) -> bool:
        """Check if file extension is supported"""
        return ext.lower() in cls.SUPPORTED_EXTENSIONS
    
    @classmethod
    def is_important_file(cls, filename: str) -> bool:
        """Check if file is considered important"""
        return filename.lower() in cls.IMPORTANT_FILES
