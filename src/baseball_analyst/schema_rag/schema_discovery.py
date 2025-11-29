#!/usr/bin/env python3
"""
Schema Discovery Script
Phase 2: Schema RAG Implementation

This script discovers and documents the schema of the 11 required Lahman Database tables:
- Extracts table structures (columns, types, constraints)
- Documents relationships and foreign keys
- Generates comprehensive schema metadata
- Saves to JSON for vector embedding
"""

import sys
import json
import yaml
import psycopg2
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


# Required tables for the POC
REQUIRED_TABLES = [
    'people',
    'batting',
    'pitching',
    'fielding',
    'teams',
    'salaries',
    'awardsplayers',
    'allstarfull',
    'seriespost',
    'battingpost',
    'pitchingpost'
]


def load_config() -> dict:
    """Load configuration from config.yaml"""
    config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_table_columns(cursor, table_name: str) -> List[Dict[str, Any]]:
    """Get detailed column information for a table"""
    query = """
        SELECT 
            column_name,
            data_type,
            character_maximum_length,
            is_nullable,
            column_default,
            ordinal_position
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = %s
        ORDER BY ordinal_position;
    """
    
    cursor.execute(query, (table_name,))
    columns = []
    
    for row in cursor.fetchall():
        col_info = {
            'name': row[0],
            'type': row[1],
            'max_length': row[2],
            'nullable': row[3] == 'YES',
            'default': row[4],
            'position': row[5]
        }
        columns.append(col_info)
    
    return columns


def get_primary_keys(cursor, table_name: str) -> List[str]:
    """Get primary key columns for a table"""
    query = """
        SELECT kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        WHERE tc.constraint_type = 'PRIMARY KEY'
        AND tc.table_schema = 'public'
        AND tc.table_name = %s
        ORDER BY kcu.ordinal_position;
    """
    
    cursor.execute(query, (table_name,))
    return [row[0] for row in cursor.fetchall()]


def get_foreign_keys(cursor, table_name: str) -> List[Dict[str, Any]]:
    """Get foreign key relationships for a table"""
    query = """
        SELECT
            kcu.column_name,
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name,
            tc.constraint_name
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
            AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
        AND tc.table_schema = 'public'
        AND tc.table_name = %s;
    """
    
    cursor.execute(query, (table_name,))
    foreign_keys = []
    
    for row in cursor.fetchall():
        fk_info = {
            'column': row[0],
            'references_table': row[1],
            'references_column': row[2],
            'constraint_name': row[3]
        }
        foreign_keys.append(fk_info)
    
    return foreign_keys


def get_table_indexes(cursor, table_name: str) -> List[Dict[str, Any]]:
    """Get indexes for a table"""
    query = """
        SELECT
            i.relname AS index_name,
            a.attname AS column_name,
            ix.indisunique AS is_unique
        FROM pg_class t
        JOIN pg_index ix ON t.oid = ix.indrelid
        JOIN pg_class i ON i.oid = ix.indexrelid
        JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = ANY(ix.indkey)
        WHERE t.relkind = 'r'
        AND t.relname = %s
        ORDER BY i.relname, a.attnum;
    """
    
    cursor.execute(query, (table_name,))
    indexes = {}
    
    for row in cursor.fetchall():
        index_name = row[0]
        if index_name not in indexes:
            indexes[index_name] = {
                'name': index_name,
                'columns': [],
                'unique': row[2]
            }
        indexes[index_name]['columns'].append(row[1])
    
    return list(indexes.values())


def get_table_row_count(cursor, table_name: str) -> int:
    """Get approximate row count for a table"""
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        return cursor.fetchone()[0]
    except Exception:
        return 0


def get_sample_data(cursor, table_name: str, limit: int = 3) -> List[Dict[str, Any]]:
    """Get sample rows from table"""
    try:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit};")
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        
        samples = []
        for row in rows:
            sample = {}
            for i, col in enumerate(columns):
                value = row[i]
                # Convert to string for JSON serialization
                sample[col] = str(value) if value is not None else None
            samples.append(sample)
        
        return samples
    except Exception:
        return []


