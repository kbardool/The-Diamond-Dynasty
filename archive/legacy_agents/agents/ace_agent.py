"""
Ace Agent
Phase 4: Sub-Agent Implementation

Specialist in pitching statistics.
Analyzes pitcher performance, pitching metrics, and pitcher awards.
"""

import time
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

# Google ADK imports
import google.generativeai as genai

# Phase 3 tools
from tools import (
    PitchingMetrics,
    MCPDatabaseTools,
    MetricsCalculator
)

# Phase 2 Schema RAG
from schema_rag.schema_vectorstore import SchemaQueryInterface

# Base agent
from agents.base_agent import BaseAgent


class AceAgent(BaseAgent):
    """
    The Ace - Pitching Specialist
    
    Responsibilities:
    - Pitching statistics and trends
    - Pitcher performance analysis
    - Pitcher salaries
    - Pitching awards and achievements
    
    Allowed Tables:
    - people, pitching, pitchingpost
    - salaries, awardsplayers
    """
    
    # Define allowed tables
    ALLOWED_TABLES = [
        'people',
        'pitching',
        'pitchingpost',
        'salaries',
        'awardsplayers'
    ]
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Ace Agent.
        
        Args:
            config: Optional configuration dictionary
        """
        super().__init__(agent_name="Ace", allowed_tables=self.ALLOWED_TABLES)
        
        # Load configuration
        self.config = config or self._load_config()
        
        # Initialize tools
        self.pitching_metrics = PitchingMetrics()
        self.calculator = MetricsCalculator()
        self.db = MCPDatabaseTools()
        
        # Initialize Schema RAG
        schema_rag_path = Path(__file__).parent.parent / 'schema_rag' / 'schema_data' / 'faiss_index'
        self.schema = SchemaQueryInterface(schema_rag_path)
        
        # Initialize Gemini model
        self._initialize_model()
        
        self.logger.info("Ace Agent initialized successfully")
    
    def _load_config(self) -> Dict:
        """Load configuration from config.yaml"""
        import yaml
        config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _initialize_model(self):
        """Initialize Gemini 2.0 Flash model"""
        # Get API key from environment (loaded by agents/__init__.py)
        api_key = os.getenv('GOOGLE_API_KEY')
        
        # Configure genai
        genai.configure(api_key=api_key)
        
        # Initialize model
        model_config = self.config.get('llm', {})
        self.model = genai.GenerativeModel(
            model_name=model_config.get('model_name', 'gemini-2.0-flash-exp'),
            generation_config={
                'temperature': model_config.get('temperature', 0.1),
                'max_output_tokens': model_config.get('max_tokens', 8192),
            }
        )
        
        self.logger.info(f"Initialized model: {model_config.get('model_name')}")
    
    def execute(self, query: str) -> Dict[str, Any]:
        """
        Execute a pitching query.
        
        Args:
            query: Natural language question about pitching
            
        Returns:
            Structured response with findings
        """
        start_time = time.time()
        self._log_query(query)
        
        try:
            # Step 1: Analyze query and get relevant schema
            schema_context = self._get_schema_context(query)
            
            # Step 2: Generate SQL query
            sql_query = self._generate_sql(query, schema_context)
            
            if not sql_query:
                return self._create_error_response(
                    "Failed to generate SQL query",
                    "QueryGenerationError"
                )
            
            # Step 3: Validate table access
            tables_used = self._extract_tables_from_sql(sql_query)
            if not self._validate_table_access(tables_used):
                return self._create_error_response(
                    f"Attempted to access unauthorized tables: {tables_used}",
                    "TableAccessError"
                )
            
            # Step 4: Execute query
            self._log_sql(sql_query)
            result = self.db.safe_execute(sql_query)
            
            # Check for errors
            if isinstance(result, dict) and result.get('error'):
                return self._create_error_response(
                    result.get('message', 'SQL execution failed'),
                    result.get('error_type', 'SQLError')
                )
            
            # Check for empty results
            if not result or len(result) == 0:
                return self._create_empty_result_response(query)
            
            self._log_result(len(result))
            
            # Step 5: Calculate pitching metrics if applicable
            findings = self._analyze_results(result, query)
            
            # Step 6: Generate summary
            summary = self._generate_summary(findings, query)
            
            # Step 7: Track metadata
            tokens_used = self._estimate_tokens(query + sql_query + str(result))
            metadata = self._track_execution(start_time, tokens_used)
            metadata['tables_accessed'] = tables_used
            metadata['queries_executed'] = 1
            metadata['rows_returned'] = len(result)
            
            # Step 8: Create response
            return self._create_success_response(
                executive_summary=summary,
                key_findings=findings,
                supporting_evidence={
                    'sql_query': sql_query,
                    'raw_data': result[:10] if len(result) > 10 else result,
                    'total_rows': len(result)
                },
                metadata=metadata
            )
        
        except Exception as e:
            self._log_error(e)
            return self._create_error_response(
                str(e),
                type(e).__name__
            )
    
    def _get_schema_context(self, query: str) -> Dict[str, Any]:
        """Get relevant schema information for the query"""
        schema_results = self.schema.get_table_info(query, top_k=3)
        similar_queries = self.schema.find_similar_queries(query, top_k=2)
        
        return {
            'relevant_tables': schema_results,
            'similar_queries': similar_queries,
            'tips': self.schema.get_tips()[:3]
        }
    
    def _generate_sql(self, query: str, schema_context: Dict) -> str:
        """Generate SQL query using Gemini with schema context"""
        prompt = self._build_sql_prompt(query, schema_context)
        response = self.model.generate_content(prompt)
        sql = self._extract_sql(response.text)
        return sql
    
    def _build_sql_prompt(self, query: str, schema_context: Dict) -> str:
        """Build prompt for SQL generation"""
        prompt = f"""You are a SQL expert for baseball pitching statistics. Generate a PostgreSQL query to answer this question.

