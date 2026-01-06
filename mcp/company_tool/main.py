# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel
# from dotenv import load_dotenv
# import os, json
# from groq import Groq
# from typing import Dict, Any

# load_dotenv()

# client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# router = APIRouter()

# class CompanyInput(BaseModel):
#     company: str


# def safe_parse_json(text: str) -> Dict[str, Any]:
#     """Try to extract and parse JSON even if the LLM adds extra text."""
#     try:
#         return json.loads(text)
#     except:
#         pass

#     try:
#         start = text.index("{")
#         end = text.rindex("}") + 1
#         block = text[start:end]
#         return json.loads(block)
#     except Exception as e:
#         raise ValueError("Failed to parse JSON from model output") from e


# @router.post("/tools/company_enrich")
# def enrich_company(payload: CompanyInput):

#     prompt = f"""
# Analyze the company name: "{payload.company}"

# Return ONLY a JSON object:

# {{
#   "company": "{payload.company}",
#   "is_real": true|false,
#   "size": "small"|"medium"|"large"|"unknown",
#   "industry": "string",
#   "website": "https://..." or null,
#   "score": 0.0,
#   "reason": "short explanation"
# }}
# """

#     # ✔ STABLE GROQ MODEL
#     model_name = "llama-3.1-8b-instant"

#     try:
#         resp = client.chat.completions.create(
#             model=model_name,
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0.1
#         )
#     except Exception as e:
#         raise HTTPException(status_code=502, detail=f"LLM request failed: {e}")

#     try:
#         raw_output = resp.choices[0].message.content
#     except:
#         raise HTTPException(status_code=502, detail="Invalid model response format")

#     # --- Parse JSON safely ---
#     try:
#         result = safe_parse_json(raw_output)
#     except:
#         result = {
#             "company": payload.company,
#             "is_real": False,
#             "size": "unknown",
#             "industry": "unknown",
#             "website": None,
#             "score": 0.5,
#             "reason": "failed to parse model output"
#         }

#     # --- Clean + normalize output ---
#     cleaned = {
#         "company": result.get("company", payload.company),
#         "is_real": bool(result.get("is_real", False)),
#         "size": result.get("size", "unknown"),
#         "industry": result.get("industry", "unknown"),
#         "website": result.get("website", None),
#         "score": 0.5,
#         "reason": result.get("reason", "No reason provided")
#     }

#     # Score normalization
#     try:
#         score = float(result.get("score", 0.5))
#         cleaned["score"] = max(0.0, min(1.0, score))
#     except:
#         cleaned["score"] = 0.5

#     return cleaned
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import os, json, re
from typing import Dict, Any, Optional, Union
from groq import Groq

from .search_util import search_company_info

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

router = APIRouter()


class CompanyInput(BaseModel):
    company: str
    website: Optional[str] = None
    role: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None


# -------------------------------
#  FAST RULE-BASED CHECKS (NO LLM)
# -------------------------------
FAKE_COMPANY_KEYWORDS = {
    "test", "demo", "sample", "abc", "xyz", 
    "company", "testing", "placeholder", "fake"
}

def looks_fake_company(name: str) -> bool:
    n = name.lower().strip()
    if len(n) < 3:
        return True
    if n in FAKE_COMPANY_KEYWORDS:
        return True
    if n.isnumeric():
        return True
    # If name is just "company" or "test company"
    if n in ["test company", "unknown"]:
        return True
    return False


# -------------------------------
#  SAFE JSON EXTRACTION
# -------------------------------
def safe_parse_json(text: str) -> Dict[str, Any]:
    """Extract JSON from LLM output safely."""
    text = text.strip()

    # Try direct load
    try:
        return json.loads(text)
    except:
        pass

    # Remove markdown fences
    clean = re.sub(r"```json|```", "", text).strip()

    # Extract JSON block
    try:
        start = clean.index("{")
        end = clean.rindex("}") + 1
        block = clean[start:end]
        return json.loads(block)
    except:
        return None


