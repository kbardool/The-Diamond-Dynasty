"""
Historian Agent
Phase 4: Sub-Agent Implementation

Specialist in era context, advanced analytics, and cross-era comparisons.
Provides historical context and era-adjusted statistics.
"""

import time
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

# Google ADK imports
import google.generativeai as genai

# Phase 3 tools
from tools import (
    EraDefinitions,
    LeagueAverages,
    EraAdjuster,
    OffensiveMetrics,
    PitchingMetrics,
    MCPDatabaseTools,
    MetricsCalculator
)

# Phase 2 Schema RAG
from schema_rag.schema_vectorstore import SchemaQueryInterface

# Base agent
from agents.base_agent import BaseAgent


class HistorianAgent(BaseAgent):
    """
    The Historian - Context and Analytics Specialist
    
    Responsibilities:
    - Era adjustments and context
    - League average comparisons
    - Advanced metrics (OPS+, ERA+, WHIP)
    - Cross-era player comparisons
    - Postseason context
    - All-Star selections
    
    Allowed Tables:
    - people, teams, batting, pitching
    - seriespost, battingpost, pitchingpost
    - awardsplayers, allstarfull
    """
    
    # Define allowed tables (broader access)
    ALLOWED_TABLES = [
        'people',
        'teams',
        'batting',
        'pitching',
        'seriespost',
        'battingpost',
        'pitchingpost',
        'awardsplayers',
        'allstarfull'
    ]
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Historian Agent.
        
        Args:
            config: Optional configuration dictionary
        """
        super().__init__(agent_name="Historian", allowed_tables=self.ALLOWED_TABLES)
        
        # Load configuration
        self.config = config or self._load_config()
        
        # Initialize era tools
        self.era_definitions = EraDefinitions()
        self.league_averages = LeagueAverages()
        self.era_adjuster = EraAdjuster()
        
        # Initialize all metrics tools
        self.offensive_metrics = OffensiveMetrics()
        self.pitching_metrics = PitchingMetrics()
        self.calculator = MetricsCalculator()
        self.db = MCPDatabaseTools()
        
        # Initialize Schema RAG
        schema_rag_path = Path(__file__).parent.parent / 'schema_rag' / 'schema_data' / 'faiss_index'
        self.schema = SchemaQueryInterface(schema_rag_path)
        
        # Initialize Gemini model
        self._initialize_model()
        
        self.logger.info("Historian Agent initialized successfully")
    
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
        Execute a historical context/analytics query.
        
        Args:
            query: Natural language question about era context or comparisons
            
        Returns:
            Structured response with findings
        """
        start_time = time.time()
        self._log_query(query)
        
        try:
            # Step 1: Determine if this is an era comparison query
            needs_era_context = self._needs_era_context(query)
            
            # Step 2: Get schema context
            schema_context = self._get_schema_context(query)
            
            # Step 3: Generate SQL query
            sql_query = self._generate_sql(query, schema_context, needs_era_context)
            
            if not sql_query:
                return self._create_error_response(
                    "Failed to generate SQL query",
                    "QueryGenerationError"
                )
            
            # Step 4: Validate table access
            tables_used = self._extract_tables_from_sql(sql_query)
            if not self._validate_table_access(tables_used):
                return self._create_error_response(
                    f"Attempted to access unauthorized tables: {tables_used}",
                    "TableAccessError"
                )
            
            # Step 5: Execute query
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
            
            # Step 6: Analyze with era context if needed
            if needs_era_context:
                findings = self._analyze_with_era_context(result, query)
            else:
                findings = self._analyze_results(result, query)
            
            # Step 7: Generate summary
            summary = self._generate_summary(findings, query)
            
            # Step 8: Track metadata
            tokens_used = self._estimate_tokens(query + sql_query + str(result))
            metadata = self._track_execution(start_time, tokens_used)
            metadata['tables_accessed'] = tables_used
            metadata['queries_executed'] = 1
            metadata['rows_returned'] = len(result)
            metadata['era_context_applied'] = needs_era_context
            
            # Step 9: Create response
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
    
    def _needs_era_context(self, query: str) -> bool:
        """Determine if query needs era context/adjustments"""
        era_keywords = [
            'era', 'compare', 'vs', 'versus', 'better', 'across',
            'adjusted', 'context', 'league average', 'ops+', 'era+',
            'relative', 'normalized'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in era_keywords)
    
    def _get_schema_context(self, query: str) -> Dict[str, Any]:
        """Get relevant schema information"""
        schema_results = self.schema.get_table_info(query, top_k=3)
        similar_queries = self.schema.find_similar_queries(query, top_k=2)
        
        return {
            'relevant_tables': schema_results,
            'similar_queries': similar_queries,
            'tips': self.schema.get_tips()[:3]
        }
    
    def _generate_sql(self, query: str, schema_context: Dict, needs_era_context: bool) -> str:
        """Generate SQL query with optional era context"""
        prompt = self._build_sql_prompt(query, schema_context, needs_era_context)
        response = self.model.generate_content(prompt)
        sql = self._extract_sql(response.text)
        return sql
    
    def _build_sql_prompt(self, query: str, schema_context: Dict, needs_era_context: bool) -> str:
        """Build prompt for SQL generation"""
        prompt = f"""You are a SQL expert for baseball historical analysis. Generate a PostgreSQL query to answer this question.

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
        
        if needs_era_context:
            prompt += """
ERA CONTEXT NOTES:
- Make sure to include yearid in SELECT for era analysis
- Include lgid (league) if available for league-specific context
- For comparisons, get data for all years being compared
"""
        
        prompt += """
REQUIREMENTS:
1. Use ONLY the allowed tables listed above
2. Return a single, valid PostgreSQL SELECT query
3. Include yearid for historical context
4. Use proper column names (check schema)
5. Use appropriate JOINs when needed
6. Add reasonable LIMIT if query might return many rows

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
    
    def _analyze_with_era_context(self, results: List, query: str) -> Dict[str, Any]:
        """Analyze results with era context and adjustments"""
        findings = {
            'record_count': len(results),
            'data': [],
            'era_context': {}
        }
        
        # Simplified analysis - in practice, this would be more sophisticated
        for i, row in enumerate(results[:10]):
            if isinstance(row, tuple):
                row_data = {f'column_{j}': value for j, value in enumerate(row)}
                findings['data'].append(row_data)
                
                # Try to add era context if year is present
                # This is simplified - would need proper column detection
                if len(row) > 1 and isinstance(row[1], int) and 1871 <= row[1] <= 2024:
                    year = row[1]
                    era = self.era_definitions.get_era(year)
                    if era:
                        findings['era_context'][f'row_{i}'] = {
                            'year': year,
                            'era': era.name,
                            'era_description': era.description
                        }
            else:
                findings['data'].append(row)
        
        findings['metrics_calculated'] = ['era_context_added']
        
        return findings
    
    def _analyze_results(self, results: List, query: str) -> Dict[str, Any]:
        """Standard result analysis"""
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
        """Generate executive summary with era context"""
        record_count = findings.get('record_count', 0)
        has_era_context = bool(findings.get('era_context'))
        
        if record_count == 0:
            return "No historical data found matching the query criteria."
        elif record_count == 1:
            if has_era_context:
                return f"Found 1 record with era context applied for historical comparison."
            return f"Found 1 historical record matching your query."
        else:
            if has_era_context:
                return f"Found {record_count} records with era context. The analysis includes historical periods and league contexts for fair comparison."
            return f"Found {record_count} historical records. The data spans multiple seasons and provides comprehensive historical context."
