from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any, List

router = APIRouter()

# ---------------------------------------------------
# Incoming Model From Agents
# ---------------------------------------------------
class Signals(BaseModel):
    lead_id: int

    email: Dict[str, Any] = {}
    phone: Dict[str, Any] = {}
    name: Dict[str, Any] = {}
    company: Dict[str, Any] = {}
    message: Dict[str, Any] = {}


# ---------------------------------------------------
# Safe score extraction helper
# ---------------------------------------------------
def safe_score(value, default=0.5) -> float:
    """
    Ensure score is always a float between 0 and 1.
    Defaults to 0.5 if missing/invalid to avoid zeroing out leads.
    """
    if value is None:
        return default
    try:
        score = float(value)
        if score < 0: return 0.0
        if score > 1: return 1.0
        return score
    except:
        return default


# ---------------------------------------------------
# Risk Flag Detection
# ---------------------------------------------------
def detect_risk_flags(signals: Signals) -> List[str]:
    """
    Detect potential risk factors in the lead data.
    Returns a list of risk flag descriptions.
    """
    risk_flags = []
    
    # Email risks
    email_type = str(signals.email.get("type") or "").lower()
    if email_type in ["disposable", "spammy", "bot", "invalid"]:
        risk_flags.append(f"email_{email_type}")
    
    email_genuine = signals.email.get("is_likely_genuine", True)
    email_addr = str(signals.email.get("email") or "").lower()
    is_common = any(p in email_addr for p in ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com"])
    
    # Only flag as non-genuine if the score is extremely low AND it's not a common provider
    if not email_genuine and signals.email.get("score", 1.0) < 0.3 and not is_common:
        risk_flags.append("email_not_genuine")
    
    # Phone risks
    phone_valid = signals.phone.get("is_genuine", signals.phone.get("parsed_valid", True))
    if not phone_valid:
        risk_flags.append("phone_invalid")
    
    phone_type = str(signals.phone.get("type", "")).lower()
    if phone_type == "voip":
        risk_flags.append("phone_voip")
    
    # Name risks
    name_real = signals.name.get("is_real", True)
    if not name_real:
        risk_flags.append("name_suspicious")
    
    # Company risks
    company_exists = signals.company.get("is_real", True)
    if not company_exists:
        risk_flags.append("company_not_found")
    
    # NEW: Consistency and Verification risks
    v_score = safe_score(signals.company.get("verification_score"), 1.0)
    if v_score < 0.4:
        risk_flags.append("company_profile_low_trust")
    
    consistency = str(signals.company.get("consistency_check", "")).lower()
    if consistency == "fail":
        risk_flags.append("profile_inconsistent")
    elif consistency == "partial":
        risk_flags.append("profile_partially_consistent")
    
    # Message risks
    message_intent = str(signals.message.get("intent", "")).lower()
    if message_intent in ["spam", "irrelevant", "unclear"]:
        risk_flags.append(f"message_{message_intent}")
    
    return risk_flags


# ---------------------------------------------------
# Confidence Calculation
# ---------------------------------------------------
def calculate_confidence(signals: Signals, risk_flags: List[str]) -> float:
    """
    Calculate confidence level based on data completeness and quality.
    Returns a value between 0 and 1.
    """
    confidence = 1.0
    
    # Reduce confidence for missing data
    if not signals.email or signals.email.get("score", 0) == 0:
        confidence -= 0.15
    if not signals.phone or signals.phone.get("score", 0) == 0:
        confidence -= 0.10
    if not signals.company or signals.company.get("score", 0) == 0:
        confidence -= 0.15
    if not signals.message or signals.message.get("score", 0) == 0:
        confidence -= 0.10
    
    # Reduce confidence for each risk flag
    confidence -= len(risk_flags) * 0.05
    
    # NEW: Factor in verification score directly into confidence
    v_score = safe_score(signals.company.get("verification_score"), 1.0)
    if v_score < 0.4:
        # Multiplier effect but with a floor
        confidence *= max(0.2, v_score)
    
    return round(max(0.1, min(1.0, confidence)), 2)


# ---------------------------------------------------
# Industry and Company Analysis
# ---------------------------------------------------
HIGH_VALUE_INDUSTRIES = {
    "technology", "software", "saas", "fintech", "finance", 
    "healthcare", "biotech", "pharmaceutical", "enterprise",
    "consulting", "legal", "insurance", "real estate"
}

URGENCY_KEYWORDS = {
    "urgent", "asap", "immediately", "now", "today", "quickly",
    "deadline", "time-sensitive", "priority", "critical"
}

BUYING_INTENT_KEYWORDS = {
    "purchase", "buy", "pricing", "quote", "proposal", "demo",
    "trial", "subscription", "contract", "budget", "cost",
    "looking for", "need", "require", "interested in"
}


def analyze_industry_value(signals: Signals) -> float:
    """
    Analyze company industry and return value multiplier.
    Returns 0.0 to 0.15 bonus.
    """
    industry = str(signals.company.get("industry") or "").lower()
    
    for high_value in HIGH_VALUE_INDUSTRIES:
        if high_value in industry:
            return 0.10  # High-value industry bonus
    
    if industry and industry != "unknown" and industry != "none":
        return 0.05  # Any known industry gets small bonus
    
    return 0.0


def analyze_company_size(signals: Signals) -> float:
    """
    Analyze company size and return multiplier.
    Returns 0.0 to 0.10 bonus.
    """
    size = str(signals.company.get("size") or "").lower()
    
    if size == "large":
        return 0.10  # Enterprise clients are valuable
    elif size == "medium":
        return 0.07
    elif size == "small":
        return 0.03
    
    return 0.0


def analyze_message_intent(signals: Signals) -> dict:
    """
    Analyze message for buying intent and urgency using AI signals from Message Tool.
    """
    # Prefer AI scores from message tool if available
    ai_urgency = safe_score(signals.message.get("urgency", 0))
    ai_quality = safe_score(signals.message.get("quality", 0))
    intent_str = str(signals.message.get("intent", "")).lower()

    urgency_score = 0.0
    intent_score = 0.0
    
    # Use AI Urgency directly (cap at 0.12 bonus)
    if ai_urgency > 0.7:
        urgency_score = 0.12
    elif ai_urgency > 0.4:
        urgency_score = 0.06

    # Use AI Quality/Intent (cap at 0.15 bonus)
    if intent_str in ["buying", "quote", "pricing", "demo", "purchasing"]:
        intent_score = 0.15
    elif intent_str in ["interested", "support", "curious"]:
        intent_score = 0.08
    
    # Fallback: Keyword search if AI scores are missing
    if urgency_score == 0 and intent_score == 0:
        msg_val = signals.message.get("message") or ""
        message = str(msg_val).lower()
        
        # Check for urgency keywords
        urgency_count = sum(1 for keyword in URGENCY_KEYWORDS if keyword in message)
        if urgency_count > 0:
            urgency_score = min(0.08, urgency_count * 0.03)
        
        # Check for buying intent
        buying_count = sum(1 for keyword in BUYING_INTENT_KEYWORDS if keyword in message)
        if buying_count > 0:
            intent_score = min(0.10, buying_count * 0.04)

    return {
        "urgency_score": urgency_score,
        "intent_score": intent_score
    }


# ---------------------------------------------------
# Enhanced Weighted Score Logic with Multi-Factor Analysis
# ---------------------------------------------------
def calculate_score(signals: Signals, risk_flags: List[str]):
    """
    Calculate weighted score with:
    - Multi-factor analysis (industry, company size, intent)
    - Dynamic penalties for risk factors
    - Bonuses for high-quality signal combinations
    - More granular decision tiers
    """
    email_score = safe_score(signals.email.get("score"), 0.5)
    phone_score = safe_score(signals.phone.get("score"), 0.5)
    name_score = safe_score(signals.name.get("score"), 0.5)
    company_score = safe_score(signals.company.get("score"), 0.5)
    message_score = safe_score(signals.message.get("score"), 0.5)

    # Enhanced weights - company and email are most important
    weights = {
        "email": 0.28,
        "phone": 0.12,
        "name": 0.08,
        "company": 0.32,  # Increased company weight
        "message": 0.20,  # Increased message weight
    }

    base_score = (
        email_score * weights["email"]
        + phone_score * weights["phone"]
        + name_score * weights["name"]
        + company_score * weights["company"]
        + message_score * weights["message"]
    )

    # Industry and company analysis bonuses
    industry_bonus = analyze_industry_value(signals)
    size_bonus = analyze_company_size(signals)
    
    # Message intent analysis
    intent_analysis = analyze_message_intent(signals)
    urgency_bonus = intent_analysis["urgency_score"]
    buying_intent_bonus = intent_analysis["intent_score"]

    # Apply all bonuses
    total = base_score + industry_bonus + size_bonus + urgency_bonus + buying_intent_bonus
    
    # Enhanced risk penalty calculation
    # Critical risks (email/phone invalid) have higher penalty
    critical_risks = [r for r in risk_flags if any(x in r for x in ["invalid", "disposable", "bot", "spam"])]
    minor_risks = [r for r in risk_flags if r not in critical_risks]
    
    risk_penalty = (len(critical_risks) * 0.08) + (len(minor_risks) * 0.03)
    total -= risk_penalty
    
    # Combination bonuses for high-quality signals
    if buying_intent_bonus >= 0.10:
        total += 0.15  # MASSIVE boost for clear buying intent
        print(f"[BONUS] High Intent detected! Adding 0.15 to score.")

    if email_score >= 0.85 and company_score >= 0.85:
        total += 0.06  # Strong email + company combo
    elif email_score >= 0.75 and company_score >= 0.75:
        total += 0.03
    
    if message_score >= 0.80 and company_score >= 0.75:
        total += 0.04  # Clear intent from good company
    
    # Business email bonus (not personal)
    email_type = str(signals.email.get("type") or "").lower()
    if email_type == "business" and email_score >= 0.7:
        total += 0.05
    
    # Company verification bonus/penalty
    # Use the new verification_score from Company Agent
    v_score = safe_score(signals.company.get("verification_score", 0.5))
    if v_score >= 0.7:
        total += 0.10  # Verification bonus
    elif v_score < 0.2 and not signals.company.get("is_real", True):
        # Only penalize if we've searched AND it looks fake (no socials, no website)
        total -= 0.10  

    # Clamp to 0-1 range
    total = round(max(0.0, min(1.0, total)), 2)

    print(f"[SCORE] Aggregating ID {signals.lead_id} | Email: {email_score} | Phone: {phone_score} | Name: {name_score} | Co: {company_score} | Msg: {message_score} | TOTAL: {total}")

    # Enhanced multi-tier decision logic with stricter thresholds
    # REMOVED email_type == "business" requirement to allow strong personal leads to be HOT
    if total >= 0.70 and len(critical_risks) == 0:
        decision = "HOT"  # Immediate high-priority contact
    elif total >= 0.55 and len(critical_risks) == 0:
        decision = "QUALIFIED"  # Contact within 24 hours
    elif total >= 0.40 and len(critical_risks) <= 1:
        decision = "WARM"  # Contact within 48 hours.
    elif total >= 0.30:
        decision = "NURTURE"  # Add to nurture campaign
    elif total >= 0.20:
        decision = "REVIEW"  # Manual review needed
    else:
        decision = "NOT_QUALIFIED"  # Reject

    return total, decision


# ---------------------------------------------------
# AGGREGATOR ENDPOINT
# ---------------------------------------------------
@router.post("/tools/aggregate")
def aggregate(signals: Signals):
    """
    Enhanced aggregation with risk detection and confidence scoring.
    """
    try:
        print(f"[AGGREGATE] Processing Lead ID: {signals.lead_id}")
        
        # Detect risk flags
        risk_flags = detect_risk_flags(signals)
        
        # Calculate confidence
        confidence = calculate_confidence(signals, risk_flags)
        
        # Calculate score and decision
        total_score, decision = calculate_score(signals, risk_flags)

        return {
            "lead_id": signals.lead_id,
            "total_score": total_score,
            "decision": decision,
            "confidence": confidence,
            "risk_flags": risk_flags,

            # Raw component scores for debugging
            "email_score": safe_score(signals.email.get("score")),
            "phone_score": safe_score(signals.phone.get("score")),
            "name_score": safe_score(signals.name.get("score")),
            "company_score": safe_score(signals.company.get("score")),
            "message_score": safe_score(signals.message.get("score")),
            
            # Additional context
            "email_type": str(signals.email.get("type", "unknown")),
            "company_exists": bool(signals.company.get("is_real", False)),
            "company_verification": safe_score(signals.company.get("verification_score", 0.0)),
            "consistency": str(signals.company.get("consistency_check", "Unknown")),
            "message_intent": str(signals.message.get("intent", "unknown")),
        }
    except Exception as e:
        print(f"[ERROR] Aggregator Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "lead_id": signals.lead_id,
            "total_score": 0.5,
            "decision": "REVIEW",
            "confidence": 0.3,
            "risk_flags": ["aggregator_error"],
            "error": str(e)
        }



