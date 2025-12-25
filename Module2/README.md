# Owlvest Startup Scoring Engine (Module 2)

AI-powered startup evaluation system that scores startups from 0-100 and assigns badges.

## 🏗️ Architecture

```
scoring_engine/
├── api/
│   └── routes.py          # Flask REST API
├── models/
│   └── scoring_engine.py  # XGBoost scoring model
├── nlp/
│   └── pitch_analyzer.py  # Pitch deck NLP analysis
└── requirements.txt
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd scoring_engine
pip install -r requirements.txt
```

### 2. Run the API Server
```bash
python api/routes.py
```

Server runs at `http://localhost:5001`

### 3. Test the Scoring Engine
```bash
python models/scoring_engine.py
```

## 📊 Scoring Components

| Component | Weight | Max Score |
|-----------|--------|-----------|
| Founder   | 30%    | 30 pts    |
| Traction  | 25%    | 25 pts    |
| Sector    | 20%    | 20 pts    |
| Compliance| 15%    | 15 pts    |
| Pitch     | 10%    | 10 pts    |

## 🏅 Badges

- ⭐ **Top Pick**: Score ≥ 85
- ✓ **Verified**: All compliance checks pass
- 🔥 **Trending**: Growth rate > 20%
- 🚀 **Rising Star**: Score ≥ 70 AND team ≥ 5
- 💎 **High Potential**: Sector trend > 0.8
- 🛡️ **Audited**: Audit completed

## 📡 API Endpoints

### Score a Startup
```http
POST /api/scoring/score
Content-Type: application/json

{
  "startup_id": "my_startup",
  "founder": { ... },
  "traction": { ... },
  "sector": { ... },
  "compliance": { ... },
  "pitch": { ... }
}
```

### Analyze Pitch Deck
```http
POST /api/scoring/analyze-pitch
Content-Type: application/json

{
  "text": "Full pitch deck content..."
}
```

## 🔧 Next Steps for Development

1. **Training Data**: Collect 500+ labeled startups for ML training
2. **Database**: Add PostgreSQL for score persistence
3. **Frontend**: Integrate with React components
4. **ML Enhancement**: Implement actual XGBoost training pipeline
