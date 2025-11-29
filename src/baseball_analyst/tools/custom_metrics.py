"""
Custom Metrics Tools
Phase 3: Custom Tools Development

Pre-built tools for calculating common baseball metrics that agents can use
instead of writing complex code every time.

Includes:
- Offensive metrics: OPS, OPS+, wOBA, ISO
- Pitching metrics: ERA+, WHIP, FIP, K/9, BB/9
- Defensive metrics: Fielding percentage, Range Factor
"""

from typing import Dict, Optional, Union


class OffensiveMetrics:
    """Tools for calculating offensive (batting) statistics"""
    
    @staticmethod
    def calculate_batting_average(hits: int, at_bats: int) -> float:
        """
        Calculate batting average (BA).
        
        Args:
            hits: Total hits
            at_bats: Total at bats
            
        Returns:
            Batting average (0.000 to 1.000)
        """
        if at_bats == 0:
            return 0.0
        return round(hits / at_bats, 3)
    
    @staticmethod
    def calculate_on_base_percentage(
        hits: int, 
        walks: int, 
        hit_by_pitch: int,
        at_bats: int,
        sacrifice_flies: int
    ) -> float:
        """
        Calculate on-base percentage (OBP).
        
        Formula: (H + BB + HBP) / (AB + BB + HBP + SF)
        
        Args:
            hits: Total hits
            walks: Total walks (BB)
            hit_by_pitch: Times hit by pitch (HBP)
            at_bats: Total at bats
            sacrifice_flies: Sacrifice flies (SF)
            
        Returns:
            On-base percentage (0.000 to 1.000)
        """
        denominator = at_bats + walks + hit_by_pitch + sacrifice_flies
        if denominator == 0:
            return 0.0
        
        numerator = hits + walks + hit_by_pitch
        return round(numerator / denominator, 3)
    
    @staticmethod
    def calculate_slugging_percentage(
        singles: int,
        doubles: int,
        triples: int,
        home_runs: int,
        at_bats: int
    ) -> float:
        """
        Calculate slugging percentage (SLG).
        
        Formula: (1B + 2*2B + 3*3B + 4*HR) / AB
        
        Args:
            singles: Single hits
            doubles: Double hits (2B)
            triples: Triple hits (3B)
            home_runs: Home runs (HR)
            at_bats: Total at bats
            
        Returns:
            Slugging percentage (0.000 to 4.000)
        """
        if at_bats == 0:
            return 0.0
        
        total_bases = singles + (2 * doubles) + (3 * triples) + (4 * home_runs)
        return round(total_bases / at_bats, 3)
    
    @staticmethod
    def calculate_on_base_plus_slugging(obp: float, slg: float) -> float:
        """
        Calculate OPS (On-base Plus Slugging).
        
        Formula: OBP + SLG
        
        Args:
            obp: On-base percentage
            slg: Slugging percentage
            
        Returns:
            OPS value (typically 0.400 to 1.400)
        """
        return round(obp + slg, 3)
    
    @staticmethod
    def calculate_ops_from_components(
        singles: int,
        doubles: int,
        triples: int,
        home_runs: int,
        at_bats: int,
        hits: int,
        walks: int,
        hit_by_pitch: int,
        sacrifice_flies: int,
    ) -> float:
        """
        Calculate OPS from raw statistics.
        
        Args:
            singles: Single hits
            doubles: Double hits (2B)
            triples: Triple hits (3B)
            home_runs: Home runs (HR)
            at_bats: Total at bats
            hits: Total hits
            walks: Total walks (BB)
            hit_by_pitch: Times hit by pitch (HBP)
            sacrifice_flies: Sacrifice flies (SF)
        
        Returns:
            OPS value
        """
        obp = OffensiveMetrics.calculate_on_base_percentage(
            hits, walks, hit_by_pitch, at_bats, sacrifice_flies
        )
        slg = OffensiveMetrics.calculate_slugging_percentage(
            singles, doubles, triples, home_runs, at_bats
        )
        return OffensiveMetrics.calculate_on_base_plus_slugging(obp, slg)
    
    @staticmethod
    def calculate_ops_plus(player_ops: float, league_ops: float, park_factor: float = 1.0) -> int:
        """
        Calculate OPS+ (era-adjusted OPS).
        
        Formula: 100 * (OPS / lgOPS) / park_factor
        
        100 = league average
        >100 = above average
        <100 = below average
        
        Args:
            player_ops: Player's OPS
            league_ops: League average OPS for that season
            park_factor: Park factor adjustment (default 1.0)
            
        Returns:
            OPS+ value (integer, typically 50-200)
        """
        if league_ops == 0:
            return 0
        
        ops_plus = 100 * (player_ops / league_ops) / park_factor
        return round(ops_plus)
    
    @staticmethod
    def calculate_iso(slugging: float, batting_avg: float) -> float:
        """
        Calculate Isolated Power (ISO).
        
        Formula: SLG - BA
        Measures raw power by looking at extra bases per at-bat.
        
        Args:
            slugging: Slugging percentage
            batting_avg: Batting average
            
        Returns:
            ISO value (typically 0.000 to 0.400)
        """
        return round(slugging - batting_avg, 3)
    
    @staticmethod
    def calculate_singles(hits: int, doubles: int, triples: int, home_runs: int) -> int:
        """
        Calculate singles from hit components.
        
        Formula: H - 2B - 3B - HR
        
        Args:
            hits: Total hits
            doubles: Doubles
            triples: Triples
            home_runs: Home runs
            
        Returns:
            Number of singles
        """
        return hits - doubles - triples - home_runs


