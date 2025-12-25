"""
Owlvest Token Rewards Dashboard
================================
Streamlit app for visualizing community rewards
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import sys
import os

# Add parent to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our modules (with fallback for demo data)
try:
    from models.user_clustering import UserClusteringEngine, UserActivity
    from models.reward_calculator import RewardCalculator
    MODULES_AVAILABLE = True
except ImportError:
    MODULES_AVAILABLE = False


# Page config
st.set_page_config(
    page_title="Owlvest Token Rewards",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 10px;
        padding: 20px;
        color: white;
    }
    .tier-badge {
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: 600;
        color: white;
    }
    .stDataFrame {
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)


def generate_demo_data():
    """Generate demo data for testing"""
    import random
    
    tiers = ['Bronze', 'Silver', 'Gold', 'Platinum', 'Diamond']
    tier_colors = ['#CD7F32', '#C0C0C0', '#FFD700', '#E5E4E2', '#B9F2FF']
    tier_multipliers = [1.0, 1.5, 2.0, 3.0, 5.0]
    tier_weights = [0.35, 0.30, 0.20, 0.10, 0.05]  # Distribution
    
    users = []
    for i in range(100):
        tier_idx = random.choices(range(5), weights=tier_weights)[0]
        is_flagged = random.random() > 0.95
        
        base_value = (tier_idx + 1) * 100
        value_score = base_value + random.uniform(-50, 150)
        activity_score = base_value * 0.8 + random.uniform(-30, 100)
        
        users.append({
            'user_id': f'user_{i+1:03d}',
            'wallet': f'0x{random.randbytes(20).hex()[:40]}',
            'tier': tiers[tier_idx],
            'tier_color': tier_colors[tier_idx],
            'multiplier': tier_multipliers[tier_idx],
            'value_score': max(0, value_score),
            'activity_score': max(0, activity_score),
            'consistency': random.uniform(0.2, 1.0),
            'is_flagged': is_flagged,
            'discord_msgs': int(activity_score * random.uniform(0.5, 2)),
            'zealy_xp': int(value_score * random.uniform(5, 15)),
            'raids': int(random.uniform(0, 30)),
        })
    
    return pd.DataFrame(users)


def calculate_rewards_demo(df: pd.DataFrame, pool: float) -> pd.DataFrame:
    """Calculate rewards for demo data"""
    # Weighted value
    df['weighted_value'] = df['value_score'] * df['multiplier'] * (1 + df['consistency'] * 0.2)
    
    # Reduce flagged users
    df.loc[df['is_flagged'], 'weighted_value'] *= 0.1
    
    total_weighted = df['weighted_value'].sum()
    
    # Calculate rewards
    if total_weighted > 0:
        df['share_pct'] = (df['weighted_value'] / total_weighted) * 100
        df['reward_tokens'] = (df['weighted_value'] / total_weighted) * pool
    else:
        df['share_pct'] = 0
        df['reward_tokens'] = 0
    
    return df


def main():
    # Header
    st.markdown('<p class="main-header">🦉 Owlvest Token Rewards Dashboard</p>', unsafe_allow_html=True)
    st.markdown("Community reward allocation and analytics")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        monthly_pool = st.number_input(
            "Monthly Token Pool (OWL)",
            min_value=1000,
            max_value=10000000,
            value=100000,
            step=10000,
            help="Total tokens to distribute this month"
        )
        
        st.markdown("---")
        
        data_source = st.radio(
            "Data Source",
            ["Demo Data", "Upload CSV", "Live API"],
            help="Choose data source for analysis"
        )
        
        if data_source == "Upload CSV":
            uploaded_file = st.file_uploader("Upload user data CSV", type=['csv'])
        
        st.markdown("---")
        
        # Filters
        st.subheader("🔍 Filters")
        show_flagged = st.checkbox("Include flagged users", value=True)
        min_reward = st.slider("Minimum reward (OWL)", 0, 100, 10)
        
        st.markdown("---")
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    # Load data
    if data_source == "Demo Data":
        df = generate_demo_data()
    elif data_source == "Upload CSV" and 'uploaded_file' in dir() and uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        df = generate_demo_data()  # Fallback
    
    # Calculate rewards
    df = calculate_rewards_demo(df, monthly_pool)
    
    # Apply filters
    if not show_flagged:
        df = df[~df['is_flagged']]
    df = df[df['reward_tokens'] >= min_reward]
    
    # KPI Row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Total Users",
            f"{len(df):,}",
            delta=f"+{int(len(df)*0.05)}" if len(df) > 0 else None,
            help="Total eligible users"
        )
    
    with col2:
        st.metric(
            "Pool Size",
            f"{monthly_pool:,.0f} OWL",
            help="Total tokens for distribution"
        )
    
    with col3:
        avg_reward = df['reward_tokens'].mean() if len(df) > 0 else 0
        st.metric(
            "Avg Reward",
            f"{avg_reward:,.1f} OWL",
            help="Average reward per user"
        )
    
    with col4:
        flagged_count = df['is_flagged'].sum() if 'is_flagged' in df.columns else 0
        st.metric(
            "Flagged Users",
            flagged_count,
            delta="-2" if flagged_count > 0 else None,
            delta_color="inverse",
            help="Users flagged for suspicious activity"
        )
    
    with col5:
        total_distributed = df['reward_tokens'].sum()
        st.metric(
            "To Distribute",
            f"{total_distributed:,.0f} OWL",
            help="Actual tokens to be distributed"
        )
    
    st.markdown("---")
    
    # Charts Row
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("📊 Tier Distribution")
        
        tier_counts = df.groupby('tier').agg({
            'user_id': 'count',
            'reward_tokens': 'sum'
        }).reset_index()
        tier_counts.columns = ['Tier', 'Users', 'Total Rewards']
        
        # Order tiers
        tier_order = ['Diamond', 'Platinum', 'Gold', 'Silver', 'Bronze']
        tier_counts['Tier'] = pd.Categorical(tier_counts['Tier'], categories=tier_order, ordered=True)
        tier_counts = tier_counts.sort_values('Tier')
        
        fig_pie = px.pie(
            tier_counts,
            values='Users',
            names='Tier',
            color='Tier',
            color_discrete_map={
                'Diamond': '#B9F2FF',
                'Platinum': '#E5E4E2',
                'Gold': '#FFD700',
                'Silver': '#C0C0C0',
                'Bronze': '#CD7F32'
            },
            hole=0.4
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        fig_pie.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col_right:
        st.subheader("💰 Reward by Tier")
        
        fig_bar = px.bar(
            tier_counts,
            x='Tier',
            y='Total Rewards',
            color='Tier',
            color_discrete_map={
                'Diamond': '#B9F2FF',
                'Platinum': '#E5E4E2',
                'Gold': '#FFD700',
                'Silver': '#C0C0C0',
                'Bronze': '#CD7F32'
            },
            text='Total Rewards'
        )
        fig_bar.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
        fig_bar.update_layout(showlegend=False, xaxis_title='', yaxis_title='OWL Tokens')
        st.plotly_chart(fig_bar, use_container_width=True)
    
    st.markdown("---")
    
    # Activity vs Value Scatter
    st.subheader("📈 Activity vs Value Analysis")
    
    fig_scatter = px.scatter(
        df,
        x='activity_score',
        y='value_score',
        color='tier',
        size='reward_tokens',
        hover_data=['user_id', 'reward_tokens', 'is_flagged'],
        color_discrete_map={
            'Diamond': '#B9F2FF',
            'Platinum': '#E5E4E2',
            'Gold': '#FFD700',
            'Silver': '#C0C0C0',
            'Bronze': '#CD7F32'
        },
        labels={
            'activity_score': 'Activity Score',
            'value_score': 'Value Score',
            'tier': 'Tier'
        }
    )
    fig_scatter.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    st.markdown("---")
    
    # Leaderboard and Table
    col_left2, col_right2 = st.columns([1, 2])
    
    with col_left2:
        st.subheader("🏆 Top 10 Contributors")
        
        top_10 = df.nlargest(10, 'reward_tokens')[['user_id', 'tier', 'reward_tokens', 'is_flagged']]
        
        for idx, row in top_10.iterrows():
            tier_colors = {
                'Diamond': '#B9F2FF', 'Platinum': '#E5E4E2', 
                'Gold': '#FFD700', 'Silver': '#C0C0C0', 'Bronze': '#CD7F32'
            }
            color = tier_colors.get(row['tier'], '#666')
            flag = "⚠️ " if row['is_flagged'] else ""
            
            st.markdown(
                f"""<div style="padding: 8px; margin: 4px 0; background: linear-gradient(90deg, {color}33, transparent); 
                    border-left: 4px solid {color}; border-radius: 4px;">
                    {flag}<strong>{row['user_id']}</strong> 
                    <span style="float: right;">{row['reward_tokens']:,.1f} OWL</span>
                </div>""",
                unsafe_allow_html=True
            )
    
    with col_right2:
        st.subheader("📋 All Allocations")
        
        # Prepare display table
        display_df = df[[
            'user_id', 'tier', 'value_score', 'activity_score', 
            'consistency', 'share_pct', 'reward_tokens', 'is_flagged'
        ]].copy()
        
        display_df.columns = [
            'User ID', 'Tier', 'Value', 'Activity', 
            'Consistency', 'Share %', 'Reward (OWL)', 'Flagged'
        ]
        
        display_df = display_df.round({
            'Value': 1, 'Activity': 1, 'Consistency': 2, 
            'Share %': 3, 'Reward (OWL)': 2
        })
        
        display_df = display_df.sort_values('Reward (OWL)', ascending=False)
        
        st.dataframe(
            display_df,
            use_container_width=True,
            height=400,
            hide_index=True
        )
    
    st.markdown("---")
    
    # Export Section
    st.subheader("📤 Export Data")
    
    col_exp1, col_exp2, col_exp3 = st.columns(3)
    
    with col_exp1:
        csv_data = df[['wallet', 'reward_tokens', 'tier', 'user_id', 'is_flagged']].to_csv(index=False)
        st.download_button(
            "⬇️ Download Payout CSV",
            csv_data,
            file_name=f"owlvest_rewards_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col_exp2:
        report = {
            'summary': {
                'period': datetime.now().strftime('%Y-%m'),
                'pool': monthly_pool,
                'distributed': float(total_distributed),
                'recipients': len(df),
                'flagged': int(flagged_count)
            },
            'tier_breakdown': tier_counts.to_dict('records')
        }
        st.download_button(
            "⬇️ Download Report JSON",
            json.dumps(report, indent=2),
            file_name=f"owlvest_report_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with col_exp3:
        full_csv = df.to_csv(index=False)
        st.download_button(
            "⬇️ Download Full Data",
            full_csv,
            file_name=f"owlvest_full_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<center style='color: #666;'>Powered by Owlvest AI • Module 3: Token Allocation System</center>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
