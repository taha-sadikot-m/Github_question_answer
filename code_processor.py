import os
import re
from pathlib import Path
from typing import List, Dict, Optional
import mimetypes

class CodeProcessor:
    """Processes and extracts information from codebase files"""
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.supported_extensions = {
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h',
            '.cs', '.go', '.rs', '.php', '.rb', '.swift', '.kt', '.scala',
            '.r', '.m', '.sh', '.bash', '.sql', '.html', '.css', '.scss',
            '.less', '.vue', '.svelte', '.dart', '.lua', '.perl', '.groovy',
            '.clj', '.elm', '.ex', '.erl', '.hs', '.ml', '.fs', '.vb',
            '.md', '.txt', '.json', '.yaml', '.yml', '.xml', '.toml', '.ini'
        }
        
    def process_codebase(self) -> List[Dict]:
        """Process the entire codebase and extract relevant information"""
        documents = []
        
        for root, dirs, files in os.walk(self.repo_path):
            # Skip hidden directories and common build/cache directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and 
                      d not in {'node_modules', '__pycache__', 'build', 'dist', 
                               'target', '.git', '.vscode', '.idea', 'coverage'}]
            
            for file in files:
                if file.startswith('.'):
                    continue
                
                file_path = Path(root) / file
                relative_path = file_path.relative_to(self.repo_path)
                
                # Only process supported file types
                if file_path.suffix.lower() not in self.supported_extensions:
                    continue
                
                try:
                    # Read file content
                    content = self._read_file_safely(file_path)
                    if not content:
                        continue
                    
                    # Extract metadata and content
                    doc_info = self._extract_file_info(file_path, content, str(relative_path))
                    if doc_info:
                        documents.append(doc_info)
                        
                except Exception as e:
                    print(f"Error processing {relative_path}: {str(e)}")
                    continue
        
        return documents
    
    def _read_file_safely(self, file_path: Path) -> Optional[str]:
        """Safely read file content with proper encoding handling"""
        encodings = ['utf-8', 'utf-16', 'iso-8859-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                    content = f.read()
                    # Skip very large files (>1MB)
                    if len(content) > 1024 * 1024:
                        return None
                    return content
            except (UnicodeDecodeError, UnicodeError):
                continue
            except Exception:
                return None
        
        return None
    
    def _extract_file_info(self, file_path: Path, content: str, relative_path: str) -> Optional[Dict]:
        """Extract relevant information from a file"""
        file_info = {
            'file_path': str(relative_path),
            'file_name': file_path.name,
            'file_type': file_path.suffix.lower(),
            'content': content,
            'metadata': {}
        }
        
        # Extract specific information based on file type
        if file_path.suffix.lower() in ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.go', '.rb']:
            file_info['metadata'] = self._extract_code_metadata(content, file_path.suffix.lower())
        elif file_path.name.lower() in ['readme.md', 'readme.txt', 'readme', 'readme.rst']:
            file_info['metadata'] = {'type': 'documentation', 'importance': 'high'}
        elif file_path.name.lower() in ['package.json', 'requirements.txt', 'setup.py', 'pom.xml']:
            file_info['metadata'] = {'type': 'configuration', 'importance': 'high'}
        elif file_path.suffix.lower() in ['.md', '.txt', '.rst']:
            file_info['metadata'] = {'type': 'documentation', 'importance': 'medium'}
        elif file_path.suffix.lower() in ['.json', '.yaml', '.yml', '.toml', '.ini', '.xml']:
            file_info['metadata'] = {'type': 'configuration', 'importance': 'medium'}
        
        # Split large files into chunks
        if len(content) > 4000:  # Roughly 1000 tokens
            chunks = self._split_into_chunks(content, file_info)
            return chunks  # Return list of chunks
        
        return file_info
    
    def _extract_code_metadata(self, content: str, file_type: str) -> Dict:
        """Extract metadata from code files"""
        metadata = {
            'type': 'code',
            'functions': [],
            'classes': [],
            'imports': [],
            'comments': [],
            'complexity_score': 0
        }
        
        lines = content.split('\n')
        
        # Language-specific parsing
        if file_type == '.py':
            metadata.update(self._parse_python(content, lines))
        elif file_type in ['.js', '.ts', '.jsx', '.tsx']:
            metadata.update(self._parse_javascript(content, lines))
        elif file_type == '.java':
            metadata.update(self._parse_java(content, lines))
        elif file_type in ['.cpp', '.c', '.h']:
            metadata.update(self._parse_cpp(content, lines))
        
        # Calculate complexity score based on various factors
        metadata['complexity_score'] = self._calculate_complexity(content, metadata)
        
        return metadata
    
    def _parse_python(self, content: str, lines: List[str]) -> Dict:
        """Parse Python code for functions, classes, imports"""
        result = {
            'functions': [],
            'classes': [],
            'imports': []
        }
        
        # Find function definitions
        func_pattern = re.compile(r'^(\s*)def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\):?', re.MULTILINE)
        for match in func_pattern.finditer(content):
            result['functions'].append({
                'name': match.group(2),
                'params': match.group(3).strip(),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find class definitions
        class_pattern = re.compile(r'^(\s*)class\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*(\([^)]*\))?:', re.MULTILINE)
        for match in class_pattern.finditer(content):
            result['classes'].append({
                'name': match.group(2),
                'inheritance': match.group(3) if match.group(3) else '',
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find imports
        import_pattern = re.compile(r'^(\s*)(from\s+[\w.]+\s+)?import\s+([^\n]+)', re.MULTILINE)
        for match in import_pattern.finditer(content):
            result['imports'].append(match.group(0).strip())
        
        return result
    
    def _parse_javascript(self, content: str, lines: List[str]) -> Dict:
        """Parse JavaScript/TypeScript code"""
        result = {
            'functions': [],
            'classes': [],
            'imports': []
        }
        
        # Find function definitions (various patterns)
        func_patterns = [
            re.compile(r'function\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\(([^)]*)\)', re.MULTILINE),
            re.compile(r'([a-zA-Z_$][a-zA-Z0-9_$]*)\s*:\s*function\s*\(([^)]*)\)', re.MULTILINE),
            re.compile(r'([a-zA-Z_$][a-zA-Z0-9_$]*)\s*=\s*\(([^)]*)\)\s*=>', re.MULTILINE),
            re.compile(r'const\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*=\s*\(([^)]*)\)\s*=>', re.MULTILINE)
        ]
        
        for pattern in func_patterns:
            for match in pattern.finditer(content):
                result['functions'].append({
                    'name': match.group(1),
                    'params': match.group(2).strip() if len(match.groups()) > 1 else '',
                    'line': content[:match.start()].count('\n') + 1
                })
        
        # Find class definitions
        class_pattern = re.compile(r'class\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*(?:extends\s+([a-zA-Z_$][a-zA-Z0-9_$]*))?\s*{', re.MULTILINE)
        for match in class_pattern.finditer(content):
            result['classes'].append({
                'name': match.group(1),
                'inheritance': match.group(2) if match.group(2) else '',
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find imports
        import_patterns = [
            re.compile(r'import\s+([^;]+);?', re.MULTILINE),
            re.compile(r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)', re.MULTILINE)
        ]
        
        for pattern in import_patterns:
            for match in pattern.finditer(content):
                result['imports'].append(match.group(0).strip())
        
        return result
    
    def _parse_java(self, content: str, lines: List[str]) -> Dict:
        """Parse Java code"""
        result = {
            'functions': [],
            'classes': [],
            'imports': []
        }
        
        # Find method definitions
        method_pattern = re.compile(r'(public|private|protected)?\s*(static)?\s*\w+\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\)', re.MULTILINE)
        for match in method_pattern.finditer(content):
            result['functions'].append({
                'name': match.group(3),
                'params': match.group(4).strip(),
                'visibility': match.group(1) if match.group(1) else 'default',
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find class definitions
        class_pattern = re.compile(r'(public|private)?\s*class\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*(?:extends\s+([a-zA-Z_][a-zA-Z0-9_]*))?\s*{', re.MULTILINE)
        for match in class_pattern.finditer(content):
            result['classes'].append({
                'name': match.group(2),
                'inheritance': match.group(3) if match.group(3) else '',
                'visibility': match.group(1) if match.group(1) else 'default',
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find imports
        import_pattern = re.compile(r'import\s+([^;]+);', re.MULTILINE)
        for match in import_pattern.finditer(content):
            result['imports'].append(match.group(0).strip())
        
        return result
    
    def _parse_cpp(self, content: str, lines: List[str]) -> Dict:
        """Parse C/C++ code"""
        result = {
            'functions': [],
            'classes': [],
            'imports': []
        }
        
        # Find function definitions
        func_pattern = re.compile(r'(?:^|\n)\s*(?:(?:inline|static|extern)\s+)*\w+[\s\*&]*\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\)\s*(?:{|;)', re.MULTILINE)
        for match in func_pattern.finditer(content):
            result['functions'].append({
                'name': match.group(1),
                'params': match.group(2).strip(),
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find class definitions
        class_pattern = re.compile(r'class\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*(?::\s*(?:public|private|protected)\s+([a-zA-Z_][a-zA-Z0-9_]*))?\s*{', re.MULTILINE)
        for match in class_pattern.finditer(content):
            result['classes'].append({
                'name': match.group(1),
                'inheritance': match.group(2) if match.group(2) else '',
                'line': content[:match.start()].count('\n') + 1
            })
        
        # Find includes
        include_pattern = re.compile(r'#include\s*[<"]([^>"]+)[>"]', re.MULTILINE)
        for match in include_pattern.finditer(content):
            result['imports'].append(match.group(0).strip())
        
        return result
    
    def _calculate_complexity(self, content: str, metadata: Dict) -> int:
        """Calculate a simple complexity score for the code"""
        score = 0
        
        # Base score from file length
        lines = len(content.split('\n'))
        score += min(lines // 10, 50)  # Max 50 points from length
        
        # Add points for various code elements
        score += len(metadata.get('functions', [])) * 2
        score += len(metadata.get('classes', [])) * 3
        
        # Add points for control structures
        control_keywords = ['if', 'else', 'elif', 'for', 'while', 'switch', 'case', 'try', 'catch']
        for keyword in control_keywords:
            score += len(re.findall(rf'\b{keyword}\b', content, re.IGNORECASE))
        
        # Add points for nested structures
        nested_braces = content.count('{') + content.count('(')
        score += nested_braces // 2
        
        return min(score, 100)  # Cap at 100
    
    def _split_into_chunks(self, content: str, file_info: Dict) -> List[Dict]:
        """Split large files into manageable chunks"""
        chunks = []
        lines = content.split('\n')
        chunk_size = 100  # lines per chunk
        
        for i in range(0, len(lines), chunk_size):
            chunk_lines = lines[i:i + chunk_size]
            chunk_content = '\n'.join(chunk_lines)
            
            chunk_info = file_info.copy()
            chunk_info['content'] = chunk_content
            chunk_info['chunk_index'] = i // chunk_size
            chunk_info['total_chunks'] = (len(lines) + chunk_size - 1) // chunk_size
            chunk_info['file_path'] = f"{file_info['file_path']}#chunk-{i // chunk_size}"
            
            chunks.append(chunk_info)
        
        return chunks