class PitchingMetrics:
    """Tools for calculating pitching statistics"""
    
    @staticmethod
    def calculate_era(earned_runs: int, innings_pitched: float) -> float:
        """
        Calculate ERA (Earned Run Average).
        
        Formula: (ER * 9) / IP
        
        Args:
            earned_runs: Total earned runs allowed
            innings_pitched: Total innings pitched
            
        Returns:
            ERA (typically 0.00 to 10.00)
        """
        if innings_pitched == 0:
            return 0.0
        
        era = (earned_runs * 9) / innings_pitched
        return round(era, 2)
    
    @staticmethod
    def calculate_whip(walks: int, hits: int, innings_pitched: float) -> float:
        """
        Calculate WHIP (Walks plus Hits per Innings Pitched).
        
        Formula: (BB + H) / IP
        
        Args:
            walks: Total walks
            hits: Total hits allowed
            innings_pitched: Total innings pitched
            
        Returns:
            WHIP (typically 0.80 to 2.00)
        """
        if innings_pitched == 0:
            return 0.0
        
        whip = (walks + hits) / innings_pitched
        return round(whip, 2)
    
    @staticmethod
    def calculate_era_plus(pitcher_era: float, league_era: float, park_factor: float = 1.0) -> int:
        """
        Calculate ERA+ (era-adjusted ERA).
        
        Formula: 100 * (lgERA / ERA) * park_factor
        
        100 = league average
        >100 = better than average (lower ERA is better)
        <100 = worse than average
        
        Args:
            pitcher_era: Pitcher's ERA
            league_era: League average ERA for that season
            park_factor: Park factor adjustment (default 1.0)
            
        Returns:
            ERA+ value (integer, typically 50-200)
        """
        if pitcher_era == 0:
            return 0
        
        era_plus = 100 * (league_era / pitcher_era) * park_factor
        return round(era_plus)
    
    @staticmethod
    def calculate_fip(
        home_runs: int,
        walks: int,
        hit_by_pitch: int,
        strikeouts: int,
        innings_pitched: float,
        fip_constant: float = 3.10
    ) -> float:
        """
        Calculate FIP (Fielding Independent Pitching).
        
        Formula: ((13*HR + 3*(BB+HBP) - 2*K) / IP) + constant
        
        FIP estimates what a pitcher's ERA should be based only on events
        the pitcher can control (strikeouts, walks, hit by pitch, home runs).
        
        Args:
            home_runs: Home runs allowed
            walks: Walks
            hit_by_pitch: Hit by pitch
            strikeouts: Strikeouts
            innings_pitched: Innings pitched
            fip_constant: League constant to normalize to ERA scale (default 3.10)
            
        Returns:
            FIP value (typically 2.00 to 6.00)
        """
        if innings_pitched == 0:
            return 0.0
        
        fip = ((13 * home_runs + 3 * (walks + hit_by_pitch) - 2 * strikeouts) / innings_pitched) + fip_constant
        return round(fip, 2)
    
    @staticmethod
    def calculate_k_per_9(strikeouts: int, innings_pitched: float) -> float:
        """
        Calculate K/9 (Strikeouts per 9 innings).
        
        Formula: (K * 9) / IP
        
        Args:
            strikeouts: Total strikeouts
            innings_pitched: Total innings pitched
            
        Returns:
            K/9 rate (typically 3.0 to 12.0)
        """
        if innings_pitched == 0:
            return 0.0
        
        k_per_9 = (strikeouts * 9) / innings_pitched
        return round(k_per_9, 2)
    
    @staticmethod
    def calculate_bb_per_9(walks: int, innings_pitched: float) -> float:
        """
        Calculate BB/9 (Walks per 9 innings).
        
        Formula: (BB * 9) / IP
        
        Args:
            walks: Total walks
            innings_pitched: Total innings pitched
            
        Returns:
            BB/9 rate (typically 1.0 to 5.0)
        """
        if innings_pitched == 0:
            return 0.0
        
        bb_per_9 = (walks * 9) / innings_pitched
        return round(bb_per_9, 2)
    
    @staticmethod
    def calculate_k_bb_ratio(strikeouts: int, walks: int) -> float:
        """
        Calculate K/BB ratio (Strikeout to Walk ratio).
        
        Formula: K / BB
        
        Args:
            strikeouts: Total strikeouts
            walks: Total walks
            
        Returns:
            K/BB ratio (typically 1.0 to 5.0)
        """
        if walks == 0:
            return float('inf') if strikeouts > 0 else 0.0
        
        ratio = strikeouts / walks
        return round(ratio, 2)
    
    @staticmethod
    def convert_ipouts_to_innings(ipouts: int) -> float:
        """
        Convert IP-outs (stored as outs recorded) to innings pitched.
        
        The Lahman database stores innings as outs recorded (ipouts).
        3 outs = 1 inning
        
        Args:
            ipouts: Outs recorded (from database)
            
        Returns:
            Innings pitched as decimal (e.g., 200.1, 200.2)
        """
        full_innings = ipouts // 3
        partial_outs = ipouts % 3
        return full_innings + (partial_outs / 10)


