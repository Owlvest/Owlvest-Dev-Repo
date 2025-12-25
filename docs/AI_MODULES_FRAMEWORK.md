# Owlvest AI Modules Framework
## Technical Specification for Module 2 & Module 3

> **Status**: Module 1 (AI Chatbot) ✅ COMPLETED  
> **Next Steps**: Module 2 & 3 Development  
> **Last Updated**: December 2025

---

## 📊 Module 2: Startup Scoring Engine (SSE)

### Overview
| Attribute | Details |
|-----------|---------|
| **Duration** | Day 15–60 |
| **Goal** | Create a smart scoring system (0–100) to evaluate startups |
| **Output** | Score + badges displayed on startup cards in the MVP |

---

### 2.1 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    STARTUP SCORING ENGINE                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────┐   │
│  │  Data Input  │───▶│  ML Pipeline │───▶│  Score + Badges  │   │
│  └──────────────┘    └──────────────┘    └──────────────────┘   │
│         │                   │                     │              │
│         ▼                   ▼                     ▼              │
│   ┌──────────┐      ┌─────────────┐       ┌────────────┐        │
│   │ Founder  │      │   XGBoost   │       │ 0-100      │        │
│   │ Traction │      │   or        │       │ Score      │        │
│   │ Sector   │      │   LogReg    │       ├────────────┤        │
│   │ Comply   │      │             │       │ Verified ✓ │        │
│   │ Pitch    │─────▶│   + NLP     │──────▶│ Trending 🔥│        │
│   │ Deck     │      │   Layer     │       │ Top Pick ⭐│        │
│   └──────────┘      └─────────────┘       └────────────┘        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

### 2.2 Input Features (Data Schema)

```python
# startup_features.py

STARTUP_FEATURES = {
    # FOUNDER METRICS (30% weight)
    "founder": {
        "experience_years": int,        # Years in industry
        "previous_exits": int,          # Number of successful exits
        "linkedin_score": float,        # Profile strength (0-1)
        "team_size": int,               # Core team members
        "advisors_count": int,          # Advisory board size
        "education_tier": int,          # 1-3 (tier 1 = top universities)
    },
    
    # TRACTION METRICS (25% weight)
    "traction": {
        "monthly_active_users": int,    # MAU
        "revenue_monthly": float,       # MRR in USD
        "growth_rate_monthly": float,   # % month-over-month
        "funding_raised": float,        # Total funding in USD
        "social_followers": int,        # Combined social following
        "press_mentions": int,          # Media coverage count
    },
    
    # SECTOR ANALYSIS (20% weight)
    "sector": {
        "sector_name": str,             # e.g., "DeFi", "GameFi", "SocialFi"
        "market_size_usd": float,       # TAM/SAM
        "sector_trend_score": float,    # 0-1 based on current trends
        "competition_level": int,       # 1-5 (5 = highly competitive)
        "regulatory_risk": int,         # 1-5 (5 = high risk)
    },
    
    # COMPLIANCE (15% weight)
    "compliance": {
        "kyc_verified": bool,           # Founder KYC done
        "legal_entity_exists": bool,    # Registered company
        "audit_completed": bool,        # Smart contract audit
        "token_registered": bool,       # Token properly registered
        "terms_accepted": bool,         # Platform terms signed
    },
    
    # PITCH DECK (10% weight) - NLP Analyzed
    "pitch_deck": {
        "file_path": str,               # Path to PDF
        "parsed_text": str,             # Extracted text for NLP
        "clarity_score": float,         # NLP: readability (0-1)
        "innovation_score": float,      # NLP: uniqueness (0-1)
        "completeness_score": float,    # Has all sections (0-1)
    }
}
```

---

### 2.3 ML Model Implementation

