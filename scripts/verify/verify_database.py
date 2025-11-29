#!/usr/bin/env python3
"""
Database Verification Script
Phase 1: Foundation Setup

This script verifies:
1. Database connection
2. Required tables exist
3. Table access permissions
4. Basic query functionality
"""

import sys
import yaml
import psycopg2
from pathlib import Path
from typing import List, Tuple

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
    config_path = Path(__file__).parent.parent.parent / 'src' / 'baseball_analyst' / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def test_connection(config: dict) -> Tuple[bool, str]:
    """Test database connection"""
    try:
        db_config = config['database']
        conn = psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            dbname=db_config['dbname'],
            user=db_config['user'],
            password=db_config['password']
        )
        conn.close()
        return True, "Connection successful"
    except psycopg2.OperationalError as e:
        return False, f"Connection failed: {str(e)}"
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"


def check_tables(config: dict) -> Tuple[bool, List[str], List[str]]:
    """Check if required tables exist"""
    db_config = config['database']
    
    try:
        conn = psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            dbname=db_config['dbname'],
            user=db_config['user'],
            password=db_config['password']
        )
        cursor = conn.cursor()
        
        # Query for existing tables
        cursor.execute("""
            SELECT tablename 
            FROM pg_tables 
            WHERE schemaname = 'public'
        """)
        
        existing_tables = [row[0] for row in cursor.fetchall()]
        
        found_tables = []
        missing_tables = []
        
        for table in REQUIRED_TABLES:
            if table in existing_tables:
                found_tables.append(table)
            else:
                missing_tables.append(table)
        
        cursor.close()
        conn.close()
        
        return len(missing_tables) == 0, found_tables, missing_tables
        
    except Exception as e:
        return False, [], REQUIRED_TABLES


def test_query(config: dict) -> Tuple[bool, str]:
    """Test a simple query"""
    db_config = config['database']
    
    try:
        conn = psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            dbname=db_config['dbname'],
            user=db_config['user'],
            password=db_config['password']
        )
        cursor = conn.cursor()
        
        # Test query: Get count of players
        cursor.execute("SELECT COUNT(*) FROM people")
        count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        return True, f"Query successful - Found {count:,} players in database"
        
    except Exception as e:
        return False, f"Query failed: {str(e)}"


def main():
    """Main verification routine"""
    print("=" * 60)
    print("Database Verification Script")
    print("The Diamond Dynasty Analyst - Phase 1")
    print("=" * 60)
    print()
    
    # Load configuration
    print("[1/4] Loading configuration...")
    try:
        config = load_config()
        print("✓ Configuration loaded")
        print(f"    Database: {config['database']['dbname']}")
        print(f"    Host: {config['database']['host']}:{config['database']['port']}")
    except Exception as e:
        print(f"✗ Failed to load configuration: {e}")
        sys.exit(1)
    print()
    
    # Test connection
    print("[2/4] Testing database connection...")
    success, message = test_connection(config)
    if success:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")
        print("\nPlease check your database credentials in src/baseball_analyst/config/config.yaml")
        sys.exit(1)
    print()
    
    # Check tables
    print("[3/4] Checking required tables...")
    all_found, found, missing = check_tables(config)
    
    if all_found:
        print(f"✓ All {len(REQUIRED_TABLES)} required tables found")
        for table in found:
            print(f"    ✓ {table}")
    else:
        print(f"✗ Missing {len(missing)} required tables:")
        for table in missing:
            print(f"    ✗ {table}")
        if found:
            print(f"\n  Found {len(found)} tables:")
            for table in found:
                print(f"    ✓ {table}")
        sys.exit(1)
    print()
    
    # Test query
    print("[4/4] Testing database query...")
    success, message = test_query(config)
    if success:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")
        sys.exit(1)
    print()
    
    # Success!
    print("=" * 60)
    print("✓ All verification checks passed!")
    print("=" * 60)
    print()
    print("Your database is properly configured and ready for use.")
    print("You can now proceed to Phase 2: Schema RAG Implementation")
    print()


if __name__ == "__main__":
    main()