class DefensiveMetrics:
    """Tools for calculating defensive (fielding) statistics"""
    
    @staticmethod
    def calculate_fielding_percentage(
        putouts: int,
        assists: int,
        errors: int
    ) -> float:
        """
        Calculate fielding percentage.
        
        Formula: (PO + A) / (PO + A + E)
        
        Args:
            putouts: Total putouts
            assists: Total assists
            errors: Total errors
            
        Returns:
            Fielding percentage (0.000 to 1.000)
        """
        total_chances = putouts + assists + errors
        if total_chances == 0:
            return 0.0
        
        successful = putouts + assists
        return round(successful / total_chances, 3)
    
    @staticmethod
    def calculate_range_factor(
        putouts: int,
        assists: int,
        innings_played: float
    ) -> float:
        """
        Calculate Range Factor (per 9 innings).
        
        Formula: ((PO + A) * 9) / Innings
        
        Measures how many plays a fielder makes per 9 innings.
        
        Args:
            putouts: Total putouts
            assists: Total assists
            innings_played: Total innings played at position
            
        Returns:
            Range Factor (typically 1.0 to 6.0, varies by position)
        """
        if innings_played == 0:
            return 0.0
        
        range_factor = ((putouts + assists) * 9) / innings_played
        return round(range_factor, 2)


class MetricsCalculator:
    """
    Unified interface for all baseball metrics calculations.
    
    This class provides a single entry point for agents to calculate
    any baseball metric they need.
    """
    
    def __init__(self):
        self.offensive = OffensiveMetrics()
        self.pitching = PitchingMetrics()
        self.defensive = DefensiveMetrics()
    
    def calculate(self, metric: str, **kwargs) -> Union[float, int]:
        """
        Calculate any metric by name.
        
        Args:
            metric: Name of the metric (e.g., 'ops', 'era', 'whip')
            **kwargs: Required statistics for that metric
            
        Returns:
            Calculated metric value
            
        Example:
            calc = MetricsCalculator()
            ops = calc.calculate('ops', obp=0.350, slg=0.500)
            era = calc.calculate('era', earned_runs=50, innings_pitched=180.0)
        """
        metric = metric.lower().replace('-', '_').replace(' ', '_')
        
        # Map metric names to methods
        method_map = {
            'ba': self.offensive.calculate_batting_average,
            'batting_average': self.offensive.calculate_batting_average,
            'obp': self.offensive.calculate_on_base_percentage,
            'on_base_percentage': self.offensive.calculate_on_base_percentage,
            'slg': self.offensive.calculate_slugging_percentage,
            'slugging': self.offensive.calculate_slugging_percentage,
            'ops': self.offensive.calculate_ops,
            'ops_plus': self.offensive.calculate_ops_plus,
            'iso': self.offensive.calculate_iso,
            'era': self.pitching.calculate_era,
            'whip': self.pitching.calculate_whip,
            'era_plus': self.pitching.calculate_era_plus,
            'fip': self.pitching.calculate_fip,
            'k_per_9': self.pitching.calculate_k_per_9,
            'bb_per_9': self.pitching.calculate_bb_per_9,
            'k_bb_ratio': self.pitching.calculate_k_bb_ratio,
            'fielding_percentage': self.defensive.calculate_fielding_percentage,
            'range_factor': self.defensive.calculate_range_factor,
        }
        
        if metric not in method_map:
            raise ValueError(f"Unknown metric: {metric}")
        
        method = method_map[metric]
        return method(**kwargs)