# -------------------------------
#  ROUTE: COMPANY ENRICHMENT
# -------------------------------
@router.post("/tools/company_enrich")
def enrich_company(payload: CompanyInput):

    company = payload.company.strip() or "Unknown"
    website_provided = payload.website or "Unknown"
    role = payload.role or "Unknown"
    reported_industry = payload.industry or "Unknown"
    reported_size = payload.size or "Unknown"

    # -------------------------------
    # 1️⃣ RULE-BASED EARLY RETURN  
    # -------------------------------
    if looks_fake_company(company):
        return {
            "company": company,
            "is_real": False,
            "size": "unknown",
            "industry": "unknown",
            "website": None,
            "score": 0.1,
            "verification_score": 0.1,
            "reason": "Company name appears generic, placeholder, or invalid."
        }

    # -------------------------------
    # 2️⃣ WEB SEARCH FOR PROOF
    # -------------------------------
    print(f"[SEARCH] Verifying company: {company} (Provided Website: {website_provided})...")
    search_data = search_company_info(company, website_provided)
    print(f"[DEBUG] Search results snippet: {search_data[:200]}...")

    # -------------------------------
    # 3️⃣ LLM PROMPT (Deep Verification with Search Data)
    # -------------------------------
    prompt = f"""
    You are a Company & Profile Verification Agent. 
    Your goal is to verify if a company exists based on provided search results and your knowledge.

    LEAD DETAILS:
    - Company: "{company}"
    - Provided Website: "{website_provided}"
    - Declared Job Title/Role: "{role}"
    - Declared Industry: "{reported_industry}"
    - Declared Size: "{reported_size}"

    WEB SEARCH RESULTS:
    {search_data}

    TASK:
    1. EXISTANCE CHECK: Look at the WEB SEARCH RESULTS. Does this company actually exist? (Check titles, snippets, social media, or local listings).
    2. If you find ANY credible evidence of this company (including smaller companies, local businesses, or startups), set "is_real": true.
    3. Calculate a 'verification_score' (0 to 1) based on existence:
       - 0.85+: Confirmed existence via official website, LinkedIn, or multiple search results.
       - 0.60+: Likely existence via a single social profile, local directory, or news mention.
       - 0.0-0.5: No trace found or obviously fake.
    4. Set the 'score' (0 to 1) for the company. If it exists, the score should be high (0.8+).

    Respond ONLY in proper JSON:

    {{
      "company": "{company}",
      "is_real": true,
      "size": "actual size (small/medium/large)",
      "industry": "actual industry",
      "website": "official URL found in search",
      "verification_score": 0.0,
      "score": 0.0,
      "consistency_check": "Pass/Fail/Partial",
      "reason": "Briefly state where you found the company proof"
    }}
    """

    try:
        resp = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM error: {e}")

    raw = resp.choices[0].message.content
    print(f"[DEBUG] COMPANY LLM RAW: {raw}")

    # -------------------------------
    # 3️⃣ TRY PARSING JSON SAFELY
    # -------------------------------
    parsed = safe_parse_json(raw)

    if parsed is None:
        # Fallback if the model broke JSON
        return {
            "company": company,
            "is_real": False,
            "size": "unknown",
            "industry": "unknown",
            "website": None,
            "score": 0.4,
            "reason": "Failed to parse JSON from the model output."
        }

    # -------------------------------
    # 4️⃣ NORMALIZE + VALIDATE OUTPUT
    # -------------------------------
    cleaned = {
        "company": parsed.get("company", company),
        "is_real": bool(parsed.get("is_real", False)),
        "size": parsed.get("size", reported_size),
        "industry": parsed.get("industry", reported_industry),
        "website": parsed.get("website", None),
        "consistency_check": parsed.get("consistency_check", "Unknown"),
        "reason": parsed.get("reason", "No explanation provided")
    }

    # Score normalization
    try:
        score = float(parsed.get("score", 0.5))
        cleaned["score"] = max(0.0, min(1.0, score))
    except:
        cleaned["score"] = 0.5

    # FORCE high score for real companies
    if cleaned["is_real"] and cleaned["score"] < 0.7:
        print(f"[RESCUE] Company is real but score was low ({cleaned['score']}). Boosting to 0.7.")
        cleaned["score"] = 0.7

    try:
        raw_v_score = parsed.get("verification_score")
        if raw_v_score is None:
            raw_v_score = cleaned.get("score", 0.7)
        v_score = float(raw_v_score)
        
        cleaned["verification_score"] = max(0.0, min(1.0, v_score))
        if cleaned["is_real"] and cleaned["verification_score"] < 0.7:
            cleaned["verification_score"] = 0.7
    except:
        cleaned["verification_score"] = cleaned.get("score", 0.7)

    return cleaned
