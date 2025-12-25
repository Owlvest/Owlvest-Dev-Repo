"""
Owlvest Scoring Engine API Routes
==================================
Flask REST API for startup scoring
"""

import os
from flask import Flask, Blueprint, request, jsonify
from flask_cors import CORS
from datetime import datetime
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.scoring_engine import StartupScoringEngine, StartupFeatures, ScoringResult
from nlp.pitch_analyzer import PitchDeckAnalyzer

# Create Flask app
app = Flask(__name__)
CORS(app, origins=["*"])

# Initialize engines
scoring_engine = StartupScoringEngine()
pitch_analyzer = PitchDeckAnalyzer(use_transformers=False)

# Blueprint for scoring routes
scoring_bp = Blueprint('scoring', __name__, url_prefix='/api/scoring')


@app.route('/')
def home():
    """API home page"""
    return jsonify({
        "service": "Owlvest Startup Scoring Engine",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "POST /api/scoring/score": "Score a single startup",
            "POST /api/scoring/batch": "Score multiple startups",
            "GET /api/scoring/<startup_id>": "Get existing score",
            "POST /api/scoring/analyze-pitch": "Analyze pitch deck text",
            "GET /api/scoring/badges": "Get badge definitions",
            "GET /api/scoring/health": "Health check"
        }
    })


@scoring_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_trained": scoring_engine.is_trained
    })


@scoring_bp.route('/badges', methods=['GET'])
def get_badges():
    """Return badge definitions and criteria"""
    return jsonify({
        "badges": scoring_engine.BADGE_DEFINITIONS,
        "tiers": {
            "Bronze": "0-39",
            "Silver": "40-59",
            "Gold": "60-74",
            "Platinum": "75-89",
            "Diamond": "90-100"
        }
    })


