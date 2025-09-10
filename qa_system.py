import os
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib

EMBEDDINGS_AVAILABLE = False
GEMINI_AVAILABLE = False
OPENAI_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    import faiss
    import numpy as np
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    pass

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    pass

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    pass

class QASystem:
    """Question-Answering system for code repositories"""
    
    def __init__(self):
        global EMBEDDINGS_AVAILABLE, GEMINI_AVAILABLE, OPENAI_AVAILABLE
        
        self.documents = []
        self.embeddings = None
        self.index = None
        self.embedding_model = None
        self.gemini_model = None
        self.openai_client = None
        
        # Initialize embedding model if available
        if EMBEDDINGS_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                print(f"Failed to load embedding model: {e}")
                EMBEDDINGS_AVAILABLE = False
        
        # Initialize Gemini API (preferred)
        if GEMINI_AVAILABLE and os.getenv('GEMINI_API_KEY'):
            try:
                genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                print("✅ Gemini API initialized successfully")
            except Exception as e:
                print(f"Failed to initialize Gemini API: {e}")
        
        # Fallback to OpenAI if Gemini is not available
        elif OPENAI_AVAILABLE and os.getenv('OPENAI_API_KEY'):
            try:
                self.openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
                print("✅ OpenAI API initialized successfully (fallback)")
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}")
    
    def initialize_vectorstore(self, documents: List[Dict]) -> bool:
        """Initialize the vector store with processed documents"""
        try:
            if not documents:
                print("No documents provided for vectorstore initialization")
                return False
            
            # Flatten chunked documents
            self.documents = []
            for doc in documents:
                if isinstance(doc, list):  # Chunked document
                    self.documents.extend(doc)
                else:
                    self.documents.append(doc)
            
            print(f"Processing {len(self.documents)} documents...")
            
            if not EMBEDDINGS_AVAILABLE:
                print("Embeddings not available, using simple text search fallback")
                return True
            
            # Create embeddings for all documents
            texts = []
            for doc in self.documents:
                # Combine file path, metadata, and content for better search
                text_content = f"File: {doc['file_path']}\n"
                
                if doc.get('metadata'):
                    metadata = doc['metadata']
                    if metadata.get('functions'):
                        text_content += f"Functions: {', '.join([f['name'] for f in metadata['functions']])}\n"
                    if metadata.get('classes'):
                        text_content += f"Classes: {', '.join([c['name'] for c in metadata['classes']])}\n"
                
                text_content += doc['content'][:2000]  # Limit content length for embedding
                texts.append(text_content)
            
            print("Generating embeddings...")
            self.embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            
            # Create FAISS index
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(self.embeddings)
            self.index.add(self.embeddings.astype('float32'))
            
            print(f"Vector store initialized with {len(self.documents)} documents")
            return True
            
        except Exception as e:
            print(f"Error initializing vector store: {str(e)}")
            return False
    
    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant documents based on query"""
        try:
            if not self.documents:
                return []
            
            if EMBEDDINGS_AVAILABLE and self.index and self.embedding_model:
                return self._vector_search(query, top_k)
            else:
                return self._text_search(query, top_k)
                
        except Exception as e:
            print(f"Error searching documents: {str(e)}")
            return self._text_search(query, top_k)
    
    def _vector_search(self, query: str, top_k: int) -> List[Dict]:
        """Perform vector-based similarity search"""
        # Encode query
        query_embedding = self.embedding_model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['similarity_score'] = float(score)
                results.append(doc)
        
        return results
    
    def _text_search(self, query: str, top_k: int) -> List[Dict]:
        """Fallback text-based search using simple keyword matching"""
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        # Common programming terms to boost relevance
        code_keywords = {
            'function': ['function', 'def', 'method'],
            'class': ['class', 'object', 'type'],
            'variable': ['variable', 'var', 'const', 'let'],
            'import': ['import', 'require', 'include'],
            'error': ['error', 'exception', 'bug'],
            'test': ['test', 'spec', 'unittest'],
            'main': ['main', 'index', 'app', 'start']
        }
        
        # Expand query with related terms
        expanded_words = set(query_words)
        for word in query_words:
            for key, synonyms in code_keywords.items():
                if word in synonyms or key in word:
                    expanded_words.update(synonyms)
        
        scored_docs = []
        
        for doc in self.documents:
            score = 0
            content_lower = doc['content'].lower()
            file_path_lower = doc['file_path'].lower()
            
            # Score based on original query words (high weight)
            for word in query_words:
                if len(word) >= 3:  # Skip very short words
                    content_matches = content_lower.count(word)
                    score += content_matches * 3
                    
                    if word in file_path_lower:
                        score += 10  # Higher weight for filename matches
            
            # Score based on expanded terms (medium weight)
            for word in expanded_words - query_words:
                if len(word) >= 3:
                    content_matches = content_lower.count(word)
                    score += content_matches * 1
            
            # Check metadata (very high weight)
            if doc.get('metadata'):
                metadata = doc['metadata']
                if metadata.get('functions'):
                    for func in metadata['functions']:
                        func_name = func.get('name', '').lower()
                        for word in query_words:
                            if word in func_name or func_name in word:
                                score += 15
                
                if metadata.get('classes'):
                    for cls in metadata['classes']:
                        cls_name = cls.get('name', '').lower()
                        for word in query_words:
                            if word in cls_name or cls_name in word:
                                score += 15
            
            # Bonus for important file types
            if doc.get('file_path', '').lower().endswith(('.py', '.js', '.java', '.cpp', '.md')):
                score += 2
            
            # Bonus for README files
            if 'readme' in doc.get('file_path', '').lower():
                score += 5
            
            if score > 0:
                doc_copy = doc.copy()
                doc_copy['similarity_score'] = score
                scored_docs.append(doc_copy)
        
        # Sort by score and return top_k
        scored_docs.sort(key=lambda x: x['similarity_score'], reverse=True)
        return scored_docs[:top_k]
    
    def answer_question(self, question: str) -> Dict[str, Any]:
        """Generate an answer to the user's question"""
        try:
            # Search for relevant documents
            relevant_docs = self.search_documents(question, top_k=5)
            
            if not relevant_docs:
                return {
                    'answer': "I couldn't find relevant information in the codebase to answer your question. Please try rephrasing your question or asking about specific files or functions.",
                    'sources': []
                }
            
            # If Gemini or OpenAI is available, use it for better answers
            if self.gemini_model or self.openai_client:
                return self._generate_ai_answer(question, relevant_docs)
            else:
                return self._generate_simple_answer(question, relevant_docs)
                
        except Exception as e:
            return {
                'answer': f"An error occurred while generating the answer: {str(e)}",
                'sources': []
            }
    
    def _generate_ai_answer(self, question: str, relevant_docs: List[Dict]) -> Dict[str, Any]:
        """Generate AI-powered answer using Gemini or OpenAI"""
        try:
            # Prepare context from relevant documents
            context_parts = []
            sources = []
            
            for i, doc in enumerate(relevant_docs[:3]):  # Use top 3 documents
                context_parts.append(f"--- File: {doc['file_path']} ---")
                
                # Add metadata if available
                if doc.get('metadata'):
                    metadata = doc['metadata']
                    if metadata.get('functions'):
                        func_names = [f['name'] for f in metadata['functions']]
                        context_parts.append(f"Functions: {', '.join(func_names)}")
                    if metadata.get('classes'):
                        class_names = [c['name'] for c in metadata['classes']]
                        context_parts.append(f"Classes: {', '.join(class_names)}")
                
                # Add content (truncated)
                content = doc['content'][:1500]  # Limit content length
                context_parts.append(content)
                context_parts.append("")
                
                # Prepare source information
                sources.append({
                    'file': doc['file_path'],
                    'content': doc['content'][:500],  # Preview for user
                    'similarity_score': doc.get('similarity_score', 0)
                })
            
            context = "\n".join(context_parts)
            
            # Create prompt
            prompt = f"""You are a helpful assistant that answers questions about code repositories. 
Based on the following code context, please answer the user's question clearly and concisely.

Context from the repository:
{context}

Question: {question}

Please provide a comprehensive answer that:
1. Directly addresses the question
2. References specific files, functions, or classes when relevant
3. Explains the code's purpose and functionality
4. Provides examples or code snippets if helpful
5. If you cannot find enough information to answer, clearly state what's missing

Answer:"""

            # Try Gemini first (preferred)
            if self.gemini_model:
                try:
                    response = self.gemini_model.generate_content(
                        prompt,
                        generation_config=genai.types.GenerationConfig(
                            max_output_tokens=1000,
                            temperature=0.3,
                        )
                    )
                    
                    answer = response.text.strip()
                    
                    return {
                        'answer': answer,
                        'sources': sources,
                        'model_used': 'Gemini'
                    }
                    
                except Exception as e:
                    print(f"Gemini API error: {e}")
                    # Fallback to OpenAI if available
                    if self.openai_client:
                        return self._generate_openai_answer(prompt, sources)
                    else:
                        return self._generate_simple_answer(question, relevant_docs)
            
            # Fallback to OpenAI
            elif self.openai_client:
                return self._generate_openai_answer(prompt, sources)
            
            # If no AI service is available
            else:
                return self._generate_simple_answer(question, relevant_docs)
                
        except Exception as e:
            print(f"Error generating AI answer: {str(e)}")
            return self._generate_simple_answer(question, relevant_docs)
    
    def _generate_openai_answer(self, prompt: str, sources: List[Dict]) -> Dict[str, Any]:
        """Generate answer using OpenAI (fallback)"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful code analysis assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            answer = response.choices[0].message.content.strip()
            
            return {
                'answer': answer,
                'sources': sources,
                'model_used': 'OpenAI'
            }
            
        except Exception as e:
            print(f"OpenAI API error: {e}")
            raise e
    
    def _generate_simple_answer(self, question: str, relevant_docs: List[Dict]) -> Dict[str, Any]:
        """Generate a simple answer based on relevant documents"""
        sources = []
        answer_parts = []
        
        if not relevant_docs:
            return {
                'answer': "I couldn't find relevant information in the codebase to answer your question. Please try rephrasing your question or asking about specific files or functions.",
                'sources': [],
                'model_used': 'Basic Search'
            }
        
        answer_parts.append(f"Based on the codebase analysis, I found {len(relevant_docs)} relevant files/sections:")
        
        for i, doc in enumerate(relevant_docs[:3], 1):
            answer_parts.append(f"\n{i}. **{doc['file_path']}**")
            
            # Add metadata information
            if doc.get('metadata'):
                metadata = doc['metadata']
                if metadata.get('functions'):
                    func_names = [f['name'] for f in metadata['functions'][:5]]
                    answer_parts.append(f"   - Functions: {', '.join(func_names)}")
                if metadata.get('classes'):
                    class_names = [c['name'] for c in metadata['classes'][:5]]
                    answer_parts.append(f"   - Classes: {', '.join(class_names)}")
            
            # Add content preview
            content_preview = doc['content'][:300].replace('\n', ' ')
            answer_parts.append(f"   - Content preview: {content_preview}...")
            
            # Prepare source information
            sources.append({
                'file': doc['file_path'],
                'content': doc['content'][:500],
                'similarity_score': doc.get('similarity_score', 0)
            })
        
        answer_parts.append("\nTo get more specific information, please ask about particular files, functions, or aspects of the code.")
        
        return {
            'answer': "\n".join(answer_parts),
            'sources': sources,
            'model_used': 'Basic Search'
        }
    
    def get_file_content(self, file_path: str) -> Optional[str]:
        """Get content of a specific file"""
        for doc in self.documents:
            if doc['file_path'] == file_path:
                return doc['content']
        return None
    
    def list_functions(self, file_path: Optional[str] = None) -> List[Dict]:
        """List all functions in the codebase or specific file"""
        functions = []
        
        for doc in self.documents:
            if file_path and doc['file_path'] != file_path:
                continue
            
            if doc.get('metadata') and doc['metadata'].get('functions'):
                for func in doc['metadata']['functions']:
                    func_info = func.copy()
                    func_info['file'] = doc['file_path']
                    functions.append(func_info)
        
        return functions
    
    def list_classes(self, file_path: Optional[str] = None) -> List[Dict]:
        """List all classes in the codebase or specific file"""
        classes = []
        
        for doc in self.documents:
            if file_path and doc['file_path'] != file_path:
                continue
            
            if doc.get('metadata') and doc['metadata'].get('classes'):
                for cls in doc['metadata']['classes']:
                    cls_info = cls.copy()
                    cls_info['file'] = doc['file_path']
                    classes.append(cls_info)
        
        return classes