#### Option A: XGBoost (Recommended)
```python
# models/scoring_engine.py

import xgboost as xgb
import numpy as np
from sklearn.preprocessing import StandardScaler

class StartupScoringEngine:
    """
    XGBoost-based startup scoring model
    Outputs: Score 0-100 + Badge recommendations
    """
    
    def __init__(self, model_path=None):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_weights = {
            'founder': 0.30,
            'traction': 0.25,
            'sector': 0.20,
            'compliance': 0.15,
            'pitch_deck': 0.10
        }
        
    def preprocess_features(self, startup_data: dict) -> np.ndarray:
        """
        Convert raw startup data to feature vector
        
        Args:
            startup_data: Dict matching STARTUP_FEATURES schema
            
        Returns:
            Numpy array of normalized features
        """
        # TODO: Implement feature extraction
        # 1. Flatten nested dict to feature vector
        # 2. Handle missing values (imputation)
        # 3. Normalize numerical features
        # 4. One-hot encode categorical features
        pass
    
    def train(self, training_data: list, labels: list):
        """
        Train the scoring model
        
        Args:
            training_data: List of startup feature dicts
            labels: List of scores (0-100) from expert annotations
        """
        # XGBoost parameters optimized for scoring
        params = {
            'objective': 'reg:squarederror',
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'min_child_weight': 3,
            'subsample': 0.8,
            'colsample_bytree': 0.8
        }
        
        # TODO: Implement training pipeline
        pass
    
    def predict_score(self, startup_data: dict) -> dict:
        """
        Predict startup score and badges
        
        Returns:
            {
                "score": 75,
                "badges": ["Verified", "Trending"],
                "breakdown": {
                    "founder": 22.5,
                    "traction": 18.75,
                    ...
                },
                "confidence": 0.85
            }
        """
        # TODO: Implement prediction
        pass
    
    def assign_badges(self, score: int, features: dict) -> list:
        """
        Assign badges based on score and feature thresholds
        
        Badge Rules:
        - ⭐ Top Pick: score >= 85
        - ✓ Verified: all compliance checks pass
        - 🔥 Trending: growth_rate > 20%
        - 🚀 Rising Star: score >= 70 AND team_size >= 5
        - 💎 High Potential: sector_trend_score > 0.8
        """
        badges = []
        # TODO: Implement badge logic
        return badges
```

#### Option B: Logistic Regression (Simpler)
```python
# models/scoring_engine_simple.py

from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV

class SimpleScoringEngine:
    """
    Logistic Regression alternative for simpler deployment
    Uses binned scores (0-20, 20-40, 40-60, 60-80, 80-100)
    """
    
    def __init__(self):
        self.model = CalibratedClassifierCV(
            LogisticRegression(max_iter=1000),
            cv=5
        )
        
    # Similar interface to XGBoost version
    pass
```

---

### 2.4 NLP Layer for Pitch Deck Analysis

```python
# nlp/pitch_analyzer.py

from transformers import pipeline
import pdfplumber

class PitchDeckAnalyzer:
    """
    Analyzes pitch deck PDFs using NLP
    Extracts: clarity, innovation, completeness scores
    """
    
    def __init__(self):
        # Use HuggingFace transformers
        self.summarizer = pipeline("summarization")
        self.sentiment = pipeline("sentiment-analysis")
        
        # Required sections for completeness check
        self.required_sections = [
            "problem", "solution", "market", "business model",
            "team", "traction", "financials", "roadmap", "tokenomics"
        ]
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text content from pitch deck PDF"""
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    
    def analyze_clarity(self, text: str) -> float:
        """
        Measure readability and clarity
        Uses Flesch-Kincaid + sentence structure analysis
        
        Returns: 0.0 to 1.0
        """
        # TODO: Implement clarity scoring
        pass
    
    def analyze_innovation(self, text: str) -> float:
        """
        Measure uniqueness of the pitch
        Compares against database of existing pitches
        
        Returns: 0.0 to 1.0
        """
        # TODO: Implement using embeddings similarity
        pass
    
    def check_completeness(self, text: str) -> float:
        """
        Check if all required sections exist
        
        Returns: 0.0 to 1.0 (percentage of sections found)
        """
        text_lower = text.lower()
        found = sum(1 for section in self.required_sections 
                    if section in text_lower)
        return found / len(self.required_sections)
    
    def analyze(self, pdf_path: str) -> dict:
        """
        Full pitch deck analysis
        
        Returns:
            {
                "clarity_score": 0.75,
                "innovation_score": 0.82,
                "completeness_score": 0.89,
                "summary": "Short summary of the pitch...",
                "key_strengths": [...],
                "concerns": [...]
            }
        """
        # TODO: Implement full analysis pipeline
        pass
```

---

### 2.5 API Endpoints

