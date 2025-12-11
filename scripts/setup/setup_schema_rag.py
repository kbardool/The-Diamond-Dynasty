#!/usr/bin/env python3
"""
Schema RAG Setup Script
Phase 2: Schema RAG Implementation

This script orchestrates the complete Schema RAG initialization:
1. Runs schema discovery
2. Load schema definitions and table information
3. Load sample queries 
3. Creates FAISS vector embeddings
4. Initializes and saves the vector store
"""

import sys
import json
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from baseball_analyst.schema_rag.schema_vectorstore import SchemaVectorStore
from baseball_analyst.utils import find_project_root  

def main():
    """Main setup routine"""
    print("=" * 70)
    print("Schema RAG Setup")
    print("Phase 2: Initialize FAISS Vector Store")
    print("=" * 70)
    print()
    
    # Define paths
    project_root = find_project_root()
    print(f"Project root found at: {project_root}")
    schema_data_dir = project_root / 'data'
    schema_docs_dir = schema_data_dir / 'documents'
    schema_docs_path = schema_docs_dir / 'schema_documents.json'
    sample_queries_path = schema_data_dir / 'sample_queries.json'
    vector_store_path = schema_data_dir / 'faiss_index'
    ttl_steps = 7
    
    # Step 1: Check if schema discovery has been run
    print(f"[1/{ttl_steps}] Checking for schema definitions...")
    if not schema_docs_path.exists():
        print("✗ schema definitions not found!", schema_docs_path)
        print()
        print("Please run schema discovery first:")
        print("  python schema_rag/schema_discovery.py")
        print()
        sys.exit(1)
    else:
        print(f"✓ Found schema definitions at {schema_docs_path}")
        
    # Step 2: Create Vector Store
    print(f"[2/{ttl_steps}] Creating SchemaVectorStore...")
    try:
        vector_store = SchemaVectorStore(embedding_model="all-MiniLM-L6-v2")
        print(f"✓ Vector store initialized ")
    except Exception as e:   
        print("✗ Error initializing vector store:", e)
        
    print()
    
    # Step 3: Load schema definitions
    print(f"[3/{ttl_steps}] Loading schema definitions...")
    with open(schema_docs_path, 'r') as f:
        schema_documents = json.load(f)
    
    print(f"✓ Loaded {len(schema_documents)} schema documents")
    # schema_documents = vector_store.add_schema_definitions(schema_definitions_path)    
    print(f"✓ Loaded {len(schema_documents)} schema definitions type {type(schema_documents)} {len(schema_documents)}")
    print()
    
    
    # Step 4: Load and add sample queries
    print(f"[4/{ttl_steps}] Loading sample queries...")
    
    if sample_queries_path.exists():
        query_documents = vector_store.add_sample_queries(sample_queries_path)
        print(f"✓ Loaded {len(query_documents)} sample query documents")
    else:
        print("⚠ Sample queries not found, skipping")
        query_documents = []
    
    # Combine all documents
    all_documents = schema_documents + query_documents
    print(f"✓ Total documents to index: {len(all_documents)}")
    print()
    
    # Step 5: Create FAISS index
    print(f"[5/{ttl_steps}] Creating FAISS index with embeddings...")
    print("This may take a minute...")
    print()   
    vector_store.create_index(all_documents)
    print()
    
    # Step 6: Save vector store
    print(f"[6/{ttl_steps}] Saving vector store...at {vector_store_path}")
    vector_store.save(vector_store_path)
    print()
    
    # Summary
    print("=" * 70)
    print("✓ Schema RAG Setup Complete!")
    print("=" * 70)
    print()
    print(f"Vector store location: {vector_store_path}")
    print(f"Total vectors indexed: {len(all_documents)}")
    print(f"Embedding dimension  : {vector_store.dimension}")
    print()
    
    # Test the vector store
    print("Testing vector store with sample query...")
    test_query = "How do I get batting statistics for a player?"
    results = vector_store.search(test_query, top_k=3)
    
    print(f"\nQuery: '{test_query}'")
    print(f"Top {len(results)} results:")
    for i, result in enumerate(results, 1):
        doc_type = result['metadata'].get('type', 'schema')
        table = result['document'].get('table', 'N/A')
        print(f"  {i}. Type: {doc_type}, Table: {table}, Score: {result['score']:.4f}")
    print()
    
    test_query = "What fields are in the fielding table?"
    results = vector_store.search(test_query, top_k=3)
    
    print(f"\nQuery: '{test_query}'")
    print(f"Top {len(results)} results:")
    for i, result in enumerate(results, 1):
        doc_type = result['metadata'].get('type', 'schema')
        table = result['document'].get('table', 'N/A')
        print(f"  {i}. Type: {doc_type}, Table: {table}, Score: {result['score']:.4f}")
    print()
    
    print("=" * 70)
    print("Next Steps:")
    print("1. Agents can now query schema using SchemaQueryInterface")
    print("2. Proceed to Phase 3: Custom Tools Development")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
