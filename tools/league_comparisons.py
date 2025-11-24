"""
League Comparison Tools
Phase 3: Custom Tools Development

Tools for calculating league averages and performing era-adjusted comparisons.
Essential for the Historian agent to provide context and fair player comparisons.
"""

import psycopg2
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import yaml


class LeagueAverages:
    """
    Calculate and retrieve league average statistics for era adjustments.
    
    Uses the actual database to compute league-wide averages for any given season,
    which is necessary for calculating era-adjusted stats like OPS+ and ERA+.
    """
    
    def __init__(self, db_config: Optional[Dict] = None):
        """
        Initialize league averages calculator.
        
        Args:
            db_config: Database configuration dictionary. If None, loads from config.yaml
        """
        if db_config is None:
            config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                db_config = config['database']
        
        self.db_config = db_config
    
    def _get_connection(self):
        """Get database connection"""
        return psycopg2.connect(
            host=self.db_config['host'],
            port=self.db_config['port'],
            dbname=self.db_config['dbname'],
            user=self.db_config['user'],
            password=self.db_config['password']
        )
    
    def get_league_batting_average(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league batting average for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            League batting average
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if league:
                query = """
                    SELECT SUM(h)::FLOAT / NULLIF(SUM(ab), 0) as league_ba
                    FROM batting
                    WHERE yearid = %s AND lgid = %s
                """
                cursor.execute(query, (year, league))
            else:
                query = """
                    SELECT SUM(h)::FLOAT / NULLIF(SUM(ab), 0) as league_ba
                    FROM batting
                    WHERE yearid = %s
                """
                cursor.execute(query, (year,))
            
            result = cursor.fetchone()
            return round(result[0], 3) if result and result[0] else 0.0
        
        finally:
            cursor.close()
            conn.close()
    
    def get_league_obp(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league on-base percentage for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            League OBP
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if league:
                query = """
                    SELECT 
                        (SUM(h) + SUM(bb) + SUM(hbp))::FLOAT / 
                        NULLIF(SUM(ab) + SUM(bb) + SUM(hbp) + SUM(sf), 0) as league_obp
                    FROM batting
                    WHERE yearid = %s AND lgid = %s
                """
                cursor.execute(query, (year, league))
            else:
                query = """
                    SELECT 
                        (SUM(h) + SUM(bb) + SUM(hbp))::FLOAT / 
                        NULLIF(SUM(ab) + SUM(bb) + SUM(hbp) + SUM(sf), 0) as league_obp
                    FROM batting
                    WHERE yearid = %s
                """
                cursor.execute(query, (year,))
            
            result = cursor.fetchone()
            return round(result[0], 3) if result and result[0] else 0.0
        
        finally:
            cursor.close()
            conn.close()
    
    def get_league_slg(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league slugging percentage for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            League SLG
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if league:
                query = """
                    SELECT 
                        (SUM(h) - SUM("2B") - SUM("3B") - SUM(hr) + 
                         2*SUM("2B") + 3*SUM("3B") + 4*SUM(hr))::FLOAT / 
                        NULLIF(SUM(ab), 0) as league_slg
                    FROM batting
                    WHERE yearid = %s AND lgid = %s
                """
                cursor.execute(query, (year, league))
            else:
                query = """
                    SELECT 
                        (SUM(h) - SUM("2B") - SUM("3B") - SUM(hr) + 
                         2*SUM("2B") + 3*SUM("3B") + 4*SUM(hr))::FLOAT / 
                        NULLIF(SUM(ab), 0) as league_slg
                    FROM batting
                    WHERE yearid = %s
                """
                cursor.execute(query, (year,))
            
            result = cursor.fetchone()
            return round(result[0], 3) if result and result[0] else 0.0
        
        finally:
            cursor.close()
            conn.close()
    
    def get_league_ops(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league OPS for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            League OPS
        """
        obp = self.get_league_obp(year, league)
        slg = self.get_league_slg(year, league)
        return round(obp + slg, 3)
    
    def get_league_era(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league ERA for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            League ERA
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if league:
                query = """
                    SELECT (SUM(er) * 27.0)::FLOAT / NULLIF(SUM(ipouts), 0) as league_era
                    FROM pitching
                    WHERE yearid = %s AND lgid = %s
                """
                cursor.execute(query, (year, league))
            else:
                query = """
                    SELECT (SUM(er) * 27.0)::FLOAT / NULLIF(SUM(ipouts), 0) as league_era
                    FROM pitching
                    WHERE yearid = %s
                """
                cursor.execute(query, (year,))
            
            result = cursor.fetchone()
            return round(result[0], 2) if result and result[0] else 0.0
        
        finally:
            cursor.close()
            conn.close()
    
    def get_league_whip(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league WHIP for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            League WHIP
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if league:
                query = """
                    SELECT (SUM(bb) + SUM(h))::FLOAT * 3 / NULLIF(SUM(ipouts), 0) as league_whip
                    FROM pitching
                    WHERE yearid = %s AND lgid = %s
                """
                cursor.execute(query, (year, league))
            else:
                query = """
                    SELECT (SUM(bb) + SUM(h))::FLOAT * 3 / NULLIF(SUM(ipouts), 0) as league_whip
                    FROM pitching
                    WHERE yearid = %s
                """
                cursor.execute(query, (year,))
            
            result = cursor.fetchone()
            return round(result[0], 2) if result and result[0] else 0.0
        
        finally:
            cursor.close()
            conn.close()
    
    def get_league_home_runs_per_game(self, year: int, league: Optional[str] = None) -> float:
        """
        Get league home runs per game for a specific year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            Home runs per game
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if league:
                query = """
                    SELECT SUM(hr)::FLOAT / NULLIF(SUM(g), 0) as hr_per_game
                    FROM batting
                    WHERE yearid = %s AND lgid = %s
                """
                cursor.execute(query, (year, league))
            else:
                query = """
                    SELECT SUM(hr)::FLOAT / NULLIF(SUM(g), 0) as hr_per_game
                    FROM batting
                    WHERE yearid = %s
                """
                cursor.execute(query, (year,))
            
            result = cursor.fetchone()
            return round(result[0], 2) if result and result[0] else 0.0
        
        finally:
            cursor.close()
            conn.close()
    
    def get_comprehensive_league_stats(self, year: int, league: Optional[str] = None) -> Dict:
        """
        Get comprehensive league statistics for a year.
        
        Args:
            year: Season year
            league: 'AL', 'NL', or None for both leagues
            
        Returns:
            Dictionary of league statistics
        """
        return {
            'year': year,
            'league': league if league else 'MLB',
            'batting': {
                'avg': self.get_league_batting_average(year, league),
                'obp': self.get_league_obp(year, league),
                'slg': self.get_league_slg(year, league),
                'ops': self.get_league_ops(year, league),
                'hr_per_game': self.get_league_home_runs_per_game(year, league)
            },
            'pitching': {
                'era': self.get_league_era(year, league),
                'whip': self.get_league_whip(year, league)
            }
        }


class EraAdjuster:
    """
    Tools for calculating era-adjusted statistics.
    
    Combines league averages with player stats to calculate normalized metrics
    like OPS+ and ERA+ that account for different scoring environments.
    """
    
    def __init__(self, db_config: Optional[Dict] = None):
        """
        Initialize era adjuster.
        
        Args:
            db_config: Database configuration dictionary
        """
        self.league_stats = LeagueAverages(db_config)
    
    def calculate_ops_plus(
        self,
        player_ops: float,
        year: int,
        league: Optional[str] = None,
        park_factor: float = 1.0
    ) -> int:
        """
        Calculate OPS+ (era-adjusted OPS).
        
        Args:
            player_ops: Player's OPS
            year: Season year
            league: Player's league
            park_factor: Park factor adjustment (default 1.0)
            
        Returns:
            OPS+ value
        """
        league_ops = self.league_stats.get_league_ops(year, league)
        
        if league_ops == 0:
            return 0
        
        ops_plus = 100 * (player_ops / league_ops) / park_factor
        return round(ops_plus)
    
    def calculate_era_plus(
        self,
        pitcher_era: float,
        year: int,
        league: Optional[str] = None,
        park_factor: float = 1.0
    ) -> int:
        """
        Calculate ERA+ (era-adjusted ERA).
        
        Args:
            pitcher_era: Pitcher's ERA
            year: Season year
            league: Pitcher's league
            park_factor: Park factor adjustment (default 1.0)
            
        Returns:
            ERA+ value
        """
        league_era = self.league_stats.get_league_era(year, league)
        
        if pitcher_era == 0:
            return 0
        
        era_plus = 100 * (league_era / pitcher_era) * park_factor
        return round(era_plus)
    
    def compare_across_eras(
        self,
        player1_stat: float,
        year1: int,
        player2_stat: float,
        year2: int,
        stat_type: str = 'ops',
        league1: Optional[str] = None,
        league2: Optional[str] = None
    ) -> Dict:
        """
        Compare player statistics across different eras.
        
        Args:
            player1_stat: First player's raw statistic
            year1: First player's year
            player2_stat: Second player's raw statistic
            year2: Second player's year
            stat_type: Type of stat ('ops' or 'era')
            league1: First player's league
            league2: Second player's league
            
        Returns:
            Dictionary with comparison data
        """
        if stat_type.lower() == 'ops':
            league1_avg = self.league_stats.get_league_ops(year1, league1)
            league2_avg = self.league_stats.get_league_ops(year2, league2)
            
            player1_plus = self.calculate_ops_plus(player1_stat, year1, league1)
            player2_plus = self.calculate_ops_plus(player2_stat, year2, league2)
            
            stat_name = 'OPS'
            plus_name = 'OPS+'
            
        elif stat_type.lower() == 'era':
            league1_avg = self.league_stats.get_league_era(year1, league1)
            league2_avg = self.league_stats.get_league_era(year2, league2)
            
            player1_plus = self.calculate_era_plus(player1_stat, year1, league1)
            player2_plus = self.calculate_era_plus(player2_stat, year2, league2)
            
            stat_name = 'ERA'
            plus_name = 'ERA+'
        else:
            raise ValueError(f"Unknown stat type: {stat_type}")
        
        return {
            'player1': {
                'year': year1,
                'raw_stat': player1_stat,
                'league_avg': league1_avg,
                'adjusted_stat': player1_plus
            },
            'player2': {
                'year': year2,
                'raw_stat': player2_stat,
                'league_avg': league2_avg,
                'adjusted_stat': player2_plus
            },
            'stat_type': stat_name,
            'adjusted_stat_type': plus_name,
            'comparison': {
                'raw_difference': round(abs(player1_stat - player2_stat), 3),
                'adjusted_difference': abs(player1_plus - player2_plus),
                'better_raw': 'player1' if player1_stat > player2_stat else 'player2',
                'better_adjusted': 'player1' if player1_plus > player2_plus else 'player2',
                'note': f"{plus_name} accounts for different league contexts"
            }
        }