```python
# api/scoring_routes.py

from flask import Blueprint, request, jsonify

scoring_bp = Blueprint('scoring', __name__)

@scoring_bp.route('/api/score/startup', methods=['POST'])
def score_startup():
    """
    Score a startup based on submitted data
    
    Request Body:
        {
            "startup_id": "abc123",
            "founder": {...},
            "traction": {...},
            "sector": {...},
            "compliance": {...},
            "pitch_deck_url": "https://..."
        }
    
    Response:
        {
            "startup_id": "abc123",
            "score": 78,
            "badges": ["Verified", "Rising Star"],
            "breakdown": {...},
            "created_at": "2025-01-15T10:30:00Z"
        }
    """
    pass

@scoring_bp.route('/api/score/batch', methods=['POST'])
def batch_score():
    """Score multiple startups at once"""
    pass

@scoring_bp.route('/api/score/<startup_id>', methods=['GET'])
def get_score(startup_id):
    """Retrieve existing score for a startup"""
    pass

@scoring_bp.route('/api/badges/definitions', methods=['GET'])
def get_badge_definitions():
    """Return badge definitions and criteria"""
    pass
```

---

### 2.6 Frontend Integration

```jsx
// components/StartupCard.jsx - Badge Display Example

const BADGE_STYLES = {
  'Top Pick': { icon: '⭐', bg: 'bg-yellow-500', text: 'text-black' },
  'Verified': { icon: '✓', bg: 'bg-green-500', text: 'text-white' },
  'Trending': { icon: '🔥', bg: 'bg-orange-500', text: 'text-white' },
  'Rising Star': { icon: '🚀', bg: 'bg-purple-500', text: 'text-white' },
  'High Potential': { icon: '💎', bg: 'bg-blue-500', text: 'text-white' },
};

function StartupScoreBadge({ score, badges }) {
  return (
    <div className="flex items-center gap-2">
      {/* Score Circle */}
      <div className={`w-12 h-12 rounded-full flex items-center justify-center 
        ${score >= 80 ? 'bg-green-500' : score >= 60 ? 'bg-yellow-500' : 'bg-gray-500'}`}>
        <span className="text-white font-bold">{score}</span>
      </div>
      
      {/* Badges */}
      <div className="flex gap-1 flex-wrap">
        {badges.map(badge => (
          <span key={badge} 
            className={`px-2 py-1 rounded-full text-xs ${BADGE_STYLES[badge].bg} ${BADGE_STYLES[badge].text}`}>
            {BADGE_STYLES[badge].icon} {badge}
          </span>
        ))}
      </div>
    </div>
  );
}
```

---

### 2.7 Database Schema

```sql
-- PostgreSQL Schema for Scoring Engine

CREATE TABLE startup_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    startup_id UUID NOT NULL REFERENCES startups(id),
    
    -- Overall Score
    total_score INTEGER CHECK (total_score >= 0 AND total_score <= 100),
    confidence DECIMAL(3,2),
    
    -- Score Breakdown
    founder_score DECIMAL(5,2),
    traction_score DECIMAL(5,2),
    sector_score DECIMAL(5,2),
    compliance_score DECIMAL(5,2),
    pitch_score DECIMAL(5,2),
    
    -- Badges (stored as JSON array)
    badges JSONB DEFAULT '[]',
    
    -- Metadata
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(startup_id)
);

CREATE INDEX idx_scores_startup ON startup_scores(startup_id);
CREATE INDEX idx_scores_total ON startup_scores(total_score DESC);
```

---

### 2.8 Training Data Requirements

| Data Needed | Count | Source |
|-------------|-------|--------|
| Labeled startups (expert scored) | 500+ | Manual annotation |
| Pitch decks for NLP training | 200+ | Collected from partners |
| Sector trend data | Ongoing | CoinGecko, DeFiLlama APIs |
| Success/failure outcomes | 100+ | Historical data |

---

## 💰 Module 3: Token Allocation & Reward Predictor

### Overview
| Attribute | Details |
|-----------|---------|
| **Duration** | Day 30–90 |
| **Goal** | Analyze ambassador/raider performance and predict fair token rewards |
| **Output** | Streamlit dashboard for monthly community rewards |

---

### 3.1 Architecture

