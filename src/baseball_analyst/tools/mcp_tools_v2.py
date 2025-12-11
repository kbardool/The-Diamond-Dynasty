"""
MCP Database Tools - FastMCP Implementation
Phase 3: Custom Tools Development

FastMCP server for PostgreSQL database access to the Lahman Baseball Database.
Provides MCP tools for agents to execute SQL queries and retrieve baseball statistics.
"""

from fastmcp import FastMCP
import psycopg2
from psycopg2 import pool
from typing import Dict, List, Optional, Any
from pathlib import Path
from contextlib import asynccontextmanager
import yaml
import logging
from baseball_analyst.utils.utils import find_project_root

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("baseball-database")

# Global variables for configuration and connection pool
DB_CONFIG: Optional[Dict] = None
CONNECTION_POOL: Optional[pool.SimpleConnectionPool] = None
ALLOWED_TABLES = [
    'people', 'batting', 'pitching', 'fielding', 'teams',
    'salaries', 'awardsplayers', 'allstarfull',
    'seriespost', 'battingpost', 'pitchingpost'
]


def load_config() -> Dict:
    """Load database configuration from config.yaml at project root"""
    project_root = find_project_root()
    config_path = project_root / 'config' / 'config.yaml'

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found at {config_path}. "
            f"Please copy config/config.template.yaml to config/config.yaml "
            f"and update with your database credentials."
        )

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
        return config['database']


