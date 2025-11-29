#!/usr/bin/env python3
"""
Schema RAG Setup Script
Phase 2: Schema RAG Implementation

This script orchestrates the complete Schema RAG initialization:
1. Runs schema discovery
2. Loads schema documents and sample queries
3. Creates FAISS vector embeddings
4. Initializes and saves the vector store
"""

import sys
import json
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from baseball_analyst.schema_rag.schema_vectorstore import SchemaVectorStore


def main():
    """Main setup routine"""
    print("=" * 70)
    print("Schema RAG Setup")
    print("Phase 2: Initialize FAISS Vector Store")
    print("=" * 70)
    print()
    
    # Define paths
    project_root = Path(__file__).parent.parent
    schema_data_dir = project_root / 'schema_rag' / 'schema_data'
    schema_docs_path = schema_data_dir / 'schema_documents.json'
    sample_queries_path = schema_data_dir / 'sample_queries.json'
    vector_store_path = schema_data_dir / 'faiss_index'
    
    # Step 1: Check if schema discovery has been run
    print("[1/5] Checking for schema documents...")
    if not schema_docs_path.exists():
        print("✗ Schema documents not found!")
        print()
        print("Please run schema discovery first:")
        print("  python schema_rag/schema_discovery.py")
        print()
        sys.exit(1)
    
    print(f"✓ Found schema documents: {schema_docs_path}")
    print()
    
    # Step 2: Load schema documents
    print("[2/5] Loading schema documents...")
    with open(schema_docs_path, 'r') as f:
        schema_documents = json.load(f)
    
    print(f"✓ Loaded {len(schema_documents)} schema documents")
    print()
    
    # Step 3: Load and add sample queries
    print("[3/5] Loading sample queries...")
    vector_store = SchemaVectorStore(embedding_model="all-MiniLM-L6-v2")
    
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
    
    # Step 4: Create FAISS index
    print("[4/5] Creating FAISS index with embeddings...")
    print("This may take a minute...")
    print()
    
    vector_store.create_index(all_documents)
    print()
    
    # Step 5: Save vector store
    print("[5/5] Saving vector store...")
    vector_store.save(vector_store_path)
    print()
    
    # Summary
    print("=" * 70)
    print("✓ Schema RAG Setup Complete!")
    print("=" * 70)
    print()
    print(f"Vector store location: {vector_store_path}")
    print(f"Total vectors indexed: {len(all_documents)}")
    print(f"Embedding dimension: {vector_store.dimension}")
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
    
    print("=" * 70)
    print("Next Steps:")
    print("1. Agents can now query schema using SchemaQueryInterface")
    print("2. Proceed to Phase 3: Custom Tools Development")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