```
┌───────────────────────────────────────────────────────────────────────┐
│               TOKEN ALLOCATION & REWARD PREDICTOR                      │
├───────────────────────────────────────────────────────────────────────┤
│                                                                        │
│   DATA SOURCES                    PROCESSING                OUTPUT     │
│   ┌──────────┐                                                        │
│   │  Zealy   │──┐                                                      │
│   └──────────┘  │    ┌────────────────┐    ┌─────────────────┐        │
│   ┌──────────┐  │    │                │    │                 │        │
│   │ Discord  │──┼───▶│  K-Means /     │───▶│  Streamlit      │        │
│   └──────────┘  │    │  DBSCAN        │    │  Dashboard      │        │
│   ┌──────────┐  │    │  Clustering    │    │                 │        │
│   │ Telegram │──┘    │                │    │  • User Tiers   │        │
│   └──────────┘       │  + Value       │    │  • Payout Recs  │        │
│   ┌──────────┐       │  Scoring       │    │  • Analytics    │        │
│   │ On-chain │───────│                │    │                 │        │
│   │ Activity │       └────────────────┘    └─────────────────┘        │
│   └──────────┘                                                         │
│                                                                        │
└───────────────────────────────────────────────────────────────────────┘
```

---

### 3.2 Data Collection Schema

```python
# data/user_activity.py

USER_ACTIVITY_SCHEMA = {
    "user_id": str,                    # Unique identifier
    "wallet_address": str,             # Connected wallet
    "discord_id": str,                 # Discord user ID
    "telegram_id": str,                # Telegram user ID
    "zealy_id": str,                   # Zealy/Crew3 ID
    
    # DISCORD METRICS
    "discord": {
        "messages_count": int,         # Total messages
        "reactions_given": int,        # Reactions on others' messages
        "reactions_received": int,     # Reactions on own messages
        "voice_minutes": int,          # Time in voice channels
        "invites_count": int,          # Successful invites
        "roles": list,                 # Current roles
        "join_date": datetime,         # When joined
        "active_days": int,            # Days with activity
    },
    
    # TELEGRAM METRICS
    "telegram": {
        "messages_count": int,
        "replies_count": int,
        "stickers_sent": int,
        "join_date": datetime,
        "active_days": int,
    },
    
    # ZEALY/QUEST METRICS
    "zealy": {
        "xp_total": int,               # Total XP earned
        "quests_completed": int,       # Number of quests done
        "referrals": int,              # Referred users
        "streak_days": int,            # Current streak
        "rank": int,                   # Leaderboard position
    },
    
    # ON-CHAIN ACTIVITY
    "onchain": {
        "token_balance": float,        # OwlCoin holdings
        "transactions_count": int,     # Number of txns
        "staking_amount": float,       # Staked tokens
        "nft_holdings": int,           # Related NFTs
    },
    
    # RAID/SHILL METRICS
    "raids": {
        "raids_participated": int,     # Raid count
        "tweet_engagements": int,      # Likes/RTs generated
        "content_created": int,        # Original content pieces
        "quality_score": float,        # Manual quality rating
    },
    
    # CALCULATED METRICS
    "calculated": {
        "activity_score": float,       # Raw activity level
        "value_score": float,          # Quality-adjusted value
        "consistency_score": float,    # How consistent over time
        "growth_score": float,         # Improvement trajectory
    }
}
```

---

### 3.3 Clustering Implementation

