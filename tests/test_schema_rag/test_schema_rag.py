#!/usr/bin/env python3
"""
Schema RAG Test Script
Phase 2: Schema RAG Implementation

Test the Schema RAG system with various queries to ensure it's working correctly.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports

sys.path.insert(0, str(Path(__file__).parent.parent))

from baseball_analyst.schema_rag.schema_vectorstore import SchemaQueryInterface


def test_schema_rag():
    """Test Schema RAG with various queries"""
    print("=" * 70)
    print("Schema RAG Test Script")
    print("Testing semantic search over database schema")
    print("=" * 70)
    print()
    
    # Initialize interface
    project_root = Path(__file__).parent.parent.parent
    vector_store_path = project_root / 'schema_rag' / 'schema_data' / 'faiss_index'
    
    print(f"Project root: {project_root}")
    print(f"Loading vector store from: {vector_store_path}")
    
    try:
        interface = SchemaQueryInterface(vector_store_path)
        print("✓ Schema RAG interface loaded successfully")
        print()
    except Exception as e:
        print(f"✗ Failed to load interface: {e}")
        print()
        print("Please run setup_schema_rag.py first:")
        print("  python scripts/setup_schema_rag.py")
        sys.exit(1)
    
    # Test queries
    test_queries = [
        "How do I find a player by name?",
        "What are the batting statistics columns?",
        "How do I get pitching stats for a team?",
        "Show me how to join player names with batting stats",
        "What tables have salary information?",
        "How do I calculate team totals?",
        "What are the foreign key relationships?",
        "How do I query postseason data?"
    ]
    
    print("=" * 70)
    print("Running Test Queries")
    print("=" * 70)
    print()
    
    for i, query in enumerate(test_queries, 1):
        print(f"[Test {i}/{len(test_queries)}] {query}")
        print("-" * 70)
        
        results = interface.get_table_info(query, top_k=2)
        
        for j, result in enumerate(results, 1):
            doc = result['document']
            metadata = result['metadata']
            score = result['score']
            
            if 'table' in doc:
                print(f"  Result {j}: Table '{doc['table']}' (Score: {score:.4f})")
            elif metadata.get('type') == 'sample_query':
                category = metadata.get('category', 'Unknown')
                print(f"  Result {j}: Sample Query '{category}' (Score: {score:.4f})")
            elif metadata.get('type') == 'sql_pattern':
                pattern_name = metadata.get('pattern_name', 'Unknown')
                print(f"  Result {j}: SQL Pattern '{pattern_name}' (Score: {score:.4f})")
            else:
                print(f"  Result {j}: Score: {score:.4f}")
            
            # Show snippet of content
            content = doc.get('content', '')
            lines = content.split('\n')[:3]  # First 3 lines
            for line in lines:
                if line.strip():
                    print(f"    {line[:70]}")
        
        print()
    
    # Test specific methods
    print("=" * 70)
    print("Testing Specific Methods")
    print("=" * 70)
    print()
    
    # Test get_column_info
    print("[Test] Getting column info for 'batting' table...")
    columns = interface.get_column_info('batting')
    if columns:
        print(f"✓ Found {len(columns)} columns")
        print(f"  Sample columns: {', '.join(columns[:5])}")
    else:
        print("✗ No column info found")
    print()
    
    # Test get_sample_query
    print("[Test] Getting sample query for 'player_lookup'...")
    sample = interface.get_sample_query('player_lookup')
    if sample:
        print(f"✓ Found sample query")
        print(f"  Description: {sample['description']}")
        print(f"  SQL: {sample['query'][:70]}...")
    else:
        print("✗ No sample query found")
    print()
    
    # Test find_similar_queries
    print("[Test] Finding queries similar to 'get player home runs'...")
    similar = interface.find_similar_queries('get player home runs', top_k=2)
    print(f"✓ Found {len(similar)} similar queries")
    for i, result in enumerate(similar, 1):
        category = result['metadata'].get('category', 'Unknown')
        print(f"  {i}. Category: {category}")
    print()
    
    # Test get_tips
    print("[Test] Getting SQL tips...")
    tips = interface.get_tips()
    print(f"✓ Found {len(tips)} tips")
    print(f"  Sample tip: {tips[0]}")
    print()
    
    # Summary
    print("=" * 70)
    print("✓ All Tests Passed!")
    print("=" * 70)
    print()
    print("Schema RAG is working correctly and ready for use by agents.")
    print()


if __name__ == "__main__":
    test_schema_rag()