@scoring_bp.route('/score', methods=['POST'])
def score_startup():
    """
    Score a startup based on submitted data
    
    Request Body:
    {
        "startup_id": "abc123",
        "founder": {
            "experience_years": 8,
            "previous_exits": 1,
            "linkedin_score": 0.85,
            "team_size": 7,
            "advisors_count": 3,
            "education_tier": 1
        },
        "traction": {
            "monthly_active_users": 15000,
            "revenue_monthly": 25000,
            "growth_rate_monthly": 25,
            "funding_raised": 500000,
            "social_followers": 12000,
            "press_mentions": 5
        },
        "sector": {
            "sector_name": "DeFi",
            "market_size_usd": 50000000000,
            "sector_trend_score": 0.85,
            "competition_level": 3,
            "regulatory_risk": 3
        },
        "compliance": {
            "kyc_verified": true,
            "legal_entity_exists": true,
            "audit_completed": true,
            "token_registered": true,
            "terms_accepted": true
        },
        "pitch": {
            "clarity_score": 0.8,
            "innovation_score": 0.75,
            "completeness_score": 0.9
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        startup_id = data.get('startup_id', f"startup_{datetime.now().timestamp()}")
        
        # Extract nested data with defaults
        founder = data.get('founder', {})
        traction = data.get('traction', {})
        sector = data.get('sector', {})
        compliance = data.get('compliance', {})
        pitch = data.get('pitch', {})
        
        # Create StartupFeatures object
        features = StartupFeatures(
            # Founder
            experience_years=founder.get('experience_years', 0),
            previous_exits=founder.get('previous_exits', 0),
            linkedin_score=founder.get('linkedin_score', 0.5),
            team_size=founder.get('team_size', 1),
            advisors_count=founder.get('advisors_count', 0),
            education_tier=founder.get('education_tier', 2),
            
            # Traction
            monthly_active_users=traction.get('monthly_active_users', 0),
            revenue_monthly=traction.get('revenue_monthly', 0),
            growth_rate_monthly=traction.get('growth_rate_monthly', 0),
            funding_raised=traction.get('funding_raised', 0),
            social_followers=traction.get('social_followers', 0),
            press_mentions=traction.get('press_mentions', 0),
            
            # Sector
            sector_name=sector.get('sector_name', 'Other'),
            market_size_usd=sector.get('market_size_usd', 0),
            sector_trend_score=sector.get('sector_trend_score', 0.5),
            competition_level=sector.get('competition_level', 3),
            regulatory_risk=sector.get('regulatory_risk', 3),
            
            # Compliance
            kyc_verified=compliance.get('kyc_verified', False),
            legal_entity_exists=compliance.get('legal_entity_exists', False),
            audit_completed=compliance.get('audit_completed', False),
            token_registered=compliance.get('token_registered', False),
            terms_accepted=compliance.get('terms_accepted', False),
            
            # Pitch
            clarity_score=pitch.get('clarity_score', 0.5),
            innovation_score=pitch.get('innovation_score', 0.5),
            completeness_score=pitch.get('completeness_score', 0.5)
        )
        
        # Score the startup
        result = scoring_engine.score_startup(features, startup_id)
        
        return jsonify({
            "success": True,
            "result": {
                "startup_id": result.startup_id,
                "total_score": result.total_score,
                "tier": result.tier,
                "badges": result.badges,
                "is_verified": result.is_verified,
                "breakdown": result.breakdown,
                "confidence": result.confidence,
                "created_at": result.created_at
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@scoring_bp.route('/batch', methods=['POST'])
def batch_score():
    """
    Score multiple startups at once
    
    Request Body:
    {
        "startups": [
            { ... startup 1 data ... },
            { ... startup 2 data ... }
        ]
    }
    """
    try:
        data = request.get_json()
        startups = data.get('startups', [])
        
        if not startups:
            return jsonify({"error": "No startups provided"}), 400
        
        results = []
        for startup_data in startups:
            # Use the single score endpoint logic
            startup_id = startup_data.get('startup_id', f"startup_{len(results)}")
            
            founder = startup_data.get('founder', {})
            traction = startup_data.get('traction', {})
            sector = startup_data.get('sector', {})
            compliance = startup_data.get('compliance', {})
            pitch = startup_data.get('pitch', {})
            
            features = StartupFeatures(
                experience_years=founder.get('experience_years', 0),
                previous_exits=founder.get('previous_exits', 0),
                linkedin_score=founder.get('linkedin_score', 0.5),
                team_size=founder.get('team_size', 1),
                advisors_count=founder.get('advisors_count', 0),
                education_tier=founder.get('education_tier', 2),
                monthly_active_users=traction.get('monthly_active_users', 0),
                revenue_monthly=traction.get('revenue_monthly', 0),
                growth_rate_monthly=traction.get('growth_rate_monthly', 0),
                funding_raised=traction.get('funding_raised', 0),
                social_followers=traction.get('social_followers', 0),
                press_mentions=traction.get('press_mentions', 0),
                sector_name=sector.get('sector_name', 'Other'),
                market_size_usd=sector.get('market_size_usd', 0),
                sector_trend_score=sector.get('sector_trend_score', 0.5),
                competition_level=sector.get('competition_level', 3),
                regulatory_risk=sector.get('regulatory_risk', 3),
                kyc_verified=compliance.get('kyc_verified', False),
                legal_entity_exists=compliance.get('legal_entity_exists', False),
                audit_completed=compliance.get('audit_completed', False),
                token_registered=compliance.get('token_registered', False),
                terms_accepted=compliance.get('terms_accepted', False),
                clarity_score=pitch.get('clarity_score', 0.5),
                innovation_score=pitch.get('innovation_score', 0.5),
                completeness_score=pitch.get('completeness_score', 0.5)
            )
            
            result = scoring_engine.score_startup(features, startup_id)
            results.append({
                "startup_id": result.startup_id,
                "total_score": result.total_score,
                "tier": result.tier,
                "badges": result.badges
            })
        
        return jsonify({
            "success": True,
            "count": len(results),
            "results": results
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@scoring_bp.route('/analyze-pitch', methods=['POST'])
def analyze_pitch():
    """
    Analyze pitch deck text and return NLP scores
    
    Request Body:
    {
        "text": "Full pitch deck text content..."
    }
    
    OR for file upload:
    {
        "pdf_path": "/path/to/pitchdeck.pdf"
    }
    """
    try:
        data = request.get_json()
        
        text = data.get('text')
        pdf_path = data.get('pdf_path')
        
        if text:
            result = pitch_analyzer.analyze_text(text)
        elif pdf_path:
            result = pitch_analyzer.analyze(pdf_path)
        else:
            return jsonify({"error": "Provide 'text' or 'pdf_path'"}), 400
        
        return jsonify({
            "success": True,
            "analysis": {
                "clarity_score": result.clarity_score,
                "innovation_score": result.innovation_score,
                "completeness_score": result.completeness_score,
                "word_count": result.word_count,
                "page_count": result.page_count,
                "sections_found": result.sections_found,
                "sections_missing": result.sections_missing,
                "strengths": result.key_strengths,
                "concerns": result.concerns,
                "summary": result.summary
            }
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@scoring_bp.route('/<startup_id>', methods=['GET'])
def get_score(startup_id):
    """
    Retrieve existing score for a startup
    
    Note: In production, this would query a database
    """
    # TODO: Implement database lookup
    return jsonify({
        "success": False,
        "message": "Database integration pending. Scores are currently calculated on-demand.",
        "startup_id": startup_id
    }), 501


# Register blueprint
app.register_blueprint(scoring_bp)


# Run server
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_DEBUG', 'False') == 'True'
    
    print(f"\n🦉 Owlvest Scoring Engine API")
    print(f"   Running on http://localhost:{port}")
    print(f"   Debug mode: {debug}\n")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
