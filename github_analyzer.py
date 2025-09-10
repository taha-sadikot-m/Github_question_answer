import os
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
import mimetypes

class GitHubAnalyzer:
    """Analyzes GitHub repository structure and provides insights"""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.code_extensions = {
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h',
            '.cs', '.go', '.rs', '.php', '.rb', '.swift', '.kt', '.scala',
            '.r', '.m', '.sh', '.bash', '.sql', '.html', '.css', '.scss',
            '.less', '.vue', '.svelte', '.dart', '.lua', '.perl', '.groovy',
            '.clj', '.elm', '.ex', '.erl', '.hs', '.ml', '.fs', '.vb'
        }
        
    def analyze_repository(self) -> Dict:
        """Perform comprehensive repository analysis"""
        try:
            analysis = {
                'total_files': 0,
                'code_files': 0,
                'total_lines': 0,
                'directories': 0,
                'languages': {},
                'file_types': {},
                'structure': '',
                'readme_exists': False,
                'license_exists': False,
                'gitignore_exists': False
            }
            
            # Get repository structure
            analysis['structure'] = self._generate_tree_structure()
            
            # Analyze files
            for root, dirs, files in os.walk(self.repo_path):
                # Skip hidden directories and common build/cache directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and 
                          d not in {'node_modules', '__pycache__', 'build', 'dist', 'target'}]
                
                analysis['directories'] += len(dirs)
                
                for file in files:
                    if file.startswith('.'):
                        continue
                    
                    file_path = Path(root) / file
                    analysis['total_files'] += 1
                    
                    # Check for special files
                    if file.lower() in ['readme.md', 'readme.txt', 'readme']:
                        analysis['readme_exists'] = True
                    elif file.lower() in ['license', 'license.txt', 'license.md']:
                        analysis['license_exists'] = True
                    elif file == '.gitignore':
                        analysis['gitignore_exists'] = True
                    
                    # Analyze file extension
                    file_ext = file_path.suffix.lower()
                    if file_ext:
                        analysis['file_types'][file_ext] = analysis['file_types'].get(file_ext, 0) + 1
                    
                    # Check if it's a code file
                    if file_ext in self.code_extensions:
                        analysis['code_files'] += 1
                        
                        # Count lines and determine language
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                lines = len(f.readlines())
                                analysis['total_lines'] += lines
                            
                            language = self._get_language_from_extension(file_ext)
                            if language:
                                analysis['languages'][language] = analysis['languages'].get(language, 0) + 1
                                
                        except Exception:
                            continue
            
            return analysis
            
        except Exception as e:
            print(f"Error analyzing repository: {str(e)}")
            return {}
    
    def _generate_tree_structure(self, max_depth: int = 3) -> str:
        """Generate a tree-like structure of the repository"""
        try:
            # Use the tree command if available, otherwise generate manually
            if os.name != 'nt':  # Unix-like systems
                result = subprocess.run(
                    ['tree', '-L', str(max_depth), '-I', 'node_modules|__pycache__|.git'],
                    cwd=self.repo_path,
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    return result.stdout
            
            # Fallback to manual tree generation
            return self._generate_manual_tree(self.repo_path, max_depth=max_depth)
            
        except Exception:
            return self._generate_manual_tree(self.repo_path, max_depth=max_depth)
    
    def _generate_manual_tree(self, path: Path, prefix: str = "", max_depth: int = 3, current_depth: int = 0) -> str:
        """Manually generate tree structure"""
        if current_depth >= max_depth:
            return ""
        
        items = []
        try:
            # Get directories and files
            dirs = [d for d in path.iterdir() if d.is_dir() and not d.name.startswith('.') 
                   and d.name not in {'node_modules', '__pycache__', 'build', 'dist', 'target'}]
            files = [f for f in path.iterdir() if f.is_file() and not f.name.startswith('.')]
            
            # Sort items
            dirs.sort()
            files.sort()
            all_items = dirs + files
            
            tree_str = ""
            for i, item in enumerate(all_items):
                is_last = i == len(all_items) - 1
                connector = "└── " if is_last else "├── "
                tree_str += f"{prefix}{connector}{item.name}\n"
                
                if item.is_dir() and current_depth < max_depth - 1:
                    extension = "    " if is_last else "│   "
                    tree_str += self._generate_manual_tree(
                        item, prefix + extension, max_depth, current_depth + 1
                    )
            
            return tree_str
            
        except PermissionError:
            return f"{prefix}[Permission Denied]\n"
        except Exception:
            return f"{prefix}[Error reading directory]\n"
    
    def _get_language_from_extension(self, ext: str) -> Optional[str]:
        """Map file extension to programming language"""
        extension_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.jsx': 'React',
            '.tsx': 'React TypeScript',
            '.java': 'Java',
            '.cpp': 'C++',
            '.c': 'C',
            '.h': 'C/C++ Header',
            '.cs': 'C#',
            '.go': 'Go',
            '.rs': 'Rust',
            '.php': 'PHP',
            '.rb': 'Ruby',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
            '.scala': 'Scala',
            '.r': 'R',
            '.m': 'MATLAB',
            '.sh': 'Shell',
            '.bash': 'Bash',
            '.sql': 'SQL',
            '.html': 'HTML',
            '.css': 'CSS',
            '.scss': 'SCSS',
            '.less': 'Less',
            '.vue': 'Vue.js',
            '.svelte': 'Svelte',
            '.dart': 'Dart',
            '.lua': 'Lua',
            '.perl': 'Perl',
            '.groovy': 'Groovy',
            '.clj': 'Clojure',
            '.elm': 'Elm',
            '.ex': 'Elixir',
            '.erl': 'Erlang',
            '.hs': 'Haskell',
            '.ml': 'OCaml',
            '.fs': 'F#',
            '.vb': 'Visual Basic'
        }
        
        return extension_map.get(ext.lower())
    
    def get_important_files(self) -> List[Path]:
        """Get list of important files like README, LICENSE, etc."""
        important_files = []
        important_names = [
            'readme.md', 'readme.txt', 'readme', 'readme.rst',
            'license', 'license.txt', 'license.md', 'license.rst',
            'contributing.md', 'contributing.txt',
            'changelog.md', 'changelog.txt', 'changes.md',
            'package.json', 'requirements.txt', 'setup.py',
            'dockerfile', 'docker-compose.yml', 'makefile',
            '.gitignore', '.env.example', 'config.yml', 'config.yaml'
        ]
        
        for root, dirs, files in os.walk(self.repo_path):
            # Only check root directory for most important files
            if Path(root) == self.repo_path:
                for file in files:
                    if file.lower() in important_names:
                        important_files.append(Path(root) / file)
        
        return important_files
    
    def get_code_structure(self) -> Dict:
        """Analyze code structure and patterns"""
        structure = {
            'frameworks': set(),
            'databases': set(),
            'testing_frameworks': set(),
            'build_tools': set(),
            'patterns': set()
        }
        
        # Check for common files and patterns
        for root, dirs, files in os.walk(self.repo_path):
            for file in files:
                file_lower = file.lower()
                
                # Framework detection
                if file_lower == 'package.json':
                    try:
                        import json
                        with open(Path(root) / file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                            
                            # Detect frameworks from dependencies
                            if 'react' in deps:
                                structure['frameworks'].add('React')
                            if 'vue' in deps:
                                structure['frameworks'].add('Vue.js')
                            if 'angular' in deps or '@angular/core' in deps:
                                structure['frameworks'].add('Angular')
                            if 'express' in deps:
                                structure['frameworks'].add('Express.js')
                            if 'next' in deps:
                                structure['frameworks'].add('Next.js')
                            
                            # Testing frameworks
                            if 'jest' in deps:
                                structure['testing_frameworks'].add('Jest')
                            if 'mocha' in deps:
                                structure['testing_frameworks'].add('Mocha')
                            if 'cypress' in deps:
                                structure['testing_frameworks'].add('Cypress')
                                
                    except (json.JSONDecodeError, FileNotFoundError):
                        pass
                
                elif file_lower == 'requirements.txt':
                    try:
                        with open(Path(root) / file, 'r', encoding='utf-8') as f:
                            content = f.read().lower()
                            if 'django' in content:
                                structure['frameworks'].add('Django')
                            if 'flask' in content:
                                structure['frameworks'].add('Flask')
                            if 'fastapi' in content:
                                structure['frameworks'].add('FastAPI')
                            if 'pytest' in content:
                                structure['testing_frameworks'].add('pytest')
                            if 'tensorflow' in content:
                                structure['frameworks'].add('TensorFlow')
                            if 'pytorch' in content:
                                structure['frameworks'].add('PyTorch')
                    except FileNotFoundError:
                        pass
                
                elif file_lower == 'dockerfile':
                    structure['build_tools'].add('Docker')
                elif file_lower == 'docker-compose.yml':
                    structure['build_tools'].add('Docker Compose')
                elif file_lower == 'makefile':
                    structure['build_tools'].add('Make')
        
        # Convert sets to lists for JSON serialization
        return {k: list(v) for k, v in structure.items()}
