import streamlit as st
import os
import shutil
import tempfile
from pathlib import Path
import subprocess
import sys
from typing import List, Dict, Optional
import time

# Load environment variables
try:
    from dotenv import load_dotenv
    if Path('.env').exists():
        load_dotenv()
except ImportError:
    pass

from github_analyzer import GitHubAnalyzer
from code_processor import CodeProcessor
from qa_system import QASystem
from config import Config

class GitHubQAApp:
    """Main application class for GitHub Repository Q&A system"""
    
    def __init__(self):
        self.temp_dir = None
        self.repo_path = None
        self.analyzer = None
        self.qa_system = None
        
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'repo_cloned' not in st.session_state:
            st.session_state.repo_cloned = False
        if 'repo_analyzed' not in st.session_state:
            st.session_state.repo_analyzed = False
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'current_repo_url' not in st.session_state:
            st.session_state.current_repo_url = ""
        if 'repo_info' not in st.session_state:
            st.session_state.repo_info = {}
        if 'qa_system' not in st.session_state:
            st.session_state.qa_system = None
        if 'repo_path' not in st.session_state:
            st.session_state.repo_path = None
    
    def validate_github_url(self, url: str) -> bool:
        """Validate if the provided URL is a valid GitHub repository URL"""
        if not url:
            return False
        
        # Basic GitHub URL validation
        valid_patterns = [
            'https://github.com/',
            'http://github.com/',
            'git@github.com:',
            'github.com/'
        ]
        
        return any(pattern in url.lower() for pattern in valid_patterns)
    
    def clone_repository(self, repo_url: str) -> bool:
        """Clone the GitHub repository to a temporary directory"""
        try:
            # Clean up previous repository if exists
            self.cleanup_temp_directory()
            
            # Create a new temporary directory
            self.temp_dir = tempfile.mkdtemp(prefix="github_qa_")
            
            # Ensure the URL is in the correct format for git clone
            if not repo_url.startswith(('http://', 'https://')):
                if repo_url.startswith('github.com/'):
                    repo_url = 'https://' + repo_url
                elif not repo_url.startswith('git@'):
                    repo_url = 'https://github.com/' + repo_url
            
            # Clone the repository
            with st.spinner('Cloning repository... This may take a few moments.'):
                result = subprocess.run(
                    ['git', 'clone', repo_url, self.temp_dir],
                    capture_output=True,
                    text=True,
                    timeout=300  # 5 minute timeout
                )
                
                if result.returncode == 0:
                    self.repo_path = self.temp_dir
                    st.session_state.repo_path = self.temp_dir  # Store in session state
                    return True
                else:
                    st.error(f"Failed to clone repository: {result.stderr}")
                    return False
                    
        except subprocess.TimeoutExpired:
            st.error("Repository cloning timed out. Please try again.")
            return False
        except Exception as e:
            st.error(f"Error cloning repository: {str(e)}")
            return False
    
    def analyze_repository(self) -> bool:
        """Analyze the cloned repository"""
        try:
            # Get repo path from session state or instance
            repo_path = st.session_state.get('repo_path') or self.repo_path
            
            if not repo_path or not os.path.exists(repo_path):
                st.error("No repository found to analyze")
                return False
            
            with st.spinner('Analyzing repository structure and content...'):
                # Initialize analyzer
                self.analyzer = GitHubAnalyzer(repo_path)
                
                # Analyze repository
                repo_info = self.analyzer.analyze_repository()
                st.session_state.repo_info = repo_info
                
                # Initialize code processor
                processor = CodeProcessor(repo_path)
                code_data = processor.process_codebase()
                
                # Initialize QA system and store in session state
                qa_system = QASystem()
                success = qa_system.initialize_vectorstore(code_data)
                
                if success:
                    st.session_state.qa_system = qa_system  # Store in session state
                    self.qa_system = qa_system  # Also store in instance
                    st.success("Repository analyzed successfully!")
                    return True
                else:
                    st.error("Failed to initialize Q&A system")
                    return False
                    
        except Exception as e:
            st.error(f"Error analyzing repository: {str(e)}")
            return False
    
    def cleanup_temp_directory(self):
        """Clean up temporary directory"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except Exception as e:
                st.warning(f"Could not clean up temporary directory: {str(e)}")
    
    def display_repository_info(self):
        """Display repository information"""
        if not st.session_state.repo_info:
            return
        
        info = st.session_state.repo_info
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Files", info.get('total_files', 0))
            st.metric("Code Files", info.get('code_files', 0))
        
        with col2:
            st.metric("Total Lines", f"{info.get('total_lines', 0):,}")
            st.metric("Languages", len(info.get('languages', {})))
        
        with col3:
            st.metric("Directories", info.get('directories', 0))
            st.metric("File Types", len(info.get('file_types', {})))
        
        # Language distribution
        if info.get('languages'):
            st.subheader("Language Distribution")
            languages = info['languages']
            
            # Create a bar chart for languages
            import pandas as pd
            lang_df = pd.DataFrame(
                list(languages.items()),
                columns=['Language', 'Files']
            ).sort_values('Files', ascending=False)
            
            st.bar_chart(lang_df.set_index('Language')['Files'])
        
        # Repository structure preview
        if info.get('structure'):
            with st.expander("Repository Structure (Preview)"):
                structure_text = info['structure'][:2000]  # Limit display
                if len(info['structure']) > 2000:
                    structure_text += "\n... (truncated)"
                st.text(structure_text)
    
    def handle_question(self, question: str):
        """Handle user question and generate response"""
        # Get QA system from session state or instance
        qa_system = st.session_state.get('qa_system') or self.qa_system
        
        if not qa_system:
            st.error("Please analyze a repository first. Make sure you see both green checkmarks: ✅ Repository cloned and ✅ Repository analyzed")
            return False
        
        try:
            with st.spinner('Generating answer...'):
                response = qa_system.answer_question(question)
                
                # Add to chat history
                new_chat = {
                    'question': question,
                    'answer': response['answer'],
                    'sources': response.get('sources', []),
                    'model_used': response.get('model_used', 'Basic Search'),
                    'timestamp': time.time()
                }
                
                # Ensure chat_history exists
                if 'chat_history' not in st.session_state:
                    st.session_state.chat_history = []
                
                st.session_state.chat_history.append(new_chat)
                return True
                
        except Exception as e:
            st.error(f"Error generating answer: {str(e)}")
            return False
    
    def display_chat_history(self):
        """Display chat history"""
        # Ensure chat_history exists
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        if not st.session_state.chat_history:
            st.info("💬 No questions asked yet. Start by asking something about the repository!")
            return
        
        st.markdown(f"**Found {len(st.session_state.chat_history)} conversation(s):**")
        
        # Display chat history in reverse order (newest first)
        for i, chat in enumerate(reversed(st.session_state.chat_history)):
            chat_number = len(st.session_state.chat_history) - i
            
            with st.expander(f"🙋 Question {chat_number}: {chat['question'][:50]}...", expanded=(i == 0)):
                # Question
                st.markdown(f"**❓ Question:**")
                st.markdown(f"*{chat['question']}*")
                
                # Answer
                st.markdown(f"**🤖 Answer:**")
                if chat.get('model_used'):
                    st.caption(f"Generated by: {chat['model_used']}")
                
                # Display answer in a nice format
                st.markdown(chat['answer'])
                
                # Sources
                if chat.get('sources') and len(chat['sources']) > 0:
                    st.markdown(f"**📄 Sources ({len(chat['sources'])}):**")
                    for j, source in enumerate(chat['sources'], 1):
                        with st.expander(f"Source {j}: {source.get('file', 'Unknown file')}"):
                            if source.get('content'):
                                st.code(source['content'][:800] + "..." if len(source['content']) > 800 else source['content'])
                            if source.get('similarity_score'):
                                st.caption(f"Relevance Score: {source['similarity_score']:.2f}")
                
                # Timestamp
                if chat.get('timestamp'):
                    import datetime
                    dt = datetime.datetime.fromtimestamp(chat['timestamp'])
                    st.caption(f"Asked on: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
                
                st.markdown("---")
    
    def run(self):
        """Main application runner"""
        st.set_page_config(
            page_title="GitHub Repository Q&A",
            page_icon="🔍",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Initialize session state
        self.initialize_session_state()
        
        # Header
        st.title("🔍 GitHub Repository Q&A System")
        st.markdown("Upload a GitHub repository and ask questions about its codebase!")
        
        # Sidebar for repository input
        with st.sidebar:
            st.header("Repository Setup")
            
            # Repository URL input
            repo_url = st.text_input(
                "GitHub Repository URL",
                placeholder="https://github.com/owner/repository",
                value=st.session_state.current_repo_url
            )
            
            # Clone button
            if st.button("Clone & Analyze Repository", type="primary"):
                if self.validate_github_url(repo_url):
                    if self.clone_repository(repo_url):
                        st.session_state.repo_cloned = True
                        st.session_state.current_repo_url = repo_url
                        
                        if self.analyze_repository():
                            st.session_state.repo_analyzed = True
                            st.rerun()
                        else:
                            st.session_state.repo_analyzed = False
                    else:
                        st.session_state.repo_cloned = False
                        st.session_state.repo_analyzed = False
                else:
                    st.error("Please enter a valid GitHub repository URL")
            
            # Repository status
            if st.session_state.repo_cloned:
                st.success("✅ Repository cloned")
            if st.session_state.repo_analyzed:
                st.success("✅ Repository analyzed")
            
            # API Status
            st.markdown("---")
            st.markdown("**🤖 AI Status:**")
            
            # Check API availability
            if os.getenv('GEMINI_API_KEY'):
                st.success("🟢 Gemini AI Ready")
            elif os.getenv('OPENAI_API_KEY'):
                st.warning("🟡 OpenAI Fallback")
            else:
                st.info("🔵 Basic Mode")
                st.caption("Add GEMINI_API_KEY for AI-powered answers")
            
            # Debug info
            if st.checkbox("Show Debug Info"):
                st.markdown("**🔧 Debug Information:**")
                st.write(f"Chat History Length: {len(st.session_state.get('chat_history', []))}")
                st.write(f"Repository Cloned: {st.session_state.get('repo_cloned', False)}")
                st.write(f"Repository Analyzed: {st.session_state.get('repo_analyzed', False)}")
                st.write(f"QA System Ready: {st.session_state.get('qa_system') is not None}")
                st.write(f"Repo Path: {st.session_state.get('repo_path', 'None')}")
                
                if st.session_state.get('chat_history'):
                    st.write("Recent Questions:")
                    for i, chat in enumerate(st.session_state.chat_history[-3:], 1):
                        st.write(f"  {i}. {chat['question'][:50]}...")
                        
                # Button to clear chat history
                if st.button("Clear Chat History"):
                    st.session_state.chat_history = []
                    st.success("Chat history cleared!")
                    st.rerun()
            
            # Clear button
            if st.button("Clear Repository"):
                self.cleanup_temp_directory()
                st.session_state.repo_cloned = False
                st.session_state.repo_analyzed = False
                st.session_state.chat_history = []
                st.session_state.repo_info = {}
                st.session_state.current_repo_url = ""
                st.session_state.qa_system = None  # Clear QA system
                st.session_state.repo_path = None  # Clear repo path
                st.rerun()
        
        # Main content area
        if st.session_state.repo_analyzed:
            # Repository information
            st.header("📊 Repository Overview")
            self.display_repository_info()
            
            # Q&A Section
            st.header("💬 Ask Questions")
            
            # Question input form
            with st.form("question_form", clear_on_submit=True):
                question = st.text_input(
                    "What would you like to know about this codebase?",
                    placeholder="e.g., What does the main function do? How is authentication handled?",
                    key="question_input"
                )
                
                submitted = st.form_submit_button("Ask Question", type="primary")
                
                if submitted and question.strip():
                    success = self.handle_question(question.strip())
                    if success:
                        st.success("Question processed! Check the conversation history below.")
                        # Force a rerun to update the display
                        st.rerun()
                elif submitted:
                    st.warning("Please enter a question")
            
            # Display current question count
            if st.session_state.chat_history:
                st.info(f"💬 {len(st.session_state.chat_history)} questions asked so far")
            
            # Chat history
            st.header("💭 Conversation History")
            self.display_chat_history()
            
        else:
            # Welcome message
            st.markdown("""
            ## Welcome to GitHub Repository Q&A! 
            
            ### How to get started:
            1. Enter a GitHub repository URL in the sidebar
            2. Click "Clone & Analyze Repository"
            3. Wait for the analysis to complete
            4. Start asking questions about the codebase!
            
            ### Example repositories to try:
            - `https://github.com/microsoft/vscode`
            """)

if __name__ == "__main__":
    app = GitHubQAApp()
    app.run()