```python
# models/user_clustering.py

from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
import numpy as np
import pandas as pd

class UserClusteringEngine:
    """
    Clusters users into tiers based on activity and value
    Uses K-Means for tier assignment, DBSCAN for outlier detection
    """
    
    # Tier definitions
    TIERS = {
        0: {"name": "Bronze", "multiplier": 1.0, "color": "#CD7F32"},
        1: {"name": "Silver", "multiplier": 1.5, "color": "#C0C0C0"},
        2: {"name": "Gold", "multiplier": 2.0, "color": "#FFD700"},
        3: {"name": "Platinum", "multiplier": 3.0, "color": "#E5E4E2"},
        4: {"name": "Diamond", "multiplier": 5.0, "color": "#B9F2FF"},
    }
    
    def __init__(self, n_tiers=5):
        self.n_tiers = n_tiers
        self.kmeans = KMeans(n_clusters=n_tiers, random_state=42)
        self.dbscan = DBSCAN(eps=0.5, min_samples=5)
        self.scaler = StandardScaler()
        
    def prepare_features(self, users_data: list) -> pd.DataFrame:
        """
        Extract clustering features from user data
        
        Key features for clustering:
        1. Total activity score
        2. Value contribution score
        3. Consistency score
        4. Tenure (days since join)
        5. Token holdings
        """
        features = []
        for user in users_data:
            features.append({
                'activity': self._calc_activity_score(user),
                'value': self._calc_value_score(user),
                'consistency': self._calc_consistency_score(user),
                'tenure': self._calc_tenure_days(user),
                'holdings': user.get('onchain', {}).get('token_balance', 0),
            })
        return pd.DataFrame(features)
    
    def _calc_activity_score(self, user: dict) -> float:
        """
        Raw activity level calculation
        
        Formula:
        activity = (discord_msgs * 1) + (telegram_msgs * 0.8) + 
                   (zealy_xp * 0.1) + (raids * 5)
        """
        d = user.get('discord', {})
        t = user.get('telegram', {})
        z = user.get('zealy', {})
        r = user.get('raids', {})
        
        return (
            d.get('messages_count', 0) * 1.0 +
            t.get('messages_count', 0) * 0.8 +
            z.get('xp_total', 0) * 0.1 +
            r.get('raids_participated', 0) * 5.0
        )
    
    def _calc_value_score(self, user: dict) -> float:
        """
        Quality-adjusted value contribution
        
        Formula:
        value = (invites * 10) + (content * 20) + (engagements * 0.5) +
                (reactions_received * 2) + (quality_score * 50)
        """
        d = user.get('discord', {})
        r = user.get('raids', {})
        
        return (
            d.get('invites_count', 0) * 10 +
            r.get('content_created', 0) * 20 +
            r.get('tweet_engagements', 0) * 0.5 +
            d.get('reactions_received', 0) * 2 +
            r.get('quality_score', 0) * 50
        )
    
    def _calc_consistency_score(self, user: dict) -> float:
        """
        How consistent is the user over time
        
        Formula:
        consistency = active_days / total_days_since_join
        """
        d = user.get('discord', {})
        tenure = self._calc_tenure_days(user)
        if tenure == 0:
            return 0
        return min(d.get('active_days', 0) / tenure, 1.0)
    
    def _calc_tenure_days(self, user: dict) -> int:
        """Calculate days since joining"""
        from datetime import datetime
        join_date = user.get('discord', {}).get('join_date')
        if not join_date:
            return 0
        return (datetime.now() - join_date).days
    
    def fit_predict(self, users_data: list) -> dict:
        """
        Cluster users and return tier assignments
        
        Returns:
            {
                "user_id_1": {"tier": 3, "tier_name": "Platinum", ...},
                "user_id_2": {"tier": 1, "tier_name": "Silver", ...},
                ...
            }
        """
        df = self.prepare_features(users_data)
        scaled = self.scaler.fit_transform(df)
        
        # K-Means for tier assignment
        tier_labels = self.kmeans.fit_predict(scaled)
        
        # DBSCAN for outlier detection (suspicious activity)
        outlier_labels = self.dbscan.fit_predict(scaled)
        
        results = {}
        for i, user in enumerate(users_data):
            tier = tier_labels[i]
            is_outlier = outlier_labels[i] == -1
            
            results[user['user_id']] = {
                'tier': tier,
                'tier_name': self.TIERS[tier]['name'],
                'multiplier': self.TIERS[tier]['multiplier'],
                'color': self.TIERS[tier]['color'],
                'is_suspicious': is_outlier,
                'activity_score': df.iloc[i]['activity'],
                'value_score': df.iloc[i]['value'],
                'consistency_score': df.iloc[i]['consistency'],
            }
        
        return results
```

---

### 3.4 Reward Calculation

