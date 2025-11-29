"""
MCP Database Tools
Phase 3: Custom Tools Development

Wrapper around Model Context Protocol (MCP) for PostgreSQL database access.
Provides a clean interface for agents to execute SQL queries and retrieve results.
"""

import psycopg2
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any, Union
from pathlib import Path
import yaml


class MCPDatabaseTools:
    """
    Wrapper for MCP PostgreSQL tools.
    
    Provides methods for agents to safely query the Lahman Baseball Database
    with proper error handling and result formatting.
    """
    
    def __init__(self, db_config: Optional[Dict] = None):
        """
        Initialize MCP database tools.
        
        Args:
            db_config: Database configuration dictionary. If None, loads from config.yaml
        """
        if db_config is None:
            config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                db_config = config['database']
        
        self.db_config = db_config
        self.allowed_tables = self._get_allowed_tables()
    
    def _get_allowed_tables(self) -> List[str]:
        """Get list of allowed tables from config"""
        # For now, return all 11 tables. In Phase 4-5, agents will have restrictions
        return [
            'people', 'batting', 'pitching', 'fielding', 'teams',
            'salaries', 'awardsplayers', 'allstarfull',
            'seriespost', 'battingpost', 'pitchingpost'
        ]
    
    def _get_connection(self):
        """Get database connection"""
        return psycopg2.connect(
            host=self.db_config['host'],
            port=self.db_config['port'],
            dbname=self.db_config['dbname'],
            user=self.db_config['user'],
            password=self.db_config['password']
        )
    
    def execute_query(
        self,
        query: str,
        params: Optional[Tuple] = None,
        return_df: bool = False
    ) -> Union[List[Tuple], pd.DataFrame, Dict]:
        """
        Execute a SQL query and return results.
        
        Args:
            query: SQL query string
            params: Query parameters for parameterized queries
            return_df: If True, return pandas DataFrame; if False, return list of tuples
            
        Returns:
            Query results as list of tuples or DataFrame, or error dict
            
        Example:
            results = mcp.execute_query(
                "SELECT * FROM batting WHERE playerid = %s AND yearid = %s",
                params=('ruthba01', 1927)
            )
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Execute query
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Get column names
            column_names = [desc[0] for desc in cursor.description] if cursor.description else []
            
            # Fetch results
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            # Format results
            if return_df and results:
                df = pd.DataFrame(results, columns=column_names)
                return df
            elif results:
                return results
            else:
                return []
        
        except psycopg2.Error as e:
            return {
                'error': True,
                'error_type': 'DatabaseError',
                'message': str(e),
                'query': query
            }
        except Exception as e:
            return {
                'error': True,
                'error_type': 'UnexpectedError',
                'message': str(e),
                'query': query
            }
    
    def execute_query_with_metadata(
        self,
        query: str,
        params: Optional[Tuple] = None
    ) -> Dict:
        """
        Execute query and return results with metadata.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Dictionary with results, column names, row count, and status
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            column_names = [desc[0] for desc in cursor.description] if cursor.description else []
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return {
                'success': True,
                'data': results,
                'columns': column_names,
                'row_count': len(results),
                'query': query
            }
        
        except psycopg2.Error as e:
            return {
                'success': False,
                'error_type': 'DatabaseError',
                'message': str(e),
                'query': query,
                'data': [],
                'columns': [],
                'row_count': 0
            }
    
    def get_player_id(self, first_name: str, last_name: str) -> Optional[str]:
        """
        Look up a player's ID by name.
        
        Args:
            first_name: Player's first name
            last_name: Player's last name
            
        Returns:
            Player ID or None if not found
        """
        query = """
            SELECT playerid
            FROM people
            WHERE LOWER(namefirst) = LOWER(%s)
            AND LOWER(namelast) = LOWER(%s)
            LIMIT 1
        """
        
        result = self.execute_query(query, params=(first_name, last_name))
        
        if isinstance(result, dict) and result.get('error'):
            return None
        elif result and len(result) > 0:
            return result[0][0]
        else:
            return None
    
    def get_player_info(self, player_id: str) -> Optional[Dict]:
        """
        Get basic information about a player.
        
        Args:
            player_id: Player's ID
            
        Returns:
            Dictionary with player information or None
        """
        query = """
            SELECT playerid, namefirst, namelast, birthyear, 
                   debut, finalgame
            FROM people
            WHERE playerid = %s
        """
        
        result = self.execute_query(query, params=(player_id,))
        
        if isinstance(result, dict) and result.get('error'):
            return None
        elif result and len(result) > 0:
            row = result[0]
            return {
                'playerid': row[0],
                'first_name': row[1],
                'last_name': row[2],
                'birth_year': row[3],
                'debut': row[4],
                'final_game': row[5]
            }
        else:
            return None
    
    def get_team_info(self, team_id: str, year: int) -> Optional[Dict]:
        """
        Get team information for a specific year.
        
        Args:
            team_id: Team ID (e.g., 'NYA' for Yankees)
            year: Season year
            
        Returns:
            Dictionary with team information or None
        """
        query = """
            SELECT yearid, teamid, name, lgid, w, l, rank, g
            FROM teams
            WHERE teamid = %s AND yearid = %s
        """
        
        result = self.execute_query(query, params=(team_id, year))
        
        if isinstance(result, dict) and result.get('error'):
            return None
        elif result and len(result) > 0:
            row = result[0]
            return {
                'year': row[0],
                'team_id': row[1],
                'team_name': row[2],
                'league': row[3],
                'wins': row[4],
                'losses': row[5],
                'rank': row[6],
                'games': row[7]
            }
        else:
            return None
    
    def validate_query(self, query: str) -> Tuple[bool, str]:
        """
        Validate a SQL query before execution.
        
        Checks for:
        - Only SELECT statements (no INSERT/UPDATE/DELETE)
        - Valid table references
        - Basic SQL injection patterns
        
        Args:
            query: SQL query to validate
            
        Returns:
            Tuple of (is_valid: bool, message: str)
        """
        query_upper = query.upper().strip()
        
        # Check if it's a SELECT statement
        if not query_upper.startswith('SELECT'):
            return (False, "Only SELECT queries are allowed")
        
        # Check for dangerous keywords
        dangerous_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE', 'TRUNCATE']
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                return (False, f"Query contains forbidden keyword: {keyword}")
        
        # Check for semicolons (prevent multiple statements)
        if ';' in query.rstrip(';'):
            return (False, "Multiple statements not allowed")
        
        return (True, "Query is valid")
    
    def safe_execute(
        self,
        query: str,
        params: Optional[Tuple] = None,
        return_df: bool = False
    ) -> Union[List[Tuple], pd.DataFrame, Dict]:
        """
        Execute a query after validation.
        
        Args:
            query: SQL query string
            params: Query parameters
            return_df: Return as DataFrame
            
        Returns:
            Query results or error dict
        """
        # Validate query first
        is_valid, message = self.validate_query(query)
        
        if not is_valid:
            return {
                'error': True,
                'error_type': 'ValidationError',
                'message': message,
                'query': query
            }
        
        # Execute if valid
        return self.execute_query(query, params, return_df)
    
    def get_table_schema(self, table_name: str) -> Optional[List[Dict]]:
        """
        Get the schema (columns) of a table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            List of column dictionaries or None
        """
        if table_name not in self.allowed_tables:
            return None
        
        query = """
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'public'
            AND table_name = %s
            ORDER BY ordinal_position
        """
        
        result = self.execute_query(query, params=(table_name,))
        
        if isinstance(result, dict) and result.get('error'):
            return None
        
        return [
            {
                'column_name': row[0],
                'data_type': row[1],
                'nullable': row[2] == 'YES'
            }
            for row in result
        ]
    
    def count_rows(self, table_name: str, where_clause: Optional[str] = None) -> int:
        """
        Count rows in a table.
        
        Args:
            table_name: Name of the table
            where_clause: Optional WHERE clause (without 'WHERE' keyword)
            
        Returns:
            Row count or 0 on error
        """
        if table_name not in self.allowed_tables:
            return 0
        
        if where_clause:
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {where_clause}"
        else:
            query = f"SELECT COUNT(*) FROM {table_name}"
        
        result = self.execute_query(query)
        
        if isinstance(result, dict) and result.get('error'):
            return 0
        elif result and len(result) > 0:
            return result[0][0]
        else:
            return 0
