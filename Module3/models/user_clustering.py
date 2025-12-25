"""
Owlvest User Clustering Engine
===============================
K-Means / DBSCAN clustering for community member tiering
Used for fair token reward allocation
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import silhouette_score
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta
import json


@dataclass
class UserActivity:
    """Data class for user activity metrics"""
    user_id: str
    wallet_address: Optional[str] = None
    discord_id: Optional[str] = None
    telegram_id: Optional[str] = None
    zealy_id: Optional[str] = None
    
    # Discord metrics
    discord_messages: int = 0
    discord_reactions_given: int = 0
    discord_reactions_received: int = 0
    discord_voice_minutes: int = 0
    discord_invites: int = 0
    discord_active_days: int = 0
    discord_join_date: Optional[datetime] = None
    
    # Telegram metrics
    telegram_messages: int = 0
    telegram_replies: int = 0
    telegram_active_days: int = 0
    
    # Zealy/Quest metrics
    zealy_xp: int = 0
    zealy_quests_completed: int = 0
    zealy_referrals: int = 0
    zealy_streak_days: int = 0
    zealy_rank: int = 0
    
    # On-chain activity
    token_balance: float = 0.0
    transactions_count: int = 0
    staking_amount: float = 0.0
    nft_holdings: int = 0
    
    # Raid/Shill metrics
    raids_participated: int = 0
    tweet_engagements: int = 0
    content_created: int = 0
    quality_score: float = 0.5  # Manual rating 0-1


@dataclass
class ClusterResult:
    """Result from user clustering"""
    user_id: str
    tier: int
    tier_name: str
    multiplier: float
    color: str
    is_suspicious: bool
    activity_score: float
    value_score: float
    consistency_score: float
    tenure_days: int
    cluster_distance: float  # Distance from cluster center


@dataclass
class TierDefinition:
    """Definition of a reward tier"""
    tier: int
    name: str
    multiplier: float
    color: str
    min_percentile: float
    max_percentile: float


class UserClusteringEngine:
    """
    Clusters users into reward tiers based on activity and value contribution
    
    Uses:
    - K-Means for main tier assignment (5 tiers)
    - DBSCAN for outlier/bot detection
    """
    
    # Default tier definitions
    DEFAULT_TIERS = [
        TierDefinition(0, "Bronze", 1.0, "#CD7F32", 0, 20),
        TierDefinition(1, "Silver", 1.5, "#C0C0C0", 20, 40),
        TierDefinition(2, "Gold", 2.0, "#FFD700", 40, 60),
        TierDefinition(3, "Platinum", 3.0, "#E5E4E2", 60, 80),
        TierDefinition(4, "Diamond", 5.0, "#B9F2FF", 80, 100),
    ]
    
    def __init__(self, n_tiers: int = 5, detect_outliers: bool = True):
        """
        Initialize clustering engine
        
        Args:
            n_tiers: Number of tiers to create (default 5)
            detect_outliers: Whether to use DBSCAN for bot detection
        """
        self.n_tiers = n_tiers
        self.detect_outliers = detect_outliers
        
        self.kmeans = KMeans(n_clusters=n_tiers, random_state=42, n_init=10)
        self.dbscan = DBSCAN(eps=0.5, min_samples=5)
        self.scaler = StandardScaler()
        
        self.tiers = {t.tier: t for t in self.DEFAULT_TIERS}
        self.is_fitted = False
        self.feature_names = []
    
    def _calculate_activity_score(self, user: UserActivity) -> float:
        """
        Calculate raw activity level
        
        Formula weights:
        - Discord messages: 1x
        - Telegram messages: 0.8x
        - Zealy XP: 0.1x
        - Raids: 5x
        - Voice minutes: 0.5x
        """
        score = (
            user.discord_messages * 1.0 +
            user.telegram_messages * 0.8 +
            user.zealy_xp * 0.1 +
            user.raids_participated * 5.0 +
            user.discord_voice_minutes * 0.5 +
            user.zealy_quests_completed * 2.0
        )
        return round(score, 2)
    
    def _calculate_value_score(self, user: UserActivity) -> float:
        """
        Calculate quality-adjusted value contribution
        
        Formula weights:
        - Invites: 10x (high value)
        - Content created: 20x (very high value)
        - Tweet engagements: 0.5x
        - Reactions received: 2x (community recognition)
        - Quality score: 50x (manual rating boost)
        - Referrals: 15x
        """
        score = (
            user.discord_invites * 10 +
            user.content_created * 20 +
            user.tweet_engagements * 0.5 +
            user.discord_reactions_received * 2 +
            user.quality_score * 50 +
            user.zealy_referrals * 15
        )
        return round(score, 2)
    
    def _calculate_consistency_score(self, user: UserActivity) -> float:
        """
        Calculate consistency over time (0-1)
        
        Based on active days vs tenure
        """
        tenure = self._calculate_tenure_days(user)
        if tenure <= 0:
            return 0.0
        
        # Combine Discord and Telegram active days
        total_active = user.discord_active_days + user.telegram_active_days
        
        # Account for Zealy streaks
        streak_bonus = min(user.zealy_streak_days / 30, 0.2)  # Max 0.2 bonus
        
        consistency = min((total_active / tenure) + streak_bonus, 1.0)
        return round(consistency, 3)
    
    def _calculate_tenure_days(self, user: UserActivity) -> int:
        """Calculate days since joining"""
        if user.discord_join_date:
            delta = datetime.now() - user.discord_join_date
            return max(delta.days, 1)
        return 30  # Default assumption
    
    def _extract_features(self, user: UserActivity) -> Dict[str, float]:
        """Extract clustering features from user activity"""
        activity = self._calculate_activity_score(user)
        value = self._calculate_value_score(user)
        consistency = self._calculate_consistency_score(user)
        tenure = self._calculate_tenure_days(user)
        
        return {
            'activity_score': activity,
            'value_score': value,
            'consistency_score': consistency,
            'tenure_days': tenure,
            'token_balance': user.token_balance,
            'staking_amount': user.staking_amount,
            'zealy_rank_inv': 1000 - min(user.zealy_rank, 1000),  # Invert rank
        }
    
    def prepare_features(self, users: List[UserActivity]) -> Tuple[np.ndarray, pd.DataFrame]:
        """
        Extract and prepare feature matrix for clustering
        
        Returns:
            Tuple of (scaled numpy array, raw DataFrame)
        """
        feature_dicts = [self._extract_features(u) for u in users]
        df = pd.DataFrame(feature_dicts)
        
        self.feature_names = list(df.columns)
        
        # Scale features
        X = self.scaler.fit_transform(df.values)
        
        return X, df
    
    def fit_predict(self, users: List[UserActivity]) -> Dict[str, ClusterResult]:
        """
        Cluster users and assign tiers
        
        Args:
            users: List of UserActivity objects
            
        Returns:
            Dict mapping user_id to ClusterResult
        """
        if len(users) < self.n_tiers:
            # Not enough users for clustering, assign based on scores
            return self._assign_without_clustering(users)
        
        # Prepare features
        X, df = self.prepare_features(users)
        
        # K-Means clustering
        tier_labels = self.kmeans.fit_predict(X)
        
        # Calculate distances to cluster centers
        distances = self.kmeans.transform(X)
        min_distances = distances.min(axis=1)
        
        # DBSCAN for outlier detection
        outlier_labels = np.zeros(len(users))
        if self.detect_outliers and len(users) >= 10:
            outlier_labels = self.dbscan.fit_predict(X)
        
        self.is_fitted = True
        
        # Reorder tiers so highest value users get highest tier
        # Calculate mean value score per cluster
        cluster_values = {}
        for i in range(self.n_tiers):
            mask = tier_labels == i
            if mask.any():
                cluster_values[i] = df.loc[mask, 'value_score'].mean()
            else:
                cluster_values[i] = 0
        
        # Create mapping from old to new tier (sorted by value)
        sorted_clusters = sorted(cluster_values.keys(), key=lambda x: cluster_values[x])
        tier_mapping = {old: new for new, old in enumerate(sorted_clusters)}
        
        # Build results
        results = {}
        for i, user in enumerate(users):
            original_tier = tier_labels[i]
            final_tier = tier_mapping[original_tier]
            tier_def = self.tiers[final_tier]
            
            is_suspicious = outlier_labels[i] == -1
            
            results[user.user_id] = ClusterResult(
                user_id=user.user_id,
                tier=final_tier,
                tier_name=tier_def.name,
                multiplier=tier_def.multiplier,
                color=tier_def.color,
                is_suspicious=is_suspicious,
                activity_score=df.iloc[i]['activity_score'],
                value_score=df.iloc[i]['value_score'],
                consistency_score=df.iloc[i]['consistency_score'],
                tenure_days=int(df.iloc[i]['tenure_days']),
                cluster_distance=round(min_distances[i], 4)
            )
        
        return results
    
    def _assign_without_clustering(self, users: List[UserActivity]) -> Dict[str, ClusterResult]:
        """Fallback for small user counts - percentile-based assignment"""
        results = {}
        
        # Calculate scores
        scores = []
        for user in users:
            value = self._calculate_value_score(user)
            scores.append((user, value))
        
        # Sort by value
        scores.sort(key=lambda x: x[1], reverse=True)
        
        for i, (user, value) in enumerate(scores):
            # Assign tier based on position
            percentile = (i / max(len(scores), 1)) * 100
            
            tier = 0
            for t in self.DEFAULT_TIERS:
                if t.min_percentile <= percentile < t.max_percentile:
                    tier = t.tier
                    break
            else:
                tier = 4 if percentile < 20 else 0
            
            tier_def = self.tiers[tier]
            
            results[user.user_id] = ClusterResult(
                user_id=user.user_id,
                tier=tier,
                tier_name=tier_def.name,
                multiplier=tier_def.multiplier,
                color=tier_def.color,
                is_suspicious=False,
                activity_score=self._calculate_activity_score(user),
                value_score=value,
                consistency_score=self._calculate_consistency_score(user),
                tenure_days=self._calculate_tenure_days(user),
                cluster_distance=0.0
            )
        
        return results
    
    def get_tier_statistics(self, results: Dict[str, ClusterResult]) -> Dict[str, Dict]:
        """Get statistics per tier"""
        stats = {}
        
        for tier_num in range(self.n_tiers):
            tier_users = [r for r in results.values() if r.tier == tier_num]
            
            if tier_users:
                stats[self.tiers[tier_num].name] = {
                    'count': len(tier_users),
                    'avg_activity': np.mean([u.activity_score for u in tier_users]),
                    'avg_value': np.mean([u.value_score for u in tier_users]),
                    'avg_consistency': np.mean([u.consistency_score for u in tier_users]),
                    'suspicious_count': sum(1 for u in tier_users if u.is_suspicious),
                    'multiplier': self.tiers[tier_num].multiplier
                }
            else:
                stats[self.tiers[tier_num].name] = {
                    'count': 0,
                    'avg_activity': 0,
                    'avg_value': 0,
                    'avg_consistency': 0,
                    'suspicious_count': 0,
                    'multiplier': self.tiers[tier_num].multiplier
                }
        
        return stats
    
    def export_results(self, results: Dict[str, ClusterResult], 
                       output_path: str, format: str = 'json'):
        """Export clustering results to file"""
        
        if format == 'json':
            export_data = {
                user_id: asdict(result) 
                for user_id, result in results.items()
            }
            with open(output_path, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
        
        elif format == 'csv':
            rows = [asdict(r) for r in results.values()]
            df = pd.DataFrame(rows)
            df.to_csv(output_path, index=False)


# Demo / Test
if __name__ == "__main__":
    from datetime import datetime, timedelta
    import random
    
    # Generate sample users
    sample_users = []
    
    for i in range(50):
        # Create varied user profiles
        is_whale = random.random() > 0.9
        is_active = random.random() > 0.3
        is_new = random.random() > 0.7
        
        user = UserActivity(
            user_id=f"user_{i+1:03d}",
            wallet_address=f"0x{''.join(random.choices('0123456789abcdef', k=40))}",
            discord_id=f"discord_{i+1}",
            
            # Activity varies
            discord_messages=random.randint(10, 500) if is_active else random.randint(0, 20),
            discord_reactions_given=random.randint(5, 200),
            discord_reactions_received=random.randint(0, 100) if is_active else random.randint(0, 10),
            discord_voice_minutes=random.randint(0, 300) if is_active else 0,
            discord_invites=random.randint(0, 10) if is_active else 0,
            discord_active_days=random.randint(5, 60) if not is_new else random.randint(1, 10),
            discord_join_date=datetime.now() - timedelta(days=random.randint(10 if is_new else 30, 180)),
            
            telegram_messages=random.randint(5, 200) if is_active else random.randint(0, 10),
            telegram_active_days=random.randint(3, 40),
            
            zealy_xp=random.randint(100, 5000) if is_active else random.randint(0, 200),
            zealy_quests_completed=random.randint(5, 50) if is_active else random.randint(0, 5),
            zealy_referrals=random.randint(0, 5),
            zealy_streak_days=random.randint(0, 30),
            zealy_rank=random.randint(1, 500),
            
            token_balance=random.uniform(10000, 1000000) if is_whale else random.uniform(0, 50000),
            staking_amount=random.uniform(5000, 500000) if is_whale else random.uniform(0, 10000),
            
            raids_participated=random.randint(5, 30) if is_active else random.randint(0, 5),
            tweet_engagements=random.randint(10, 500) if is_active else random.randint(0, 20),
            content_created=random.randint(0, 10) if is_active else 0,
            quality_score=random.uniform(0.3, 1.0) if is_active else random.uniform(0.1, 0.5)
        )
        sample_users.append(user)
    
    # Run clustering
    engine = UserClusteringEngine(n_tiers=5, detect_outliers=True)
    results = engine.fit_predict(sample_users)
    
    # Print results
    print("\n" + "="*60)
    print("🦉 OWLVEST USER CLUSTERING ENGINE")
    print("="*60)
    
    # Tier distribution
    stats = engine.get_tier_statistics(results)
    
    print("\n📊 TIER DISTRIBUTION:")
    print("-"*60)
    for tier_name, tier_stats in stats.items():
        print(f"  {tier_name:10} | Count: {tier_stats['count']:3} | "
              f"Avg Value: {tier_stats['avg_value']:8.1f} | "
              f"Multiplier: {tier_stats['multiplier']}x")
    
    # Top users
    print("\n🏆 TOP 10 USERS BY VALUE:")
    print("-"*60)
    sorted_users = sorted(results.values(), key=lambda x: x.value_score, reverse=True)[:10]
    for i, user in enumerate(sorted_users, 1):
        flag = "⚠️" if user.is_suspicious else "  "
        print(f"  {flag} {i:2}. {user.user_id:12} | {user.tier_name:8} | "
              f"Value: {user.value_score:8.1f} | Activity: {user.activity_score:8.1f}")
    
    # Suspicious users
    suspicious = [u for u in results.values() if u.is_suspicious]
    if suspicious:
        print(f"\n⚠️ FLAGGED USERS ({len(suspicious)}):")
        print("-"*60)
        for user in suspicious[:5]:
            print(f"  {user.user_id} - {user.tier_name} | "
                  f"Activity: {user.activity_score:.1f} | Value: {user.value_score:.1f}")
    
    print("="*60)
