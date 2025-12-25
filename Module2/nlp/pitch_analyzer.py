"""
Owlvest Pitch Deck Analyzer
============================
NLP-based analysis of pitch deck PDFs
Extracts: clarity, innovation, completeness scores
"""

import os
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
import numpy as np

# PDF processing
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

# NLP (optional - uses simple heuristics if not available)
try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False


@dataclass
class PitchAnalysisResult:
    """Result from pitch deck analysis"""
    clarity_score: float
    innovation_score: float
    completeness_score: float
    word_count: int
    page_count: int
    sections_found: List[str]
    sections_missing: List[str]
    key_strengths: List[str]
    concerns: List[str]
    summary: str


class PitchDeckAnalyzer:
    """
    Analyzes pitch deck PDFs using NLP techniques
    
    Scoring Criteria:
    - Clarity (0-1): Readability, structure, conciseness
    - Innovation (0-1): Uniqueness, differentiation claims
    - Completeness (0-1): Required sections present
    """
    
    # Required sections for a complete pitch deck
    REQUIRED_SECTIONS = [
        "problem",
        "solution", 
        "market",
        "business model",
        "team",
        "traction",
        "financials",
        "roadmap",
        "tokenomics",
        "competition"
    ]
    
    # Keywords indicating innovation/differentiation
    INNOVATION_KEYWORDS = [
        "first", "only", "unique", "novel", "patent", "proprietary",
        "breakthrough", "revolutionary", "disruptive", "innovative",
        "pioneering", "cutting-edge", "state-of-the-art", "next-gen"
    ]
    
    # Keywords indicating traction/validation
    TRACTION_KEYWORDS = [
        "users", "customers", "revenue", "growth", "partnership",
        "funded", "raised", "backed", "investor", "mou", "pilot",
        "launched", "live", "active", "monthly", "daily"
    ]
    
    def __init__(self, use_transformers: bool = False):
        """
        Initialize analyzer
        
        Args:
            use_transformers: Whether to use HuggingFace transformers
                              (slower but more accurate)
        """
        self.use_transformers = use_transformers and HAS_TRANSFORMERS
        
        if self.use_transformers:
            # Load summarization pipeline
            self.summarizer = pipeline(
                "summarization", 
                model="facebook/bart-large-cnn",
                max_length=150
            )
    
    def extract_text_from_pdf(self, pdf_path: str) -> tuple:
        """
        Extract text content from pitch deck PDF
        
        Returns:
            Tuple of (text, page_count)
        """
        if not pdfplumber:
            raise ImportError("pdfplumber is required. Install with: pip install pdfplumber")
        
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        text = ""
        page_count = 0
        
        with pdfplumber.open(pdf_path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
        
        return text.strip(), page_count
    
    def _calculate_readability(self, text: str) -> float:
        """
        Calculate Flesch-Kincaid readability score normalized to 0-1
        
        Higher score = more readable = better for pitch
        """
        # Count sentences
        sentences = len(re.findall(r'[.!?]+', text)) or 1
        
        # Count words
        words = text.split()
        word_count = len(words) or 1
        
        # Count syllables (simplified)
        def count_syllables(word):
            word = word.lower()
            syllables = 0
            vowels = "aeiouy"
            if word[0] in vowels:
                syllables += 1
            for i in range(1, len(word)):
                if word[i] in vowels and word[i-1] not in vowels:
                    syllables += 1
            if word.endswith("e"):
                syllables -= 1
            return max(syllables, 1)
        
        total_syllables = sum(count_syllables(w) for w in words if w.isalpha())
        
        # Flesch Reading Ease formula
        fre = 206.835 - (1.015 * (word_count / sentences)) - (84.6 * (total_syllables / word_count))
        
        # Normalize to 0-1 (FRE typically ranges 0-100, with 60-70 being ideal)
        # Pitch decks should aim for 50-70 range
        normalized = max(0, min(100, fre)) / 100
        
        return round(normalized, 3)
    
    def _calculate_structure_score(self, text: str) -> float:
        """
        Measure document structure quality
        
        Looks for: headings, bullet points, numbered lists, clear sections
        """
        lines = text.split('\n')
        total_lines = len(lines) or 1
        
        score = 0.5  # Base score
        
        # Check for section headings (ALL CAPS or Title Case short lines)
        headings = 0
        for line in lines:
            line = line.strip()
            if len(line) > 3 and len(line) < 50:
                if line.isupper() or (line.istitle() and len(line.split()) <= 5):
                    headings += 1
        
        heading_ratio = min(headings / 10, 1) * 0.2  # Max 0.2 bonus
        score += heading_ratio
        
        # Check for bullet points and lists
        bullets = len(re.findall(r'^[\s]*[•\-\*\d\.]+', text, re.MULTILINE))
        bullet_ratio = min(bullets / 20, 1) * 0.2
        score += bullet_ratio
        
        # Check average sentence length (shorter = clearer)
        sentences = re.split(r'[.!?]+', text)
        avg_sentence_len = np.mean([len(s.split()) for s in sentences if s.strip()])
        if 10 <= avg_sentence_len <= 20:
            score += 0.1
        
        return round(min(score, 1.0), 3)
    
    def analyze_clarity(self, text: str) -> float:
        """
        Measure overall clarity score
        
        Combines: readability + structure
        Returns: 0.0 to 1.0
        """
        readability = self._calculate_readability(text)
        structure = self._calculate_structure_score(text)
        
        # Weighted average
        clarity = (readability * 0.5) + (structure * 0.5)
        
        return round(clarity, 3)
    
    def analyze_innovation(self, text: str) -> float:
        """
        Measure innovation/uniqueness claims
        
        Based on: innovation keywords, differentiation language
        Returns: 0.0 to 1.0
        """
        text_lower = text.lower()
        word_count = len(text.split()) or 1
        
        # Count innovation keywords
        innovation_count = sum(
            1 for keyword in self.INNOVATION_KEYWORDS 
            if keyword in text_lower
        )
        
        # Normalize (max expected: ~5-10 in a good pitch)
        innovation_score = min(innovation_count / 8, 1.0)
        
        # Check for comparison language ("unlike", "compared to", "vs")
        comparison_patterns = [
            r'unlike\s+\w+', r'compared\s+to', r'vs\.?\s+\w+',
            r'better\s+than', r'faster\s+than', r'more\s+\w+\s+than'
        ]
        comparisons = sum(
            len(re.findall(p, text_lower)) 
            for p in comparison_patterns
        )
        comparison_bonus = min(comparisons / 5, 0.2)
        
        return round(min(innovation_score + comparison_bonus, 1.0), 3)
    
    def check_completeness(self, text: str) -> tuple:
        """
        Check if all required sections exist
        
        Returns:
            Tuple of (score, found_sections, missing_sections)
        """
        text_lower = text.lower()
        
        found = []
        missing = []
        
        for section in self.REQUIRED_SECTIONS:
            # Check for section name or related keywords
            if section in text_lower:
                found.append(section)
            else:
                # Check alternative phrasings
                alternatives = {
                    "problem": ["pain point", "challenge", "issue"],
                    "solution": ["product", "platform", "our approach"],
                    "market": ["tam", "sam", "market size", "opportunity"],
                    "business model": ["monetization", "revenue model", "pricing"],
                    "team": ["founders", "leadership", "about us"],
                    "traction": ["metrics", "growth", "users", "customers"],
                    "financials": ["projections", "funding", "use of funds"],
                    "roadmap": ["timeline", "milestones", "phases"],
                    "tokenomics": ["token", "allocation", "distribution"],
                    "competition": ["competitors", "landscape", "alternatives"]
                }
                
                found_alt = False
                for alt in alternatives.get(section, []):
                    if alt in text_lower:
                        found.append(section)
                        found_alt = True
                        break
                
                if not found_alt:
                    missing.append(section)
        
        score = len(found) / len(self.REQUIRED_SECTIONS)
        
        return round(score, 3), found, missing
    
    def identify_strengths_concerns(self, text: str) -> tuple:
        """
        Identify key strengths and potential concerns
        
        Returns:
            Tuple of (strengths, concerns)
        """
        text_lower = text.lower()
        strengths = []
        concerns = []
        
        # Check for traction indicators
        traction_count = sum(
            1 for kw in self.TRACTION_KEYWORDS 
            if kw in text_lower
        )
        if traction_count >= 5:
            strengths.append("Strong traction indicators")
        elif traction_count <= 2:
            concerns.append("Limited traction evidence")
        
        # Check for team credentials
        team_keywords = ["years experience", "ex-", "former", "phd", "mba", "founded"]
        team_creds = sum(1 for kw in team_keywords if kw in text_lower)
        if team_creds >= 3:
            strengths.append("Experienced team")
        
        # Check for partnerships/backers
        if any(kw in text_lower for kw in ["backed by", "partnership with", "strategic partner"]):
            strengths.append("Notable partnerships or backers")
        
        # Check for competitive differentiation
        if any(kw in text_lower for kw in ["only platform", "first mover", "proprietary"]):
            strengths.append("Clear competitive differentiation")
        else:
            concerns.append("Competitive differentiation unclear")
        
        # Check for regulatory concerns
        if any(kw in text_lower for kw in ["regulatory", "compliance", "licensed"]):
            strengths.append("Regulatory awareness")
        
        # Check for vague language (red flag)
        vague_count = sum(
            1 for phrase in ["will be", "plan to", "expect to", "intend to"] 
            if phrase in text_lower
        )
        if vague_count > 10:
            concerns.append("Heavy use of future tense (execution risk)")
        
        return strengths, concerns
    
    def generate_summary(self, text: str) -> str:
        """Generate a brief summary of the pitch deck"""
        
        if self.use_transformers and len(text) > 200:
            # Use BART for summarization
            try:
                # Limit input length
                input_text = text[:4000]
                summary = self.summarizer(
                    input_text, 
                    max_length=100, 
                    min_length=30,
                    do_sample=False
                )
                return summary[0]['summary_text']
            except:
                pass
        
        # Fallback: Extract first substantial paragraph
        paragraphs = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 100]
        if paragraphs:
            first_para = paragraphs[0][:300]
            if len(first_para) > 290:
                first_para = first_para[:first_para.rfind(' ')] + "..."
            return first_para
        
        return "Summary not available."
    
    def analyze(self, pdf_path: str) -> PitchAnalysisResult:
        """
        Full pitch deck analysis
        
        Args:
            pdf_path: Path to the pitch deck PDF
            
        Returns:
            PitchAnalysisResult with all scores and insights
        """
        # Extract text
        text, page_count = self.extract_text_from_pdf(pdf_path)
        word_count = len(text.split())
        
        # Analyze components
        clarity_score = self.analyze_clarity(text)
        innovation_score = self.analyze_innovation(text)
        completeness_score, sections_found, sections_missing = self.check_completeness(text)
        strengths, concerns = self.identify_strengths_concerns(text)
        summary = self.generate_summary(text)
        
        return PitchAnalysisResult(
            clarity_score=clarity_score,
            innovation_score=innovation_score,
            completeness_score=completeness_score,
            word_count=word_count,
            page_count=page_count,
            sections_found=sections_found,
            sections_missing=sections_missing,
            key_strengths=strengths,
            concerns=concerns,
            summary=summary
        )
    
    def analyze_text(self, text: str) -> PitchAnalysisResult:
        """
        Analyze pitch deck from raw text (for testing without PDF)
        """
        word_count = len(text.split())
        
        clarity_score = self.analyze_clarity(text)
        innovation_score = self.analyze_innovation(text)
        completeness_score, sections_found, sections_missing = self.check_completeness(text)
        strengths, concerns = self.identify_strengths_concerns(text)
        summary = self.generate_summary(text)
        
        return PitchAnalysisResult(
            clarity_score=clarity_score,
            innovation_score=innovation_score,
            completeness_score=completeness_score,
            word_count=word_count,
            page_count=0,
            sections_found=sections_found,
            sections_missing=sections_missing,
            key_strengths=strengths,
            concerns=concerns,
            summary=summary
        )


