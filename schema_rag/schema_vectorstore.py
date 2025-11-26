"""
Schema Vector Store
Phase 2: Schema RAG Implementation

FAISS-based vector store for semantic search over schema documentation.
Enables agents to query database structure using natural language.
"""

import json
import pickle
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import faiss


class SchemaVectorStore:
    """
    Vector store for schema documentation using FAISS.
    
    Provides semantic search capabilities over:
    - Table structures
    - Column information
    - Relationships
    - Sample queries
    """
    
    def __init__(self, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize the vector store.
        
        Args:
            embedding_model: Name of the sentence-transformer model
        """
        self.embedding_model_name = embedding_model
        print(f"Loading embedding model: {embedding_model}")
        self.model = SentenceTransformer(embedding_model)
        print("✓ Embedding model loaded")
        # print("Model card data:", end=" ")
        # print(self.model.model_card_data)  # Trigger model loading
        self.index = None
        self.documents = []
        self.metadata = []
        self.dimension = None
        
    def create_index(self, documents: List[Dict[str, Any]]):
        """
        Create FAISS index from documents.
        
        Args:
            documents: List of document dictionaries with 'content' and 'metadata'
        """
        print(f"Creating embeddings for {len(documents)} documents...")
        
        # Extract text content
        texts = [doc['content'] for doc in documents]
        
        # Generate embeddings
        embeddings = self.model.encode(texts, show_progress_bar=True)
        embeddings = np.array(embeddings).astype('float32')
        
        # Get dimension
        self.dimension = embeddings.shape[1]
        
        # Create FAISS index (L2 distance)
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings)
        
        # Store documents and metadata
        self.documents = documents
        self.metadata = [doc.get('metadata', {}) for doc in documents]
        
        print(f"✓ Index created with {self.index.ntotal} vectors")
        print(f"✓ Embedding dimension: {self.dimension}")
        
    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search for relevant schema documents.
        
        Args:
            query: Natural language query
            top_k: Number of results to return
            
        Returns:
            List of dictionaries with 'document', 'metadata', and 'score'
        """
        if self.index is None:
            raise ValueError("Index not initialized. Call create_index() or load() first.")
        
        # Generate query embedding
        query_embedding = self.model.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        
        # Search
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Format results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents):  # Valid index
                result = {
                    'document': self.documents[idx],
                    'metadata': self.metadata[idx],
                    'score': float(distances[0][i]),
                    'rank': i + 1
                }
                results.append(result)
        
        return results
    
    def save(self, directory: Path):
        """
        Save index and metadata to disk.
        
        Args:
            directory: Directory to save files
        """
        directory.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        index_path = directory / 'faiss_index.bin'
        faiss.write_index(self.index, str(index_path))
        
        # Save documents and metadata
        data_path = directory / 'documents.pkl'
        with open(data_path, 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'metadata': self.metadata,
                'embedding_model': self.embedding_model_name,
                'dimension': self.dimension
            }, f)
        
        print(f"✓ Index saved to: {directory}")
    
    def load(self, directory: Path):
        """
        Load index and metadata from disk.
        
        Args:
            directory: Directory containing saved files
        """
        print(f"SchemaVectorStore.load() - Loading vector store from: {directory}")
        # Load FAISS index
        index_path = directory / 'faiss_index.bin'
        if not index_path.exists():
            raise FileNotFoundError(f"Index not found: {index_path}")
        
        self.index = faiss.read_index(str(index_path))
        print(f"✓ FAISS index loaded: {self.index.ntotal} vectors")
        
        # Load documents and metadata
        print
        data_path = directory / 'documents.pkl'
        with open(data_path, 'rb') as f:
            data = pickle.load(f)
            self.documents = data['documents']
            self.metadata = data['metadata']
            self.embedding_model_name = data['embedding_model']
            self.dimension = data['dimension']
        
        # Verify model matches
        print("SchemaVectorStore.load() - Verifying embedding model name...")
        # print(f"model.model_card_data.model_name: {self.model.model_card_data.model_name}")
        # print(f"model.model_card_data.model_id: {self.model.model_card_data.model_id}")
        # if self.embedding_model_name != self.model.model_card_data.model_name:
        #     print(f"Warning: Loaded model ({self.embedding_model_name}) differs from current model ({self.model.model_card_data.model_name})")
        
        print(f"✓ Index loaded: {self.index.ntotal} vectors, dimension {self.dimension}")
    
    def add_sample_queries(self, sample_queries_path: Path):
        """
        Add sample queries to the vector store as additional documents.
        
        Args:
            sample_queries_path: Path to sample_queries.json
        """
        with open(sample_queries_path, 'r') as f:
            queries_data = json.load(f)
        
        # Create documents from sample queries
        query_documents = []
        for query_info in queries_data.get('queries', []):
            doc_text = f"Query Type: {query_info['category']}\n"
            doc_text += f"Description: {query_info['description']}\n"
            doc_text += f"SQL: {query_info['query']}\n"
            doc_text += f"Use Case: {query_info['use_case']}\n"
            
            document = {
                'content': doc_text,
                'metadata': {
                    'type': 'sample_query',
                    'category': query_info['category'],
                    'query': query_info['query']
                }
            }
            query_documents.append(document)
        
        # Add patterns as documents
        patterns = queries_data.get('patterns', {})
        for pattern_name, pattern_sql in patterns.items():
            doc_text = f"SQL Pattern: {pattern_name}\n"
            doc_text += f"Template: {pattern_sql}\n"
            
            document = {
                'content': doc_text,
                'metadata': {
                    'type': 'sql_pattern',
                    'pattern_name': pattern_name
                }
            }
            query_documents.append(document)
        
        # Add tips as documents
        tips = queries_data.get('tips', [])
        for i, tip in enumerate(tips):
            document = {
                'content': f"SQL Tip: {tip}",
                'metadata': {
                    'type': 'tip',
                    'tip_number': i + 1
                }
            }
            query_documents.append(document)
        
        return query_documents


