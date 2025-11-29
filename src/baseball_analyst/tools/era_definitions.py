"""
Era Definitions Tool
Phase 3: Custom Tools Development

Provides historical context and era-specific information for baseball analysis.
Helps agents understand different periods of baseball history and their characteristics.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class BaseballEra:
    """Represents a specific era in baseball history"""
    name: str
    start_year: int
    end_year: int
    description: str
    characteristics: List[str]
    notable_events: List[str]
    typical_stats: Dict[str, str]


class EraDefinitions:
    """
    Baseball era definitions and utilities.
    
    Provides context about different periods in baseball history,
    which is essential for the Historian agent to make era-adjusted
    comparisons.
    """
    
    # Era definitions from config.yaml
    ERAS = {
        'deadball': BaseballEra(
            name='Dead Ball Era',
            start_year=1900,
            end_year=1919,
            description='Low-scoring era dominated by pitching and defense',
            characteristics=[
                'Heavy, soft baseballs that didn\'t travel far',
                'Spitballs and other trick pitches were legal',
                'Small ballparks with deep outfields',
                'Strategic, low-scoring games',
                'Dominant pitching performances'
            ],
            notable_events=[
                '1903: First World Series',
                '1908: Last Cubs World Series (until 2016)',
                '1919: Black Sox Scandal'
            ],
            typical_stats={
                'batting_average': '.250-.270',
                'era': '2.50-3.00',
                'home_runs_per_season': '5-10 per team',
                'runs_per_game': '3-4'
            }
        ),
        
        'live_ball': BaseballEra(
            name='Live Ball Era',
            start_year=1920,
            end_year=1945,
            description='Revolution in offense led by Babe Ruth and the home run',
            characteristics=[
                'Introduction of livelier baseball',
                'Banning of spitball and trick pitches',
                'Rise of power hitting',
                'Babe Ruth revolutionizes the game',
                'More offensive-oriented strategy'
            ],
            notable_events=[
                '1920: Spitball banned',
                '1927: Babe Ruth hits 60 home runs',
                '1930s: Great Depression era',
                '1939-1945: WWII affects rosters'
            ],
            typical_stats={
                'batting_average': '.270-.295',
                'era': '3.80-4.50',
                'home_runs_per_season': '40-60 for power hitters',
                'runs_per_game': '4.5-5.5'
            }
        ),
        
        'integration': BaseballEra(
            name='Integration Era',
            start_year=1947,
            end_year=1960,
            description='Breaking of the color barrier and integration of baseball',
            characteristics=[
                'Jackie Robinson breaks color barrier',
                'Integration of African American players',
                'Increased competition and talent pool',
                'Dominance of Yankees and Dodgers',
                'Rise of National League'
            ],
            notable_events=[
                '1947: Jackie Robinson debuts',
                '1951: Giants\' "Shot Heard \'Round the World"',
                '1954: Indians win 111 games',
                '1956: Don Larsen perfect game in World Series',
                '1958: Dodgers and Giants move west'
            ],
            typical_stats={
                'batting_average': '.255-.270',
                'era': '3.80-4.20',
                'home_runs_per_season': '30-40 for leaders',
                'runs_per_game': '4.2-4.8'
            }
        ),
        
        'expansion': BaseballEra(
            name='Expansion Era',
            start_year=1961,
            end_year=1976,
            description='League expansion and rise of power pitching',
            characteristics=[
                'Expansion to 24 teams',
                'Larger strike zone (1963-1968)',
                'Pitching dominated (1968 "Year of the Pitcher")',
                '162-game season becomes standard',
                'Lowering of pitcher\'s mound in 1969'
            ],
            notable_events=[
                '1961: Roger Maris hits 61 home runs',
                '1962: Dodger Stadium opens',
                '1965-1966: Sandy Koufax dominance',
                '1968: Bob Gibson 1.12 ERA',
                '1969: Divisional play introduced'
            ],
            typical_stats={
                'batting_average': '.240-.255',
                'era': '3.00-3.50 (1968), 3.80-4.00 (post-1969)',
                'home_runs_per_season': '40-50 for leaders',
                'runs_per_game': '3.8-4.3'
            }
        ),
        
        'free_agency': BaseballEra(
            name='Free Agency Era',
            start_year=1977,
            end_year=1993,
            description='Player movement and economic transformation',
            characteristics=[
                'Free agency begins (1976)',
                'Dramatic increase in player salaries',
                'More player movement between teams',
                'Rise of artificial turf stadiums',
                'Cocaine scandals in mid-1980s'
            ],
            notable_events=[
                '1977-78: Yankees dynasty',
                '1981: Strike-shortened season',
                '1985: Pete Rose breaks hit record',
                '1986: Mets World Series',
                '1989: Earthquake World Series'
            ],
            typical_stats={
                'batting_average': '.255-.265',
                'era': '3.80-4.20',
                'home_runs_per_season': '35-45 for leaders',
                'runs_per_game': '4.2-4.6'
            }
        ),
        
        'steroid': BaseballEra(
            name='Steroid Era',
            start_year=1994,
            end_year=2005,
            description='Offensive explosion and performance-enhancing drugs',
            characteristics=[
                'Historic home run numbers',
                'Performance-enhancing drug use',
                'Smaller ballparks',
                'Offensive statistics inflation',
                'Record-breaking individual seasons'
            ],
            notable_events=[
                '1994: Strike cancels World Series',
                '1998: McGwire-Sosa home run chase',
                '2001: Barry Bonds 73 home runs',
                '2004: Red Sox break curse',
                '2005: Steroid hearings in Congress'
            ],
            typical_stats={
                'batting_average': '.265-.275',
                'era': '4.40-4.80',
                'home_runs_per_season': '50+ for leaders',
                'runs_per_game': '4.8-5.2'
            }
        ),
        
        'modern': BaseballEra(
            name='Modern Era',
            start_year=2006,
            end_year=2024,
            description='Analytics revolution and defensive shifts',
            characteristics=[
                'Advanced analytics and sabermetrics',
                'Defensive shifts widespread',
                'Three true outcomes (HR, K, BB)',
                'Increased strikeouts',
                'Launch angle revolution',
                'Replay review introduced'
            ],
            notable_events=[
                '2016: Cubs win World Series',
                '2017: Astros cheating scandal',
                '2020: COVID-shortened season',
                '2022: Pitch clock introduced',
                '2023: New rules (shift ban, pitch clock)'
            ],
            typical_stats={
                'batting_average': '.240-.255',
                'era': '4.00-4.40',
                'home_runs_per_season': '40-50 for leaders',
                'runs_per_game': '4.3-4.7',
                'strikeouts_per_game': '8-9'
            }
        )
    }
    
    @classmethod
    def get_era(cls, year: int) -> Optional[BaseballEra]:
        """
        Get the era for a specific year.
        
        Args:
            year: The year to check
            
        Returns:
            BaseballEra object or None if before 1900
        """
        for era_key, era in cls.ERAS.items():
            if era.start_year <= year <= era.end_year:
                return era
        return None
    
    @classmethod
    def get_era_by_name(cls, era_name: str) -> Optional[BaseballEra]:
        """
        Get era by name.
        
        Args:
            era_name: Name of the era (e.g., 'steroid', 'modern')
            
        Returns:
            BaseballEra object or None
        """
        era_name = era_name.lower().replace(' ', '_').replace('-', '_')
        return cls.ERAS.get(era_name)
    
    @classmethod
    def get_years_in_era(cls, era_name: str) -> Optional[Tuple[int, int]]:
        """
        Get the year range for an era.
        
        Args:
            era_name: Name of the era
            
        Returns:
            Tuple of (start_year, end_year) or None
        """
        era = cls.get_era_by_name(era_name)
        if era:
            return (era.start_year, era.end_year)
        return None
    
    @classmethod
    def are_same_era(cls, year1: int, year2: int) -> bool:
        """
        Check if two years are in the same era.
        
        Args:
            year1: First year
            year2: Second year
            
        Returns:
            True if both years in same era
        """
        era1 = cls.get_era(year1)
        era2 = cls.get_era(year2)
        
        if era1 and era2:
            return era1.name == era2.name
        return False
    
    @classmethod
    def get_era_context(cls, year: int) -> Dict:
        """
        Get comprehensive context for a year's era.
        
        Args:
            year: The year to analyze
            
        Returns:
            Dictionary with era information
        """
        era = cls.get_era(year)
        
        if not era:
            return {
                'year': year,
                'era': 'Unknown',
                'context': 'Before modern era tracking (pre-1900)'
            }
        
        return {
            'year': year,
            'era_name': era.name,
            'era_span': f"{era.start_year}-{era.end_year}",
            'description': era.description,
            'characteristics': era.characteristics,
            'notable_events': era.notable_events,
            'typical_stats': era.typical_stats
        }
    
    @classmethod
    def compare_eras(cls, year1: int, year2: int) -> Dict:
        """
        Compare the eras of two different years.
        
        Args:
            year1: First year
            year2: Second year
            
        Returns:
            Dictionary with comparison information
        """
        era1 = cls.get_era(year1)
        era2 = cls.get_era(year2)
        
        if not era1 or not era2:
            return {
                'comparable': False,
                'reason': 'One or both years outside defined eras'
            }
        
        same_era = era1.name == era2.name
        
        comparison = {
            'year1': year1,
            'year2': year2,
            'era1_name': era1.name,
            'era2_name': era2.name,
            'same_era': same_era,
            'era1_description': era1.description,
            'era2_description': era2.description
        }
        
        if not same_era:
            comparison['context_notes'] = [
                f"{year1} was in the {era1.name}",
                f"{year2} was in the {era2.name}",
                "Era-adjusted statistics are recommended for fair comparison"
            ]
        
        return comparison
    
    @classmethod
    def get_all_eras(cls) -> List[Dict]:
        """
        Get information about all defined eras.
        
        Returns:
            List of era information dictionaries
        """
        return [
            {
                'key': key,
                'name': era.name,
                'years': f"{era.start_year}-{era.end_year}",
                'description': era.description
            }
            for key, era in cls.ERAS.items()
        ]
    
    @classmethod
    def should_adjust_for_era(cls, year1: int, year2: int) -> Tuple[bool, str]:
        """
        Determine if era adjustments are needed when comparing years.
        
        Args:
            year1: First year
            year2: Second year
            
        Returns:
            Tuple of (should_adjust: bool, reason: str)
        """
        era1 = cls.get_era(year1)
        era2 = cls.get_era(year2)
        
        if not era1 or not era2:
            return (True, "One or both years outside defined eras")
        
        if era1.name == era2.name:
            return (False, f"Both years in same era ({era1.name})")
        
        # Check for significant statistical differences
        steroid_era = cls.ERAS['steroid']
        deadball_era = cls.ERAS['deadball']
        
        if (year1 in range(steroid_era.start_year, steroid_era.end_year + 1) and
            year2 in range(deadball_era.start_year, deadball_era.end_year + 1)):
            return (True, "Comparing Steroid Era to Dead Ball Era - major statistical differences")
        
        if era1.name != era2.name:
            return (True, f"Different eras: {era1.name} vs {era2.name}")
        
        return (False, "Eras are comparable")