# Demo / Test
if __name__ == "__main__":
    # Sample pitch deck text for testing
    sample_text = """
    OWLVEST - The Tinder for Startup Investing
    
    PROBLEM
    Traditional startup investing is broken. Retail investors have no access to 
    early-stage deals, while quality startups struggle to find the right investors.
    The process is slow, opaque, and requires extensive networks.
    
    SOLUTION
    Owlvest is the first swipe-to-invest platform that connects verified startups 
    with everyday investors. Unlike traditional platforms, we use AI to match 
    investors with startups based on their interests, risk tolerance, and investment 
    history.
    
    MARKET OPPORTUNITY
    - TAM: $50B global startup investment market
    - SAM: $15B retail investor segment
    - SOM: $500M in first 3 years
    
    TRACTION
    - 15,000 monthly active users
    - $500K revenue in last quarter
    - 25% month-over-month growth
    - 200+ verified startups on platform
    - Partnership with major VC firm
    
    BUSINESS MODEL
    - 2% transaction fee on investments
    - Premium subscriptions for advanced features
    - SaaS model for startups seeking visibility
    
    TEAM
    - CEO: 10 years experience in fintech, ex-Goldman Sachs
    - CTO: Former Google engineer, PhD in Machine Learning
    - COO: Founded and sold 2 previous startups
    
    TOKENOMICS
    - Total Supply: 10 billion $OWL
    - Presale: 10% at $0.008
    - Team: 15% (24-month vesting)
    - Ecosystem: 25%
    
    ROADMAP
    Q1 2025: Platform launch, 50K users
    Q2 2025: Mobile app, 100K users
    Q3 2025: DAO governance, 250K users
    Q4 2025: Multi-chain expansion
    
    COMPETITION
    Compared to Republic and WeFunder, Owlvest offers:
    - First mobile-native experience
    - AI-powered matching (unique in market)
    - Web3 integration with token utility
    
    FINANCIALS
    - Seeking $2M seed round
    - Use of funds: 40% product, 35% marketing, 25% ops
    - Projected revenue: $5M by end of 2025
    """
    
    # Analyze
    analyzer = PitchDeckAnalyzer(use_transformers=False)
    result = analyzer.analyze_text(sample_text)
    
    print("\n" + "="*50)
    print("📄 OWLVEST PITCH DECK ANALYZER")
    print("="*50)
    
    print(f"\n📊 SCORES:")
    print(f"  Clarity:      {result.clarity_score:.0%}")
    print(f"  Innovation:   {result.innovation_score:.0%}")
    print(f"  Completeness: {result.completeness_score:.0%}")
    
    print(f"\n📈 STATS:")
    print(f"  Word Count:   {result.word_count}")
    print(f"  Pages:        {result.page_count or 'N/A (text input)'}")
    
    print(f"\n✅ SECTIONS FOUND ({len(result.sections_found)}):")
    for section in result.sections_found:
        print(f"  • {section.title()}")
    
    if result.sections_missing:
        print(f"\n❌ SECTIONS MISSING ({len(result.sections_missing)}):")
        for section in result.sections_missing:
            print(f"  • {section.title()}")
    
    print(f"\n💪 STRENGTHS:")
    for s in result.key_strengths:
        print(f"  • {s}")
    
    if result.concerns:
        print(f"\n⚠️ CONCERNS:")
        for c in result.concerns:
            print(f"  • {c}")
    
    print(f"\n📝 SUMMARY:")
    print(f"  {result.summary}")
    
    print("="*50)