```python
# models/reward_calculator.py

class RewardCalculator:
    """
    Calculates fair token rewards based on clustering and value
    """
    
    def __init__(self, monthly_pool: float = 100000):
        """
        Args:
            monthly_pool: Total tokens available for monthly distribution
        """
        self.monthly_pool = monthly_pool
        
    def calculate_rewards(self, cluster_results: dict) -> dict:
        """
        Calculate token rewards for each user
        
        Algorithm:
        1. Calculate weighted value for each user:
           weighted_value = value_score * tier_multiplier * consistency_bonus
        2. Sum all weighted values
        3. Each user gets: (their_weighted / total_weighted) * pool
        
        Returns:
            {
                "user_id_1": {
                    "reward_tokens": 1500.00,
                    "tier": "Platinum",
                    "breakdown": {...}
                },
                ...
            }
        """
        # Step 1: Calculate weighted values
        weighted_values = {}
        total_weighted = 0
        
        for user_id, data in cluster_results.items():
            if data['is_suspicious']:
                # Flag for manual review, reduce reward
                multiplier = 0.1
            else:
                multiplier = data['multiplier']
            
            # Consistency bonus (up to 20% extra)
            consistency_bonus = 1 + (data['consistency_score'] * 0.2)
            
            weighted = data['value_score'] * multiplier * consistency_bonus
            weighted_values[user_id] = weighted
            total_weighted += weighted
        
        # Step 2: Distribute pool
        results = {}
        for user_id, weighted in weighted_values.items():
            if total_weighted > 0:
                share = weighted / total_weighted
                reward = self.monthly_pool * share
            else:
                reward = 0
            
            results[user_id] = {
                'reward_tokens': round(reward, 2),
                'tier': cluster_results[user_id]['tier_name'],
                'share_percentage': round(share * 100, 4),
                'weighted_value': round(weighted, 2),
                'is_flagged': cluster_results[user_id]['is_suspicious'],
            }
        
        return results
    
    def generate_payout_csv(self, rewards: dict, output_path: str):
        """Generate CSV for bulk token transfer"""
        import csv
        
        with open(output_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['wallet_address', 'amount', 'tier', 'flagged'])
            
            for user_id, data in rewards.items():
                # TODO: Lookup wallet from user_id
                wallet = "0x..."
                writer.writerow([
                    wallet, 
                    data['reward_tokens'],
                    data['tier'],
                    data['is_flagged']
                ])
```

---

### 3.5 Streamlit Dashboard

```python
# dashboard/app.py

import streamlit as st
import pandas as pd
import plotly.express as px
from models.user_clustering import UserClusteringEngine
from models.reward_calculator import RewardCalculator

st.set_page_config(
    page_title="Owlvest Token Rewards Dashboard",
    page_icon="🦉",
    layout="wide"
)

def main():
    st.title("🦉 Owlvest Token Allocation Dashboard")
    st.markdown("---")
    
    # Sidebar controls
    with st.sidebar:
        st.header("⚙️ Configuration")
        monthly_pool = st.number_input(
            "Monthly Token Pool", 
            value=100000, 
            step=10000
        )
        
        data_source = st.selectbox(
            "Data Source",
            ["Live API", "CSV Upload", "Demo Data"]
        )
        
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
    
    # Main content
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Users", "1,234")
    with col2:
        st.metric("Pool Size", f"{monthly_pool:,} OWL")
    with col3:
        st.metric("Avg Reward", f"{monthly_pool/1234:.0f} OWL")
    with col4:
        st.metric("Flagged Users", "12")
    
    st.markdown("---")
    
    # Tier Distribution
    st.subheader("📊 User Tier Distribution")
    # TODO: Add pie chart with tier breakdown
    
    # Leaderboard
    st.subheader("🏆 Top Contributors")
    # TODO: Add leaderboard table
    
    # Rewards Table
    st.subheader("💰 Reward Allocations")
    # TODO: Add searchable/sortable rewards table
    
    # Export Options
    st.subheader("📤 Export")
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "Download Payout CSV",
            data="wallet,amount,tier\n...",
            file_name="owlvest_rewards.csv"
        )
    with col2:
        st.download_button(
            "Download Full Report",
            data="...",
            file_name="owlvest_rewards_report.pdf"
        )

if __name__ == "__main__":
    main()
```

---

### 3.6 Data Integration APIs

```python
# integrations/data_collectors.py

class ZealyCollector:
    """Collect data from Zealy/Crew3 API"""
    
    def __init__(self, api_key: str):
        self.base_url = "https://api.zealy.io/v1"
        self.api_key = api_key
    
    def get_leaderboard(self, community_id: str) -> list:
        """Fetch community leaderboard"""
        pass
    
    def get_user_quests(self, user_id: str) -> list:
        """Fetch completed quests for a user"""
        pass


class DiscordCollector:
    """Collect data from Discord bot"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
    
    def get_user_stats(self, guild_id: str, user_id: str) -> dict:
        """Get user activity stats from Discord"""
        pass
    
    def get_guild_leaderboard(self, guild_id: str) -> list:
        """Get activity leaderboard"""
        pass


class TelegramCollector:
    """Collect data from Telegram bot"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
    
    def get_user_stats(self, chat_id: str, user_id: str) -> dict:
        """Get user activity in group"""
        pass
```