def discover_schema(config: dict) -> Dict[str, Any]:
    """Main schema discovery function"""
    print("=" * 60)
    print("Schema Discovery Script")
    print("Phase 2: Schema RAG Implementation")
    print("=" * 60)
    print()
    
    db_config = config['database']
    
    # Connect to database
    print("[1/3] Connecting to database...")
    try:
        conn = psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            dbname=db_config['dbname'],
            user=db_config['user'],
            password=db_config['password']
        )
        cursor = conn.cursor()
        print(f"✓ Connected to {db_config['dbname']}")
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        sys.exit(1)
    print()
    
    # Discover schema for each table
    print("[2/3] Discovering schema for 11 tables...")
    schema_metadata = {
        'generated_at': datetime.now().isoformat(),
        'database': db_config['dbname'],
        'tables': {}
    }
    
    for table_name in REQUIRED_TABLES:
        print(f"  Analyzing: {table_name}...", end=" ")
        
        try:
            table_info = {
                'name': table_name,
                'columns': get_table_columns(cursor, table_name),
                'primary_keys': get_primary_keys(cursor, table_name),
                'foreign_keys': get_foreign_keys(cursor, table_name),
                'indexes': get_table_indexes(cursor, table_name),
                'row_count': get_table_row_count(cursor, table_name),
                'sample_data': get_sample_data(cursor, table_name, limit=2)
            }
            
            schema_metadata['tables'][table_name] = table_info
            print(f"✓ ({len(table_info['columns'])} columns, {table_info['row_count']:,} rows)")
            
        except Exception as e:
            print(f"✗ Error: {e}")
            schema_metadata['tables'][table_name] = {'error': str(e)}
    
    cursor.close()
    conn.close()
    print()
    
    # Generate relationship documentation
    print("[3/3] Documenting table relationships...")
    relationships = []
    
    for table_name, table_info in schema_metadata['tables'].items():
        if 'foreign_keys' in table_info:
            for fk in table_info['foreign_keys']:
                relationship = {
                    'from_table': table_name,
                    'from_column': fk['column'],
                    'to_table': fk['references_table'],
                    'to_column': fk['references_column'],
                    'type': 'foreign_key'
                }
                relationships.append(relationship)
    
    schema_metadata['relationships'] = relationships
    print(f"✓ Documented {len(relationships)} relationships")
    print()
    
    return schema_metadata


def save_schema_metadata(schema_metadata: Dict[str, Any], output_path: Path):
    """Save schema metadata to JSON file"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(schema_metadata, f, indent=2)
    
    print(f"✓ Schema metadata saved to: {output_path}")


def generate_schema_documents(schema_metadata: Dict[str, Any]) -> List[Dict[str, str]]:
    """Generate searchable documents for each table"""
    documents = []
    
    for table_name, table_info in schema_metadata['tables'].items():
        if 'error' in table_info:
            continue
        
        # Create comprehensive text description
        doc_text = f"Table: {table_name}\n\n"
        
        # Add column information
        doc_text += "Columns:\n"
        for col in table_info['columns']:
            nullable = "NULL" if col['nullable'] else "NOT NULL"
            doc_text += f"  - {col['name']}: {col['type']} {nullable}\n"
        
        # Add primary keys
        if table_info['primary_keys']:
            doc_text += f"\nPrimary Keys: {', '.join(table_info['primary_keys'])}\n"
        
        # Add foreign keys
        if table_info['foreign_keys']:
            doc_text += "\nForeign Keys:\n"
            for fk in table_info['foreign_keys']:
                doc_text += f"  - {fk['column']} → {fk['references_table']}.{fk['references_column']}\n"
        
        # Add row count
        doc_text += f"\nApproximate Rows: {table_info['row_count']:,}\n"
        
        # Add description based on table purpose
        descriptions = {
            'people': 'Contains biographical information about players, managers, and umpires.',
            'batting': 'Regular season batting statistics by player, year, and team.',
            'pitching': 'Regular season pitching statistics by player, year, and team.',
            'fielding': 'Regular season fielding statistics by player, year, team, and position.',
            'teams': 'Team statistics and standings by year.',
            'salaries': 'Player salary information by year.',
            'awardsplayers': 'Individual player awards (MVP, Cy Young, etc.).',
            'allstarfull': 'All-Star game appearances.',
            'seriespost': 'Postseason series results.',
            'battingpost': 'Postseason batting statistics.',
            'pitchingpost': 'Postseason pitching statistics.'
        }
        
        if table_name in descriptions:
            doc_text += f"\nDescription: {descriptions[table_name]}\n"
        
        document = {
            'table': table_name,
            'content': doc_text,
            'metadata': {
                'column_count': len(table_info['columns']),
                'has_foreign_keys': len(table_info['foreign_keys']) > 0,
                'row_count': table_info['row_count']
            }
        }
        
        documents.append(document)
    
    return documents


def main():
    """Main execution"""
    # Load configuration
    config = load_config()
    
    # Discover schema
    schema_metadata = discover_schema(config)
    
    # Save schema metadata
    output_path = Path(__file__).parent.parent / 'schema_rag' / 'schema_data' / 'schema_docs.json'
    save_schema_metadata(schema_metadata, output_path)
    
    # Generate documents for embedding
    documents = generate_schema_documents(schema_metadata)
    docs_path = Path(__file__).parent.parent / 'schema_rag' / 'schema_data' / 'schema_documents.json'
    with open(docs_path, 'w') as f:
        json.dump(documents, f, indent=2)
    print(f"✓ Schema documents saved to: {docs_path}")
    print()
    
    # Summary
    print("=" * 60)
    print("✓ Schema Discovery Complete!")
    print("=" * 60)
    print()
    print(f"Tables analyzed: {len(schema_metadata['tables'])}")
    print(f"Relationships documented: {len(schema_metadata['relationships'])}")
    print(f"Documents generated: {len(documents)}")
    print()
    print("Next step: Run setup_schema_rag.py to initialize FAISS vector store")
    print()


if __name__ == "__main__":
    main()