@mcp.lifespan()
@asynccontextmanager
async def lifespan():
    """Manage database connection pool lifecycle"""
    global DB_CONFIG, CONNECTION_POOL

    logger.info("Initializing database connection pool...")

    # Load configuration
    DB_CONFIG = load_config()

    # Create connection pool (min 1, max 10 connections)
    CONNECTION_POOL = pool.SimpleConnectionPool(
        1, 10,
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        dbname=DB_CONFIG['dbname'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )

    logger.info("Database connection pool initialized")

    yield

    # Cleanup on shutdown
    logger.info("Closing database connection pool...")
    if CONNECTION_POOL:
        CONNECTION_POOL.closeall()
    logger.info("Database connection pool closed")


def get_connection():
    """Get a connection from the pool"""
    if CONNECTION_POOL is None:
        raise RuntimeError("Connection pool not initialized")
    return CONNECTION_POOL.getconn()


def return_connection(conn):
    """Return a connection to the pool"""
    if CONNECTION_POOL is not None:
        CONNECTION_POOL.putconn(conn)


def validate_query(query: str) -> tuple[bool, str]:
    """
    Validate a SQL query before execution.

    Checks for:
    - Only SELECT statements (no INSERT/UPDATE/DELETE)
    - No dangerous keywords
    - No multiple statements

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


@mcp.tool()
def execute_query(query: str, params: Optional[List] = None) -> Dict[str, Any]:
    """
    Execute a validated SQL SELECT query and return results.

    This tool allows you to query the Lahman Baseball Database with read-only access.
    All queries are validated to ensure they are SELECT statements only.

    Args:
        query: SQL SELECT query string (use %s for parameters)
        params: Optional list of query parameters for parameterized queries

    Returns:
        Dictionary containing:
        - success: Boolean indicating if query succeeded
        - data: List of row dictionaries with column names as keys
        - columns: List of column names
        - row_count: Number of rows returned
        - query: The executed query (for debugging)

    Example:
        execute_query(
            "SELECT * FROM batting WHERE playerid = %s AND yearid = %s",
            params=['ruthba01', 1927]
        )
    """
    # Validate query first
    is_valid, message = validate_query(query)
    if not is_valid:
        return {
            'success': False,
            'error_type': 'ValidationError',
            'message': message,
            'query': query,
            'data': [],
            'columns': [],
            'row_count': 0
        }

    conn = None
    try:
        conn = get_connection()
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

        # Convert to list of dictionaries
        data = [
            dict(zip(column_names, row))
            for row in results
        ]

        cursor.close()

        return {
            'success': True,
            'data': data,
            'columns': column_names,
            'row_count': len(data),
            'query': query
        }

    except psycopg2.Error as e:
        logger.error(f"Database error: {e}")
        return {
            'success': False,
            'error_type': 'DatabaseError',
            'message': str(e),
            'query': query,
            'data': [],
            'columns': [],
            'row_count': 0
        }
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {
            'success': False,
            'error_type': 'UnexpectedError',
            'message': str(e),
            'query': query,
            'data': [],
            'columns': [],
            'row_count': 0
        }
    finally:
        if conn:
            return_connection(conn)


@mcp.tool()
def get_player_id(first_name: str, last_name: str) -> Dict[str, Any]:
    """
    Look up a player's ID by their first and last name.

    Searches the people table for a player matching the given name.
    Name matching is case-insensitive.

    Args:
        first_name: Player's first name
        last_name: Player's last name

    Returns:
        Dictionary containing:
        - success: Boolean indicating if player was found
        - player_id: Player's ID if found, None otherwise
        - first_name: Provided first name
        - last_name: Provided last name

    Example:
        get_player_id("Babe", "Ruth")
        # Returns: {'success': True, 'player_id': 'ruthba01', ...}
    """
    query = """
        SELECT playerid
        FROM people
        WHERE LOWER(namefirst) = LOWER(%s)
        AND LOWER(namelast) = LOWER(%s)
        LIMIT 1
    """

    result = execute_query(query, params=[first_name, last_name])

    if result['success'] and result['row_count'] > 0:
        return {
            'success': True,
            'player_id': result['data'][0]['playerid'],
            'first_name': first_name,
            'last_name': last_name
        }
    else:
        return {
            'success': False,
            'player_id': None,
            'first_name': first_name,
            'last_name': last_name,
            'message': 'Player not found'
        }


@mcp.tool()
def get_player_info(player_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a player by their ID.

    Retrieves basic biographical information from the people table.

    Args:
        player_id: Player's unique ID (e.g., 'ruthba01')

    Returns:
        Dictionary containing:
        - success: Boolean indicating if player was found
        - player_id: Player's ID
        - first_name: Player's first name
        - last_name: Player's last name
        - birth_year: Year of birth
        - debut: Date of first game
        - final_game: Date of last game

    Example:
        get_player_info("ruthba01")
    """
    query = """
        SELECT playerid, namefirst, namelast, birthyear,
               debut, finalgame
        FROM people
        WHERE playerid = %s
    """

    result = execute_query(query, params=[player_id])

    if result['success'] and result['row_count'] > 0:
        data = result['data'][0]
        return {
            'success': True,
            'player_id': data['playerid'],
            'first_name': data['namefirst'],
            'last_name': data['namelast'],
            'birth_year': data['birthyear'],
            'debut': str(data['debut']) if data['debut'] else None,
            'final_game': str(data['finalgame']) if data['finalgame'] else None
        }
    else:
        return {
            'success': False,
            'player_id': player_id,
            'message': 'Player not found'
        }


@mcp.tool()
def get_team_info(team_id: str, year: int) -> Dict[str, Any]:
    """
    Get team information for a specific year.

    Retrieves team statistics and information from the teams table.

    Args:
        team_id: Team ID (e.g., 'NYA' for Yankees, 'BOS' for Red Sox)
        year: Season year

    Returns:
        Dictionary containing:
        - success: Boolean indicating if team/year was found
        - year: Season year
        - team_id: Team ID
        - team_name: Full team name
        - league: League (AL/NL)
        - wins: Number of wins
        - losses: Number of losses
        - rank: Final standing
        - games: Games played

    Example:
        get_team_info("NYA", 1927)
    """
    query = """
        SELECT yearid, teamid, name, lgid, w, l, rank, g
        FROM teams
        WHERE teamid = %s AND yearid = %s
    """

    result = execute_query(query, params=[team_id, year])

    if result['success'] and result['row_count'] > 0:
        data = result['data'][0]
        return {
            'success': True,
            'year': data['yearid'],
            'team_id': data['teamid'],
            'team_name': data['name'],
            'league': data['lgid'],
            'wins': data['w'],
            'losses': data['l'],
            'rank': data['rank'],
            'games': data['g']
        }
    else:
        return {
            'success': False,
            'team_id': team_id,
            'year': year,
            'message': 'Team/year combination not found'
        }


@mcp.tool()
def get_table_schema(table_name: str) -> Dict[str, Any]:
    """
    Get the schema (column definitions) of a database table.

    Retrieves column names, data types, and nullable status for the specified table.
    Only allowed tables can be queried.

    Args:
        table_name: Name of the table (must be in allowed tables list)

    Returns:
        Dictionary containing:
        - success: Boolean indicating if schema was retrieved
        - table_name: Name of the table
        - columns: List of column definitions with:
            - column_name: Name of the column
            - data_type: SQL data type
            - nullable: Whether NULL values are allowed
        - allowed_tables: List of all allowed table names

    Example:
        get_table_schema("batting")
    """
    if table_name not in ALLOWED_TABLES:
        return {
            'success': False,
            'table_name': table_name,
            'message': f'Table not allowed. Allowed tables: {", ".join(ALLOWED_TABLES)}',
            'allowed_tables': ALLOWED_TABLES,
            'columns': []
        }

    query = """
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = %s
        ORDER BY ordinal_position
    """

    result = execute_query(query, params=[table_name])

    if result['success']:
        columns = [
            {
                'column_name': row['column_name'],
                'data_type': row['data_type'],
                'nullable': row['is_nullable'] == 'YES'
            }
            for row in result['data']
        ]

        return {
            'success': True,
            'table_name': table_name,
            'columns': columns,
            'column_count': len(columns)
        }
    else:
        return {
            'success': False,
            'table_name': table_name,
            'message': 'Failed to retrieve schema',
            'columns': []
        }


@mcp.tool()
def count_rows(table_name: str, where_clause: Optional[str] = None) -> Dict[str, Any]:
    """
    Count rows in a table, optionally with a WHERE clause.

    Args:
        table_name: Name of the table (must be in allowed tables list)
        where_clause: Optional WHERE clause condition (without the 'WHERE' keyword)

    Returns:
        Dictionary containing:
        - success: Boolean indicating if count succeeded
        - table_name: Name of the table
        - row_count: Number of rows matching the criteria
        - where_clause: The WHERE clause used (if any)

    Example:
        count_rows("batting", "yearid = 1927")
        # Returns: {'success': True, 'table_name': 'batting', 'row_count': 156, ...}
    """
    if table_name not in ALLOWED_TABLES:
        return {
            'success': False,
            'table_name': table_name,
            'row_count': 0,
            'message': f'Table not allowed. Allowed tables: {", ".join(ALLOWED_TABLES)}',
            'allowed_tables': ALLOWED_TABLES
        }

    if where_clause:
        query = f"SELECT COUNT(*) as count FROM {table_name} WHERE {where_clause}"
    else:
        query = f"SELECT COUNT(*) as count FROM {table_name}"

    result = execute_query(query)

    if result['success'] and result['row_count'] > 0:
        return {
            'success': True,
            'table_name': table_name,
            'row_count': result['data'][0]['count'],
            'where_clause': where_clause
        }
    else:
        return {
            'success': False,
            'table_name': table_name,
            'row_count': 0,
            'where_clause': where_clause,
            'message': result.get('message', 'Failed to count rows')
        }


@mcp.tool()
def list_allowed_tables() -> Dict[str, Any]:
    """
    Get the list of all allowed database tables.

    Returns a list of table names that can be queried through this MCP server.

    Returns:
        Dictionary containing:
        - success: Always True
        - tables: List of allowed table names
        - table_count: Number of allowed tables
        - description: Brief description of the database
    """
    return {
        'success': True,
        'tables': ALLOWED_TABLES,
        'table_count': len(ALLOWED_TABLES),
        'description': 'Lahman Baseball Database - Historical baseball statistics'
    }


# Add a resource to expose table schemas
@mcp.resource("schema://tables")
def get_all_tables_resource() -> str:
    """Resource listing all available database tables"""
    return f"Available tables in Lahman Baseball Database:\n" + "\n".join(f"- {table}" for table in ALLOWED_TABLES)


# Server entry point
if __name__ == "__main__":
    logger.info("Starting FastMCP Baseball Database Server...")
    mcp.run()