---

### 3.7 Database Schema

```sql
-- PostgreSQL Schema for Token Rewards

CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    wallet_address VARCHAR(42) UNIQUE,
    discord_id VARCHAR(20) UNIQUE,
    telegram_id VARCHAR(20),
    zealy_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE activity_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id),
    snapshot_date DATE NOT NULL,
    
    -- Activity metrics
    discord_messages INTEGER DEFAULT 0,
    telegram_messages INTEGER DEFAULT 0,
    zealy_xp INTEGER DEFAULT 0,
    raids_participated INTEGER DEFAULT 0,
    content_created INTEGER DEFAULT 0,
    
    -- Calculated scores
    activity_score DECIMAL(10,2),
    value_score DECIMAL(10,2),
    
    UNIQUE(user_id, snapshot_date)
);

CREATE TABLE reward_distributions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    total_pool DECIMAL(18,2),
    distributed_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',
    
    UNIQUE(period_start, period_end)
);

CREATE TABLE user_rewards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES user_profiles(id),
    distribution_id UUID REFERENCES reward_distributions(id),
    
    tier VARCHAR(20),
    tier_multiplier DECIMAL(3,2),
    weighted_value DECIMAL(10,2),
    share_percentage DECIMAL(8,6),
    reward_amount DECIMAL(18,2),
    
    is_flagged BOOLEAN DEFAULT FALSE,
    tx_hash VARCHAR(66),
    
    UNIQUE(user_id, distribution_id)
);

CREATE INDEX idx_rewards_user ON user_rewards(user_id);
CREATE INDEX idx_rewards_distribution ON user_rewards(distribution_id);
```

---

## 📁 Suggested Project Structure

```
Owlvest/
├── src/                          # React Frontend (existing)
├── Chatbot/                      # Module 1: AI Chatbot (complete)
│
├── scoring_engine/               # Module 2: SSE (NEW)
│   ├── api/
│   │   └── scoring_routes.py
│   ├── models/
│   │   ├── scoring_engine.py
│   │   └── scoring_engine_simple.py
│   ├── nlp/
│   │   └── pitch_analyzer.py
│   ├── data/
│   │   └── training_data/
│   ├── requirements.txt
│   └── README.md
│
├── token_rewards/                # Module 3: Rewards (NEW)
│   ├── dashboard/
│   │   └── app.py               # Streamlit dashboard
│   ├── models/
│   │   ├── user_clustering.py
│   │   └── reward_calculator.py
│   ├── integrations/
│   │   └── data_collectors.py
│   ├── data/
│   │   └── sample_users.json
│   ├── requirements.txt
│   └── README.md
│
└── docs/
    └── AI_MODULES_FRAMEWORK.md   # This document
```

---

## 🛠️ Tech Stack Summary

| Module | Technologies |
|--------|-------------|
| **Module 2: SSE** | Python, Flask, XGBoost/Scikit-learn, HuggingFace Transformers, pdfplumber |
| **Module 3: Rewards** | Python, Streamlit, Scikit-learn (K-Means/DBSCAN), Plotly, PostgreSQL |
| **Shared** | PostgreSQL/MongoDB, OpenAI API, Discord.py, python-telegram-bot |

---

## 📅 Development Timeline

```
Day 15 ─────────── Day 30 ─────────── Day 60 ─────────── Day 90
    │                  │                  │                  │
    ├─ SSE: Data       ├─ SSE: Model     ├─ SSE: Deploy    │
    │  Collection      │  Training       │  + API          │
    │                  │                  │                  │
    │                  ├─ Rewards:       ├─ Rewards:       ├─ Rewards:
    │                  │  Data Schema    │  Clustering     │  Dashboard
    │                  │                  │  + Calculator   │  + Deploy
```

---

## 📞 Contact & Handoff

- **Weekly Sync**: Every 7 days with Abdullah
- **GitHub**: Push updates regularly
- **Progress Logs**: Submit short logs weekly
- **Support**: Request frontend/backend help as needed

---

*This framework document was created to ensure smooth developer handoff. Update as implementation progresses.*