QUESTION: {query}

ALLOWED TABLES (you can ONLY use these):
{', '.join(self.ALLOWED_TABLES)}

RELEVANT SCHEMA:
"""
        
        for result in schema_context['relevant_tables']:
            doc = result['document']
            if 'table' in doc and doc['table'] in self.ALLOWED_TABLES:
                prompt += f"\n{doc['content'][:500]}\n"
        
        if schema_context['similar_queries']:
            prompt += "\nEXAMPLE QUERIES:\n"
            for result in schema_context['similar_queries']:
                if result['metadata'].get('type') == 'sample_query':
                    prompt += f"- {result['metadata'].get('query', '')}\n"
        
        prompt += "\nIMPORTANT TIPS:\n"
        for tip in schema_context['tips']:
            prompt += f"- {tip}\n"
        
        prompt += """
REQUIREMENTS:
1. Use ONLY the allowed tables listed above
2. Return a single, valid PostgreSQL SELECT query
3. For pitching stats, remember ipouts is innings * 3 (stored as outs)
4. Include proper column names in SELECT
5. Use appropriate JOINs when needed
6. Add reasonable LIMIT if query might return many rows

PITCHING-SPECIFIC NOTES:
- ipouts column stores outs recorded (innings * 3)
- To convert to innings: ipouts/3
- ERA is already calculated in the era column
- Common pitching columns: w, l, g, gs, cg, sho, sv, ipouts, h, er, hr, bb, so

Return ONLY the SQL query, nothing else.
"""
        
        return prompt
    
    def _extract_sql(self, response_text: str) -> str:
        """Extract SQL query from model response"""
        sql = response_text.strip()
        
        if '```sql' in sql:
            sql = sql.split('```sql')[1].split('```')[0].strip()
        elif '```' in sql:
            sql = sql.split('```')[1].split('```')[0].strip()
        
        return sql
    
    def _extract_tables_from_sql(self, sql: str) -> List[str]:
        """Extract table names from SQL query"""
        sql_lower = sql.lower()
        tables = []
        
        for table in self.ALLOWED_TABLES:
            if f' {table} ' in sql_lower or f' {table},' in sql_lower or sql_lower.endswith(table):
                tables.append(table)
        
        return tables
    
    def _analyze_results(self, results: List, query: str) -> Dict[str, Any]:
        """Analyze query results and calculate pitching metrics"""
        findings = {
            'record_count': len(results),
            'data': []
        }
        
        for i, row in enumerate(results[:10]):
            if isinstance(row, tuple):
                findings['data'].append({
                    f'column_{j}': value for j, value in enumerate(row)
                })
            else:
                findings['data'].append(row)
        
        findings['metrics_calculated'] = []
        
        return findings
    
    def _generate_summary(self, findings: Dict, query: str) -> str:
        """Generate executive summary of findings"""
        record_count = findings.get('record_count', 0)
        
        if record_count == 0:
            return "No pitching data found matching the query criteria."
        elif record_count == 1:
            return f"Found 1 pitching record matching your query."
        else:
            return f"Found {record_count} pitching records. The data includes relevant statistics for the requested pitchers and time periods."
