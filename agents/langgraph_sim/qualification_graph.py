# qualification_graph.py

def run_qualification(payload: dict):
    """
    Simple AI-style logic to qualify leads automatically.
    """

    name = payload.get("name")
    company = payload.get("company")
    # message contains the full form narrative including budget, timeline, etc.
    message = payload.get("message", "") or ""

    # ----------------------------------------
    # ACTUAL LLM QUALIFICATION (Llama-3 via Groq)
    # ----------------------------------------
    import os
    import json
    from groq import Groq
    
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    prompt = f"""
    You are an expert Sales Development Representative (SDR). Your job is to strictly qualify this inbound lead.
    
    Analyze the following lead data:
    Name: {name}
    Company: {company}
    Details: 
    {message}

    Qualify this lead into one of these 4 Tiers:
    1. HOT (High Budget $50k+, Urgent Timeline, Decision Maker) - MUST have high budget.
    2. QUALIFIED (Good budget $10k-50k, standard timeline)
    3. WARM (Low budget <$10k but good profile, or early stage)
    4. NURTURE (No budget, just browsing, student, or low intent)

    CRITICAL RULES:
    - If Budget is "< $10k", the Max Tier is WARM. Never HOT.
    - If Budget is "No Budget", the Tier must be NURTURE.
    - High Urgency (ASAP) alone does not make it HOT if budget is low.

    Assign a score (0.0 to 1.0) and a confidence level (0.0 to 1.0).

    Output ONLY valid JSON in this format:
    {{
        "decision": "HOT | QUALIFIED | WARM | NURTURE",
        "score": 0.85,
        "confidence": 0.9,
        "reason": "Short explanation..."
    }}
    """

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        
        raw_content = response.choices[0].message.content.strip()
        
        # Safe JSON parsing
        try:
            result = json.loads(raw_content)
        except:
            json_str = raw_content[raw_content.index("{"): raw_content.rindex("}") + 1]
            result = json.loads(json_str)
            
        decision = result.get("decision", "NURTURE")
        normalized_score = result.get("score", 0.0)
        confidence = result.get("confidence", 0.0)
        
    except Exception as e:
        print(f"LLM Qualification Failed: {e}")
        # Fallback to simple keyword search if LLM fails
        decision = "NURTURE"
        normalized_score = 0.3
        confidence = 0.5
        if "Budget" in message and "ASAP" in message:
            decision = "QAULIFIED"
            normalized_score = 0.7

    return {
        "lead_id": payload.get("lead_id"),
        "decision": decision,
        "score": normalized_score,
        "confidence": confidence,
        "details": {
            "name": name,
            "company": company,
            "message_snippet": message[:100] if message else ""
        },
        "signals": {
            "email": {"type": "intro_meeting"},
            "company": {"size": "Unknown", "industry": "Technology"},
            "message": {"intent": "interest"}
        }
    }