class SchemaQueryInterface:
    """
    High-level interface for agents to query schema information.
    """
    
    def __init__(self, vector_store_path: Path = None, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize the query interface.
        
        Args:
            vector_store_path: Path to the FAISS index directory
            embedding_model: Name of the sentence-transformer model
        """
        if vector_store_path is None:
                project_root = Path(__file__).parent.parent
                vector_store_path = project_root / 'schema_rag' / 'schema_data' / 'faiss_index'
        print(f"Initializing SchemaQueryInterface.vector_store - embedding model: {embedding_model}")
        self.vector_store = SchemaVectorStore(embedding_model)
        print(f"Loading vector store from : {vector_store_path}")
        try:
            self.vector_store.load(vector_store_path)
            print("✓ Vector store loaded successfully")
        except Exception as e:
            print(f"✗ Failed to load vector store: {e}")
            raise e
        
            
        # Load sample queries for reference
        print("Loading sample queries for reference...")
        sample_queries_path = vector_store_path.parent / 'sample_queries.json'
        if sample_queries_path.exists():
            with open(sample_queries_path, 'r') as f:
                self.sample_queries = json.load(f)
        else:
            self.sample_queries = {}
        print("✓ Sample queries loaded - number of queries:", len(self.sample_queries.get('queries', [])))
        
    def get_table_info(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Get relevant table information based on a query.
        
        Args:
            query: Natural language query about tables
            top_k: Number of results to return
            
        Returns:
            List of relevant schema documents
        """
        results = self.vector_store.search(query, top_k=top_k)
        return results
    
    def get_sample_query(self, category: str) -> Optional[Dict[str, Any]]:
        """
        Get a sample query by category.
        
        Args:
            category: Query category (e.g., 'player_lookup', 'batting_season')
            
        Returns:
            Sample query information or None
        """
        for query_info in self.sample_queries.get('queries', []):
            if query_info['category'] == category:
                return query_info
        return None
    
    def find_similar_queries(self, description: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Find sample queries similar to a description.
        
        Args:
            description: Description of desired query
            top_k: Number of results
            
        Returns:
            List of similar sample queries
        """
        results = self.vector_store.search(description, top_k=top_k)
        
        # Filter for query-type documents
        query_results = [r for r in results if r['metadata'].get('type') == 'sample_query']
        
        return query_results[:top_k]
    
    def get_column_info(self, table_name: str) -> Optional[Dict[str, Any]]:
        """
        Get column information for a specific table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            Table column information from sample queries
        """
        common_columns = self.sample_queries.get('common_columns', {})
        return common_columns.get(table_name)
    
    def get_tips(self) -> List[str]:
        """
        Get SQL tips for agents.
        
        Returns:
            List of helpful SQL tips
        """
        return self.sample_queries.get('tips', [])
