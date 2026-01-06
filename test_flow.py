import httpx
import time
import json
import os
from typing import Dict, Any

# --- CONFIGURATION ---
BACKEND_URL = "http://localhost:8000"
CREATE_LEAD_URL = f"{BACKEND_URL}/api/leads"

# Sample Lead Data
TEST_LEADS = [
    {
        "name": "Shamil",
        "email": "matrixlead.test@gmail.com",
        "phone": "+919048795432",  # User's provided test number format
        "company": "Tech Giants Corp",
        "website": "techgiants.com",
        "data": {
            "message": "We are looking for an enterprise solution. Budget $50,000. Project starts next month.",
            "budget": "$50,000",
            "timeline": "Next month",
            "job_title": "CTO"
        }
    },
    {
        "name": "Spam Lead",
        "email": "spam@example.com",
        "phone": "+1000000000",
        "company": "Free Money Inc",
        "data": {
            "message": "WINNER! CLICK HERE TO EARN MONEY NOW!",
        }
    }
]

def create_lead(lead_data: Dict[str, Any]):
    print(f"\n[STEP 1] Creating lead: {lead_data['name']}")
    try:
        with httpx.Client() as client:
            response = client.post(CREATE_LEAD_URL, json=lead_data, timeout=10)
            response.raise_for_status()
            lead = response.json()
            print(f"✅ Lead Created: ID {lead['id']}")
            return lead['id']
    except Exception as e:
        print(f"❌ Failed to create lead: {e}")
        return None

def wait_for_qualification(lead_id: int, max_retries: int = 15):
    print(f"[STEP 2] Waiting for AI Qualification (ID: {lead_id})...")
    check_url = f"{BACKEND_URL}/api/leads"
    
    for i in range(max_retries):
        try:
            with httpx.Client() as client:
                response = client.get(check_url)
                leads = response.json()
                lead = next((l for l in leads if l['id'] == lead_id), None)
                
                if lead and lead.get('status') and lead.get('status') != 'NEW':
                    print(f"✅ Qualification Complete!")
                    print(f"   Status: {lead['status']}")
                    print(f"   Score:  {lead.get('score', 0)*100:.1f}%")
                    return lead
                
        except Exception as e:
            print(f"   (Attempt {i+1}) Waiting...")
        
        time.sleep(3)
    
    print("❌ Qualification timed out or failed.")
    return None

def main():
    print("="*60)
    print("🚀 MatrixLead AI - System Flow Test")
    print("="*60)

    # Ask for the test phone number
    custom_phone = input("\nEnter the Phone Number to test (with country code, e.g., +919048795432): ").strip()
    if not custom_phone.startswith("+"):
        print("💡 Tip: Always include the '+' and country code.")
        
    # Update the test leads with the provided phone number
    TEST_LEADS[0]["phone"] = custom_phone
    TEST_LEADS[0]["name"] = input("Enter a name for this test lead: ").strip() or "Test User"

    # 1. Test High Priority Lead
    lead_id = create_lead(TEST_LEADS[0])
    if lead_id:
        result = wait_for_qualification(lead_id)
        if result:
            print(f"\n[STEP 3] System should be sending Email & WhatsApp to {custom_phone}")
            print("Check your 'agents' container logs for sending status:")
            print("docker-compose logs -f agents")

    print("\n" + "="*60)
    print("Test Sequence Finished.")
    print("="*60)

if __name__ == "__main__":
    main()
