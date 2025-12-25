# Owlvest Token Allocation & Reward Predictor (Module 3)

Community reward system using ML clustering to fairly distribute tokens.

## 🏗️ Architecture

```
token_rewards/
├── dashboard/
│   └── app.py              # Streamlit dashboard
├── models/
│   ├── user_clustering.py  # K-Means/DBSCAN clustering
│   └── reward_calculator.py # Reward distribution logic
├── integrations/
│   └── data_collectors.py  # Zealy, Discord, Telegram APIs
└── requirements.txt
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd token_rewards
pip install -r requirements.txt
```

### 2. Run the Dashboard
```bash
streamlit run dashboard/app.py
```

Dashboard runs at `http://localhost:8501`

### 3. Test the Clustering Engine
```bash
python models/user_clustering.py
```

## 📊 Tier System

| Tier     | Multiplier | Color    | Percentile |
|----------|------------|----------|------------|
| Diamond  | 5.0x       | #B9F2FF  | Top 5%     |
| Platinum | 3.0x       | #E5E4E2  | Top 20%    |
| Gold     | 2.0x       | #FFD700  | Top 40%    |
| Silver   | 1.5x       | #C0C0C0  | Top 70%    |
| Bronze   | 1.0x       | #CD7F32  | Rest       |

## 📈 Scoring Formulas

### Activity Score
```
activity = (discord_msgs × 1) + (telegram_msgs × 0.8) + 
           (zealy_xp × 0.1) + (raids × 5) + (voice_mins × 0.5)
```

### Value Score
```
value = (invites × 10) + (content × 20) + (engagements × 0.5) +
        (reactions_received × 2) + (quality × 50) + (referrals × 15)
```

### Reward Calculation
```
weighted_value = value_score × tier_multiplier × (1 + consistency × 0.2)
reward = (user_weighted / total_weighted) × monthly_pool
```

## 🛡️ Bot Detection

Uses DBSCAN clustering to detect:
- Unusual activity patterns
- Bot-like behavior
- Suspicious engagement ratios

Flagged users receive 10% of normal rewards pending manual review.

## 📤 Dashboard Features

- 📊 Tier distribution pie chart
- 💰 Reward breakdown by tier
- 📈 Activity vs Value scatter plot
- 🏆 Top contributor leaderboard
- ⬇️ CSV export for batch payouts

## 🔧 Next Steps for Development

1. **API Integration**: Connect to live Zealy, Discord, Telegram data
2. **Database**: Store historical snapshots in PostgreSQL
3. **Automation**: Schedule monthly reward calculations
4. **Notifications**: Discord/Telegram bot for reward announcements
