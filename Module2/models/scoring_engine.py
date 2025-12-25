"""
Owlvest Startup Scoring Engine (SSE)
=====================================
XGBoost-based model to score startups from 0-100
Assigns badges based on performance thresholds
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import xgboost as xgb
import joblib
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class StartupFeatures:
    """Data class for startup feature input"""
    # Founder Metrics (30% weight)
    experience_years: int = 0
    previous_exits: int = 0
    linkedin_score: float = 0.5
    team_size: int = 1
    advisors_count: int = 0
    education_tier: int = 2  # 1=top, 2=mid, 3=other
    
    # Traction Metrics (25% weight)
    monthly_active_users: int = 0
    revenue_monthly: float = 0.0
    growth_rate_monthly: float = 0.0
    funding_raised: float = 0.0
    social_followers: int = 0
    press_mentions: int = 0
    
    # Sector Analysis (20% weight)
    sector_name: str = "Other"
    market_size_usd: float = 0.0
    sector_trend_score: float = 0.5
    competition_level: int = 3  # 1-5
    regulatory_risk: int = 3  # 1-5
    
    # Compliance (15% weight)
    kyc_verified: bool = False
    legal_entity_exists: bool = False
    audit_completed: bool = False
    token_registered: bool = False
    terms_accepted: bool = False
    
    # Pitch Deck Scores (10% weight) - from NLP
    clarity_score: float = 0.5
    innovation_score: float = 0.5
    completeness_score: float = 0.5


@dataclass
class ScoringResult:
    """Output from the scoring engine"""
    startup_id: str
    total_score: int
    badges: List[str]
    breakdown: Dict[str, float]
    confidence: float
    created_at: str
    is_verified: bool
    tier: str  # Bronze, Silver, Gold, Platinum, Diamond


class StartupScoringEngine:
    """
    XGBoost-based Startup Scoring Engine
    
    Weights:
    - Founder: 30%
    - Traction: 25%
    - Sector: 20%
    - Compliance: 15%
    - Pitch: 10%
    """
    
    FEATURE_WEIGHTS = {
        'founder': 0.30,
        'traction': 0.25,
        'sector': 0.20,
        'compliance': 0.15,
        'pitch': 0.10
    }
    
    BADGE_DEFINITIONS = {
        'Top Pick': {'icon': '⭐', 'condition': 'score >= 85'},
        'Verified': {'icon': '✓', 'condition': 'all compliance checks pass'},
        'Trending': {'icon': '🔥', 'condition': 'growth_rate > 20%'},
        'Rising Star': {'icon': '🚀', 'condition': 'score >= 70 AND team_size >= 5'},
        'High Potential': {'icon': '💎', 'condition': 'sector_trend_score > 0.8'},
        'Audited': {'icon': '🛡️', 'condition': 'audit_completed = true'},
    }
    
    TIERS = {
        range(0, 40): 'Bronze',
        range(40, 60): 'Silver',
        range(60, 75): 'Gold',
        range(75, 90): 'Platinum',
        range(90, 101): 'Diamond',
    }
    
    SECTORS = ['DeFi', 'GameFi', 'SocialFi', 'NFT', 'Infrastructure', 
               'DAO', 'Metaverse', 'AI', 'RWA', 'Other']
    
    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.scaler = StandardScaler()
        self.sector_encoder = LabelEncoder()
        self.sector_encoder.fit(self.SECTORS)
        self.is_trained = False
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
    
    def _extract_features(self, startup: StartupFeatures) -> np.ndarray:
        """Convert StartupFeatures to numerical feature vector"""
        
        # Normalize and cap certain values
        experience = min(startup.experience_years, 30) / 30
        exits = min(startup.previous_exits, 5) / 5
        team = min(startup.team_size, 50) / 50
        advisors = min(startup.advisors_count, 20) / 20
        edu = (4 - startup.education_tier) / 3  # Invert so tier 1 = 1.0
        
        # Traction - log scale for large numbers
        mau = np.log10(max(startup.monthly_active_users, 1) + 1) / 8
        revenue = np.log10(max(startup.revenue_monthly, 1) + 1) / 8
        growth = min(startup.growth_rate_monthly, 100) / 100
        funding = np.log10(max(startup.funding_raised, 1) + 1) / 10
        social = np.log10(max(startup.social_followers, 1) + 1) / 8
        press = min(startup.press_mentions, 50) / 50
        
        # Sector
        try:
            sector_encoded = self.sector_encoder.transform([startup.sector_name])[0] / len(self.SECTORS)
        except:
            sector_encoded = 0.5
        market = np.log10(max(startup.market_size_usd, 1) + 1) / 15
        trend = startup.sector_trend_score
        competition = (6 - startup.competition_level) / 5  # Invert
        regulatory = (6 - startup.regulatory_risk) / 5  # Invert
        
        # Compliance (binary)
        kyc = int(startup.kyc_verified)
        legal = int(startup.legal_entity_exists)
        audit = int(startup.audit_completed)
        token_reg = int(startup.token_registered)
        terms = int(startup.terms_accepted)
        
        # Pitch scores
        clarity = startup.clarity_score
        innovation = startup.innovation_score
        completeness = startup.completeness_score
        
        features = np.array([
            # Founder (6 features)
            experience, exits, startup.linkedin_score, team, advisors, edu,
            # Traction (6 features)
            mau, revenue, growth, funding, social, press,
            # Sector (5 features)
            sector_encoded, market, trend, competition, regulatory,
            # Compliance (5 features)
            kyc, legal, audit, token_reg, terms,
            # Pitch (3 features)
            clarity, innovation, completeness
        ])
        
        return features
    
    def _calculate_component_scores(self, startup: StartupFeatures) -> Dict[str, float]:
        """Calculate sub-scores for each component"""
        
        # Founder Score (0-30)
        founder_score = (
            min(startup.experience_years, 20) / 20 * 8 +
            min(startup.previous_exits, 3) / 3 * 8 +
            startup.linkedin_score * 4 +
            min(startup.team_size, 20) / 20 * 5 +
            min(startup.advisors_count, 10) / 10 * 3 +
            (4 - startup.education_tier) / 3 * 2
        )
        
        # Traction Score (0-25)
        traction_score = (
            min(np.log10(max(startup.monthly_active_users, 1) + 1) / 6, 1) * 6 +
            min(np.log10(max(startup.revenue_monthly, 1) + 1) / 6, 1) * 6 +
            min(startup.growth_rate_monthly / 50, 1) * 5 +
            min(np.log10(max(startup.funding_raised, 1) + 1) / 8, 1) * 4 +
            min(np.log10(max(startup.social_followers, 1) + 1) / 6, 1) * 2 +
            min(startup.press_mentions / 20, 1) * 2
        )
        
        # Sector Score (0-20)
        sector_score = (
            startup.sector_trend_score * 10 +
            (6 - startup.competition_level) / 5 * 5 +
            (6 - startup.regulatory_risk) / 5 * 5
        )
        
        # Compliance Score (0-15)
        compliance_checks = [
            startup.kyc_verified,
            startup.legal_entity_exists,
            startup.audit_completed,
            startup.token_registered,
            startup.terms_accepted
        ]
        compliance_score = sum(compliance_checks) / len(compliance_checks) * 15
        
        # Pitch Score (0-10)
        pitch_score = (
            startup.clarity_score * 3 +
            startup.innovation_score * 4 +
            startup.completeness_score * 3
        )
        
        return {
            'founder': round(founder_score, 2),
            'traction': round(traction_score, 2),
            'sector': round(sector_score, 2),
            'compliance': round(compliance_score, 2),
            'pitch': round(pitch_score, 2)
        }
    
    def _assign_badges(self, score: int, startup: StartupFeatures) -> List[str]:
        """Assign badges based on score and feature thresholds"""
        badges = []
        
        # Top Pick: score >= 85
        if score >= 85:
            badges.append('Top Pick')
        
        # Verified: all compliance checks pass
        if all([startup.kyc_verified, startup.legal_entity_exists, 
                startup.audit_completed, startup.token_registered, 
                startup.terms_accepted]):
            badges.append('Verified')
        
        # Trending: growth_rate > 20%
        if startup.growth_rate_monthly > 20:
            badges.append('Trending')
        
        # Rising Star: score >= 70 AND team_size >= 5
        if score >= 70 and startup.team_size >= 5:
            badges.append('Rising Star')
        
        # High Potential: sector_trend_score > 0.8
        if startup.sector_trend_score > 0.8:
            badges.append('High Potential')
        
        # Audited
        if startup.audit_completed:
            badges.append('Audited')
        
        return badges
    
    def _get_tier(self, score: int) -> str:
        """Get tier based on score"""
        for score_range, tier in self.TIERS.items():
            if score in score_range:
                return tier
        return 'Bronze'
    
    def score_startup(self, startup: StartupFeatures, startup_id: str = "unknown") -> ScoringResult:
        """
        Score a startup and return comprehensive result
        
        Uses rule-based scoring if model not trained,
        otherwise uses ML prediction with confidence
        """
        
        # Calculate component scores
        breakdown = self._calculate_component_scores(startup)
        
        # Total score (sum of components, max 100)
        total_score = int(min(sum(breakdown.values()), 100))
        
        # If model is trained, use it to adjust/validate
        confidence = 0.75  # Base confidence for rule-based
        if self.is_trained and self.model is not None:
            features = self._extract_features(startup).reshape(1, -1)
            features_scaled = self.scaler.transform(features)
            ml_score = self.model.predict(features_scaled)[0]
            
            # Blend rule-based and ML scores
            total_score = int((total_score * 0.4) + (ml_score * 0.6))
            confidence = 0.90  # Higher confidence with ML
        
        # Clamp score
        total_score = max(0, min(100, total_score))
        
        # Assign badges
        badges = self._assign_badges(total_score, startup)
        
        # Determine tier
        tier = self._get_tier(total_score)
        
        # Is verified?
        is_verified = 'Verified' in badges
        
        return ScoringResult(
            startup_id=startup_id,
            total_score=total_score,
            badges=badges,
            breakdown=breakdown,
            confidence=confidence,
            created_at=datetime.now().isoformat(),
            is_verified=is_verified,
            tier=tier
        )
    
    def train(self, training_data: List[Tuple[StartupFeatures, int]], 
              test_size: float = 0.2) -> Dict[str, float]:
        """
        Train the XGBoost model on labeled data
        
        Args:
            training_data: List of (StartupFeatures, score) tuples
            test_size: Fraction for validation
            
        Returns:
            Training metrics dict
        """
        # Extract features and labels
        X = np.array([self._extract_features(s) for s, _ in training_data])
        y = np.array([score for _, score in training_data])
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train XGBoost
        self.model = xgb.XGBRegressor(
            objective='reg:squarederror',
            max_depth=6,
            learning_rate=0.1,
            n_estimators=100,
            min_child_weight=3,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42
        )
        
        self.model.fit(
            X_train_scaled, y_train,
            eval_set=[(X_test_scaled, y_test)],
            verbose=False
        )
        
        self.is_trained = True
        
        # Calculate metrics
        train_pred = self.model.predict(X_train_scaled)
        test_pred = self.model.predict(X_test_scaled)
        
        from sklearn.metrics import mean_absolute_error, r2_score
        
        return {
            'train_mae': mean_absolute_error(y_train, train_pred),
            'test_mae': mean_absolute_error(y_test, test_pred),
            'train_r2': r2_score(y_train, train_pred),
            'test_r2': r2_score(y_test, test_pred),
            'samples_trained': len(X_train),
            'samples_tested': len(X_test)
        }
    
    def save_model(self, path: str):
        """Save trained model and scaler"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'sector_encoder': self.sector_encoder,
            'is_trained': self.is_trained
        }, path)
    
    def load_model(self, path: str):
        """Load trained model and scaler"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.sector_encoder = data['sector_encoder']
        self.is_trained = data['is_trained']


# Demo / Test
if __name__ == "__main__":
    # Create engine instance
    engine = StartupScoringEngine()
    
    # Test with sample startup
    sample_startup = StartupFeatures(
        # Strong founder
        experience_years=8,
        previous_exits=1,
        linkedin_score=0.85,
        team_size=7,
        advisors_count=3,
        education_tier=1,
        
        # Good traction
        monthly_active_users=15000,
        revenue_monthly=25000,
        growth_rate_monthly=25,
        funding_raised=500000,
        social_followers=12000,
        press_mentions=5,
        
        # DeFi sector
        sector_name="DeFi",
        market_size_usd=50000000000,
        sector_trend_score=0.85,
        competition_level=3,
        regulatory_risk=3,
        
        # Compliance
        kyc_verified=True,
        legal_entity_exists=True,
        audit_completed=True,
        token_registered=True,
        terms_accepted=True,
        
        # Pitch
        clarity_score=0.8,
        innovation_score=0.75,
        completeness_score=0.9
    )
    
    # Score the startup
    result = engine.score_startup(sample_startup, "startup_001")
    
    print("\n" + "="*50)
    print("🦉 OWLVEST STARTUP SCORING ENGINE")
    print("="*50)
    print(f"\nStartup ID: {result.startup_id}")
    print(f"Total Score: {result.total_score}/100")
    print(f"Tier: {result.tier}")
    print(f"Verified: {'✓' if result.is_verified else '✗'}")
    print(f"Confidence: {result.confidence:.0%}")
    
    print(f"\nBadges: {', '.join(result.badges) if result.badges else 'None'}")
    
    print("\nScore Breakdown:")
    for component, score in result.breakdown.items():
        max_score = {'founder': 30, 'traction': 25, 'sector': 20, 
                     'compliance': 15, 'pitch': 10}[component]
        print(f"  {component.capitalize()}: {score}/{max_score}")
    
    print(f"\nGenerated: {result.created_at}")
    print("="*50)
