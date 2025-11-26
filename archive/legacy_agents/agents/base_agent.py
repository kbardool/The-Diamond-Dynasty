"""
Base Agent Utilities
Phase 4: Sub-Agent Implementation

Common functionality and base class for all baseball agents.
Provides structure, error handling, and response formatting.
"""

import time
import logging
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
from pathlib import Path


class BaseAgent(ABC):
    """
    Base class for all baseball agents.
    
    Provides common functionality:
    - Structured response formatting
    - Error handling
    - Token tracking
    - Execution timing
    - Logging
    """
    
    def __init__(self, agent_name: str, allowed_tables: List[str]):
        """
        Initialize base agent.
        
        Args:
            agent_name: Name of the agent (e.g., "Scout", "Ace")
            allowed_tables: List of tables this agent can access
        """
        self.agent_name = agent_name
        self.allowed_tables = allowed_tables
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Set up agent-specific logger"""
        logger = logging.getLogger(f"Agent.{self.agent_name}")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f'[%(asctime)s] {self.agent_name} - %(levelname)s - %(message)s',
                datefmt='%H:%M:%S'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    @abstractmethod
    def execute(self, query: str) -> Dict[str, Any]:
        """
        Main execution method - must be implemented by each agent.
        
        Args:
            query: Natural language query
            
        Returns:
            Structured response dictionary
        """
        pass
    
    def _validate_table_access(self, tables_used: List[str]) -> bool:
        """
        Validate that agent only accesses allowed tables.
        
        Args:
            tables_used: List of tables the agent wants to access
            
        Returns:
            True if all tables allowed, False otherwise
        """
        for table in tables_used:
            if table not in self.allowed_tables:
                self.logger.warning(
                    f"Attempted to access unauthorized table: {table}"
                )
                return False
        return True
    
    def _create_success_response(
        self,
        executive_summary: str,
        key_findings: Dict[str, Any],
        supporting_evidence: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a standardized success response.
        
        Args:
            executive_summary: 2-3 sentence summary
            key_findings: Structured findings data
            supporting_evidence: SQL queries, raw data
            metadata: Execution metadata
            
        Returns:
            Structured response dictionary
        """
        return {
            "status": "success",
            "agent": self.agent_name,
            "executive_summary": executive_summary,
            "key_findings": key_findings,
            "supporting_evidence": supporting_evidence,
            "metadata": metadata
        }
    
    def _create_error_response(
        self,
        error_message: str,
        error_type: str = "UnknownError",
        partial_data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Create a standardized error response.
        
        Args:
            error_message: Description of the error
            error_type: Type of error (SQLError, TimeoutError, etc.)
            partial_data: Any partial results obtained before error
            
        Returns:
            Structured error response
        """
        response = {
            "status": "error",
            "agent": self.agent_name,
            "error_type": error_type,
            "error_message": error_message,
            "executive_summary": f"I encountered an error: {error_message}",
            "key_findings": {},
            "supporting_evidence": {},
            "metadata": {
                "error": True
            }
        }
        
        if partial_data:
            response["partial_data"] = partial_data
            response["status"] = "partial"
        
        return response
    
    def _create_empty_result_response(self, query: str) -> Dict[str, Any]:
        """
        Create response for when no data is found.
        
        Args:
            query: Original query
            
        Returns:
            Structured response indicating no data found
        """
        return {
            "status": "success",
            "agent": self.agent_name,
            "executive_summary": "I have failed to find data that would answer your question",
            "key_findings": {
                "data_found": False,
                "query": query
            },
            "supporting_evidence": {
                "note": "The query executed successfully but returned no results"
            },
            "metadata": {
                "empty_result": True
            }
        }
    
    def _track_execution(self, start_time: float, tokens_used: int = 0) -> Dict[str, Any]:
        """
        Track execution metadata.
        
        Args:
            start_time: Start time from time.time()
            tokens_used: Estimated tokens used
            
        Returns:
            Metadata dictionary
        """
        execution_time = time.time() - start_time
        
        return {
            "execution_time_seconds": round(execution_time, 3),
            "tokens_used": tokens_used,
            "agent": self.agent_name,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def _estimate_tokens(self, text: str) -> int:
        """
        Rough token estimation (4 chars ≈ 1 token).
        
        Args:
            text: Text to estimate
            
        Returns:
            Estimated token count
        """
        return len(text) // 4
    
    def _log_query(self, query: str):
        """Log the incoming query"""
        self.logger.info(f"Received query: {query[:100]}...")
    
    def _log_sql(self, sql: str):
        """Log SQL query execution"""
        self.logger.debug(f"Executing SQL: {sql[:200]}...")
    
    def _log_result(self, row_count: int):
        """Log query result"""
        self.logger.info(f"Query returned {row_count} rows")
    
    def _log_error(self, error: Exception):
        """Log error with details"""
        self.logger.error(f"Error: {type(error).__name__} - {str(error)}")


class AgentResponse:
    """
    Utility class for working with agent responses.
    Provides helper methods for response validation and formatting.
    """
    
    @staticmethod
    def is_successful(response: Dict[str, Any]) -> bool:
        """Check if response indicates success"""
        return response.get("status") == "success"
    
    @staticmethod
    def is_error(response: Dict[str, Any]) -> bool:
        """Check if response indicates error"""
        return response.get("status") == "error"
    
    @staticmethod
    def is_partial(response: Dict[str, Any]) -> bool:
        """Check if response has partial results"""
        return response.get("status") == "partial"
    
    @staticmethod
    def get_summary(response: Dict[str, Any]) -> str:
        """Extract executive summary from response"""
        return response.get("executive_summary", "No summary available")
    
    @staticmethod
    def get_findings(response: Dict[str, Any]) -> Dict:
        """Extract key findings from response"""
        return response.get("key_findings", {})
    
    @staticmethod
    def get_metadata(response: Dict[str, Any]) -> Dict:
        """Extract metadata from response"""
        return response.get("metadata", {})
