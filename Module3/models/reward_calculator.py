"""
Owlvest Token Reward Calculator
================================
Calculate fair token rewards based on clustering results
"""

import csv
import json
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import numpy as np


@dataclass
class RewardAllocation:
    """Token reward allocation for a single user"""
    user_id: str
    wallet_address: Optional[str]
    tier: str
    tier_multiplier: float
    weighted_value: float
    share_percentage: float
    reward_tokens: float
    is_flagged: bool
    notes: str = ""


@dataclass
class DistributionSummary:
    """Summary of a reward distribution"""
    period_start: str
    period_end: str
    total_pool: float
    total_distributed: float
    total_recipients: int
    flagged_count: int
    tier_breakdown: Dict[str, Dict]
    created_at: str


class RewardCalculator:
    """
    Calculates fair token rewards based on user clustering
    
    Algorithm:
    1. Calculate weighted value: value_score * tier_multiplier * consistency_bonus
    2. Sum all weighted values
    3. Each user gets: (their_weighted / total_weighted) * pool
    4. Flagged users get reduced rewards (requires manual review)
    """
    
    def __init__(self, 
                 monthly_pool: float = 100000,
                 flagged_multiplier: float = 0.1,
                 min_reward: float = 10):
        """
        Initialize reward calculator
        
        Args:
            monthly_pool: Total tokens to distribute
            flagged_multiplier: Multiplier for suspicious users (0.1 = 10%)
            min_reward: Minimum reward to receive (filters dust)
        """
        self.monthly_pool = monthly_pool
        self.flagged_multiplier = flagged_multiplier
        self.min_reward = min_reward
    
    def calculate_rewards(self, 
                          cluster_results: Dict,
                          wallet_lookup: Optional[Dict[str, str]] = None) -> Dict[str, RewardAllocation]:
        """
        Calculate token rewards for each user
        
        Args:
            cluster_results: Dict of user_id -> ClusterResult from clustering engine
            wallet_lookup: Optional dict of user_id -> wallet_address
            
        Returns:
            Dict of user_id -> RewardAllocation
        """
        wallet_lookup = wallet_lookup or {}
        
        # Step 1: Calculate weighted values
        weighted_values = {}
        total_weighted = 0
        
        for user_id, data in cluster_results.items():
            # Handle dict or dataclass
            if hasattr(data, 'is_suspicious'):
                is_suspicious = data.is_suspicious
                multiplier = data.multiplier
                value_score = data.value_score
                consistency = data.consistency_score
                tier_name = data.tier_name
            else:
                is_suspicious = data.get('is_suspicious', False)
                multiplier = data.get('multiplier', 1.0)
                value_score = data.get('value_score', 0)
                consistency = data.get('consistency_score', 0)
                tier_name = data.get('tier_name', 'Bronze')
            
            # Reduce multiplier for flagged users
            if is_suspicious:
                effective_multiplier = multiplier * self.flagged_multiplier
            else:
                effective_multiplier = multiplier
            
            # Consistency bonus (up to 20% extra)
            consistency_bonus = 1 + (consistency * 0.2)
            
            # Calculate weighted value
            weighted = value_score * effective_multiplier * consistency_bonus
            
            weighted_values[user_id] = {
                'weighted': weighted,
                'tier_name': tier_name,
                'multiplier': multiplier,
                'is_suspicious': is_suspicious
            }
            total_weighted += weighted
        
        # Step 2: Distribute pool proportionally
        allocations = {}
        
        for user_id, data in weighted_values.items():
            if total_weighted > 0:
                share = data['weighted'] / total_weighted
                reward = self.monthly_pool * share
            else:
                share = 0
                reward = 0
            
            # Apply minimum threshold
            if reward < self.min_reward:
                reward = 0
                share = 0
            
            # Get wallet address
            wallet = wallet_lookup.get(user_id)
            if not wallet and hasattr(cluster_results.get(user_id), 'wallet_address'):
                wallet = cluster_results[user_id].wallet_address
            
            # Create notes
            notes = []
            if data['is_suspicious']:
                notes.append("FLAGGED: Requires manual review")
            if reward == 0:
                notes.append("Below minimum threshold")
            
            allocations[user_id] = RewardAllocation(
                user_id=user_id,
                wallet_address=wallet,
                tier=data['tier_name'],
                tier_multiplier=data['multiplier'],
                weighted_value=round(data['weighted'], 2),
                share_percentage=round(share * 100, 4),
                reward_tokens=round(reward, 2),
                is_flagged=data['is_suspicious'],
                notes="; ".join(notes)
            )
        
        return allocations
    
    def generate_distribution_summary(self, 
                                       allocations: Dict[str, RewardAllocation],
                                       period_start: str = None,
                                       period_end: str = None) -> DistributionSummary:
        """Generate summary statistics for a distribution"""
        
        period_start = period_start or datetime.now().replace(day=1).strftime("%Y-%m-%d")
        period_end = period_end or datetime.now().strftime("%Y-%m-%d")
        
        # Calculate totals
        total_distributed = sum(a.reward_tokens for a in allocations.values())
        recipients = sum(1 for a in allocations.values() if a.reward_tokens > 0)
        flagged = sum(1 for a in allocations.values() if a.is_flagged)
        
        # Tier breakdown
        tier_breakdown = {}
        for allocation in allocations.values():
            tier = allocation.tier
            if tier not in tier_breakdown:
                tier_breakdown[tier] = {
                    'count': 0,
                    'total_tokens': 0,
                    'avg_tokens': 0,
                    'flagged': 0
                }
            
            tier_breakdown[tier]['count'] += 1
            tier_breakdown[tier]['total_tokens'] += allocation.reward_tokens
            if allocation.is_flagged:
                tier_breakdown[tier]['flagged'] += 1
        
        # Calculate averages
        for tier in tier_breakdown:
            if tier_breakdown[tier]['count'] > 0:
                tier_breakdown[tier]['avg_tokens'] = round(
                    tier_breakdown[tier]['total_tokens'] / tier_breakdown[tier]['count'], 2
                )
            tier_breakdown[tier]['total_tokens'] = round(tier_breakdown[tier]['total_tokens'], 2)
        
        return DistributionSummary(
            period_start=period_start,
            period_end=period_end,
            total_pool=self.monthly_pool,
            total_distributed=round(total_distributed, 2),
            total_recipients=recipients,
            flagged_count=flagged,
            tier_breakdown=tier_breakdown,
            created_at=datetime.now().isoformat()
        )
    
    def generate_payout_csv(self, 
                            allocations: Dict[str, RewardAllocation],
                            output_path: str,
                            include_flagged: bool = False):
        """
        Generate CSV file for bulk token transfer
        
        Args:
            allocations: Dict of user allocations
            output_path: Path to save CSV
            include_flagged: Whether to include flagged users
        """
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'wallet_address', 
                'amount', 
                'tier', 
                'user_id', 
                'flagged',
                'notes'
            ])
            
            for user_id, allocation in allocations.items():
                # Skip if no wallet or no reward
                if not allocation.wallet_address:
                    continue
                if allocation.reward_tokens <= 0:
                    continue
                if allocation.is_flagged and not include_flagged:
                    continue
                
                writer.writerow([
                    allocation.wallet_address,
                    allocation.reward_tokens,
                    allocation.tier,
                    allocation.user_id,
                    allocation.is_flagged,
                    allocation.notes
                ])
        
        print(f"✓ Payout CSV saved to: {output_path}")
    
    def generate_report_json(self,
                              allocations: Dict[str, RewardAllocation],
                              summary: DistributionSummary,
                              output_path: str):
        """Generate full JSON report"""
        report = {
            'summary': asdict(summary),
            'allocations': {
                user_id: asdict(alloc) 
                for user_id, alloc in allocations.items()
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"✓ Report saved to: {output_path}")


# Demo / Test
if __name__ == "__main__":
    # Sample clustering results (simulated from ClusterResult)
    sample_results = {
        "user_001": {
            "tier_name": "Diamond",
            "multiplier": 5.0,
            "value_score": 850.5,
            "consistency_score": 0.9,
            "is_suspicious": False,
            "wallet_address": "0x1234567890abcdef1234567890abcdef12345678"
        },
        "user_002": {
            "tier_name": "Platinum",
            "multiplier": 3.0,
            "value_score": 520.3,
            "consistency_score": 0.7,
            "is_suspicious": False,
            "wallet_address": "0xabcdef1234567890abcdef1234567890abcdef12"
        },
        "user_003": {
            "tier_name": "Gold",
            "multiplier": 2.0,
            "value_score": 320.0,
            "consistency_score": 0.6,
            "is_suspicious": False,
            "wallet_address": "0xfedcba0987654321fedcba0987654321fedcba09"
        },
        "user_004": {
            "tier_name": "Silver",
            "multiplier": 1.5,
            "value_score": 890.0,  # High value but flagged!
            "consistency_score": 0.95,
            "is_suspicious": True,  # Bot/suspicious activity
            "wallet_address": "0x0000111122223333444455556666777788889999"
        },
        "user_005": {
            "tier_name": "Bronze",
            "multiplier": 1.0,
            "value_score": 45.2,
            "consistency_score": 0.3,
            "is_suspicious": False,
            "wallet_address": "0xaaaa111122223333444455556666777788889999"
        },
    }
    
    # Calculate rewards
    calculator = RewardCalculator(monthly_pool=100000)
    allocations = calculator.calculate_rewards(sample_results)
    summary = calculator.generate_distribution_summary(allocations)
    
    # Print results
    print("\n" + "="*70)
    print("🦉 OWLVEST TOKEN REWARD CALCULATOR")
    print("="*70)
    
    print(f"\n📅 PERIOD: {summary.period_start} to {summary.period_end}")
    print(f"💰 POOL: {summary.total_pool:,.0f} OWL")
    print(f"📤 DISTRIBUTED: {summary.total_distributed:,.2f} OWL")
    print(f"👥 RECIPIENTS: {summary.total_recipients}")
    print(f"⚠️ FLAGGED: {summary.flagged_count}")
    
    print("\n📊 TIER BREAKDOWN:")
    print("-"*70)
    for tier, stats in summary.tier_breakdown.items():
        print(f"  {tier:10} | Users: {stats['count']:3} | "
              f"Total: {stats['total_tokens']:10,.2f} OWL | "
              f"Avg: {stats['avg_tokens']:8,.2f} OWL")
    
    print("\n💸 INDIVIDUAL ALLOCATIONS:")
    print("-"*70)
    sorted_allocs = sorted(allocations.values(), key=lambda x: x.reward_tokens, reverse=True)
    for alloc in sorted_allocs:
        flag = "⚠️" if alloc.is_flagged else "  "
        print(f"  {flag} {alloc.user_id:12} | {alloc.tier:8} | "
              f"{alloc.share_percentage:6.2f}% | {alloc.reward_tokens:10,.2f} OWL")
        if alloc.notes:
            print(f"      Note: {alloc.notes}")
    
    print("="*70)
