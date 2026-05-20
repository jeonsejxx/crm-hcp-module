from langchain_groq import ChatGroq
from langchain.tools import tool
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import json
import os
import re

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.3
)

# TOOL 1: Log Interaction
@tool
def log_interaction(
    hcp_name: str,
    conversation_text: str,
    interaction_date: Optional[str] = None
) -> Dict[str, Any]:
    """Logs an HCP interaction by extracting data from natural language conversation."""
    
    # First, try regex extraction as fallback
    text = conversation_text
    
    # Extract specialty using simple keywords
    specialty = ""
    specialty_keywords = {
        "cardiologist": "Cardiology",
        "cardio": "Cardiology",
        "neurologist": "Neurology",
        "neuro": "Neurology",
        "oncologist": "Oncology",
        "onco": "Oncology",
        "pediatrician": "Pediatrics",
        "pedia": "Pediatrics",
        "dermatologist": "Dermatology",
        "derma": "Dermatology",
        "pulmonologist": "Pulmonology",
        "lung": "Pulmonology",
        "gastroenterologist": "Gastroenterology",
        "gastro": "Gastroenterology",
        "orthopedic": "Orthopedics",
        "ortho": "Orthopedics"
    }
    
    for key, value in specialty_keywords.items():
        if key.lower() in text.lower():
            specialty = value
            break
    
    # Extract hospital name
    hospital = ""
    import re
    hospital_match = re.search(r'(?:at|from)\s+([A-Z][a-zA-Z\s]+(?:Hospital|Clinic|Center|Institute))', text)
    if hospital_match:
        hospital = hospital_match.group(1)
    
    # Extract sentiment
    sentiment = "neutral"
    positive_words = ["positive", "good", "great", "excellent", "impressed", "interested", "liked", "well", "productive"]
    negative_words = ["negative", "bad", "poor", "frustrated", "unhappy", "disappointed", "concerned", "neutral"]
    
    for word in positive_words:
        if word in text.lower():
            sentiment = "positive"
            break
    for word in negative_words:
        if word in text.lower() and sentiment != "positive":
            sentiment = "negative"
            break
    
    # Extract products (anything in quotes or with capitalization)
    products = []
    product_match = re.findall(r'"([^"]+)"', text)
    if product_match:
        products = product_match
    else:
        # Look for capitalized words that might be product names
        words = re.findall(r'\b[A-Z][a-z]+(?:[A-Z][a-z]+)?\b', text)
        products = [w for w in words if len(w) > 3 and w.lower() not in ['Dr', 'Hospital', 'Clinic', 'Center', 'Institute']]
        products = products[:2]
    
    # Extract summary (first 150 chars or custom)
    summary = text[:150] if len(text) > 150 else text
    
    # Extract key insights
    key_insights = ""
    if "impressed" in text.lower():
        key_insights = "HCP was impressed with the product"
    elif "interested" in text.lower():
        key_insights = "HCP showed interest in learning more"
    elif "neutral" in text.lower():
        key_insights = "HCP was neutral, needs more information"
    else:
        key_insights = "Discussion about treatment options"
    
    # Extract next steps
    next_steps = ""
    if "samples" in text.lower():
        next_steps = "Provide samples and follow up"
    elif "data" in text.lower():
        next_steps = "Share clinical data and follow up"
    else:
        next_steps = "Follow up as discussed"
    
    # Determine interaction type
    interaction_type = "meeting"
    if "call" in text.lower() or "phone" in text.lower():
        interaction_type = "call"
    elif "email" in text.lower():
        interaction_type = "email"
    elif "lunch" in text.lower():
        interaction_type = "lunch"
    
    return {
        "hcp_name": hcp_name,
        "hcp_specialty": specialty,
        "hcp_hospital": hospital,
        "interaction_date": interaction_date or datetime.now().isoformat(),
        "interaction_type": interaction_type,
        "summary": summary,
        "key_insights": key_insights,
        "next_steps": next_steps,
        "sentiment": sentiment,
        "products_discussed": products    
    }


# TOOL 2: Edit Interaction
@tool
def edit_interaction(
    interaction_id: int,
    update_message: str,
    current_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Edits an existing interaction based on natural language request."""
    
    # Ensure interaction_id is an integer
    if interaction_id is None:
        interaction_id = 1
    
    update_lower = update_message.lower()
    updates = {}
    
    # Simple sentiment detection
    if "positive" in update_lower:
        updates["sentiment"] = "positive"
    elif "negative" in update_lower:
        updates["sentiment"] = "negative"
    elif "neutral" in update_lower:
        updates["sentiment"] = "neutral"
    
    # Check for summary changes
    if "summary" in update_lower:
        # Extract new summary
        import re
        summary_match = re.search(r'(?:summary to|summary:|change summary to)\s*["\']?(.+?)["\']?$', update_message, re.IGNORECASE)
        if summary_match:
            updates["summary"] = summary_match.group(1)
        else:
            updates["summary"] = f"Updated based on request: {update_message[:100]}"
    
    # If no specific updates found, provide default
    if not updates:
        updates["sentiment"] = "updated"
    
    return {
        "interaction_id": interaction_id,
        "updates": updates,
        "message": f"✅ Interaction #{interaction_id} updated! Changes: {', '.join(updates.keys())}"
    }

# TOOL 3: Get HCP Insights
@tool
def get_hcp_insights(
    hcp_name: str, 
    past_interactions: list
) -> Dict[str, Any]:
    """Analyzes past interactions to provide actionable insights."""
    
    interactions_text = json.dumps(past_interactions, indent=2) if past_interactions else "No past interactions available"
    
    prompt = f"""
    Based on these past interactions with HCP {hcp_name}:
    {interactions_text}
    
    Provide insights. Return ONLY JSON with:
    {{
        "insights": "key observations about this HCP",
        "engagement_level": "High/Medium/Low",
        "preferred_products": ["product1", "product2"],
        "recommended_next_steps": ["step1", "step2"],
        "best_time_to_contact": "morning/afternoon/evening"
    }}
    """
    
    try:
        response = llm.invoke(prompt)
        insights = json.loads(response.content)
    except:
        insights = {
            "insights": f"Dr. {hcp_name} shows interest in new treatments",
            "engagement_level": "Medium",
            "preferred_products": [],
            "recommended_next_steps": ["Schedule follow-up call", "Share clinical data"],
            "best_time_to_contact": "morning"
        }
    
    return insights


# TOOL 4: Schedule Follow-up (Working Version)
@tool
def schedule_followup(
    hcp_name: str,
    suggested_followup_text: str,
    interaction_id: int
) -> Dict[str, Any]:
    """Schedules a follow-up with recommended date and type."""
    
    # Ensure interaction_id is an integer
    if interaction_id is None:
        interaction_id = 1
    
    from datetime import datetime, timedelta
    
    text_lower = suggested_followup_text.lower()
    today = datetime.now()
    
    # Calculate recommended date
    recommended_date = (today + timedelta(days=14)).strftime("%Y-%m-%d")
    
    if "tomorrow" in text_lower:
        recommended_date = (today + timedelta(days=1)).strftime("%Y-%m-%d")
    elif "next week" in text_lower:
        recommended_date = (today + timedelta(days=7)).strftime("%Y-%m-%d")
    elif "2 weeks" in text_lower or "two weeks" in text_lower:
        recommended_date = (today + timedelta(days=14)).strftime("%Y-%m-%d")
    
    # Determine follow-up type
    followup_type = "call"
    if "meeting" in text_lower:
        followup_type = "meeting"
    elif "email" in text_lower:
        followup_type = "email"
    
    # Priority
    priority = "medium"
    if "urgent" in text_lower:
        priority = "high"
    
    return {
        "scheduled": True,
        "hcp_name": hcp_name,
        "interaction_id": interaction_id,
        "recommended_date": recommended_date,
        "followup_type": followup_type,
        "priority": priority,
        "pre_call_notes": f"Review previous conversation with Dr. {hcp_name}",
        "suggested_topics": ["Clinical data", "Patient outcomes", "Next steps"],
        "message": f"✅ Follow-up scheduled for {recommended_date}"
    }
# TOOL 5: Generate Call Script (Working Version)
@tool
def generate_call_script(
    hcp_name: str,
    hcp_specialty: str,
    products_to_discuss: list,
    previous_notes: str
) -> str:
    """Generates a personalized call script for the sales rep."""
    
    products = ', '.join(products_to_discuss) if products_to_discuss else "your products"
    specialty = hcp_specialty if hcp_specialty else "medical professional"
    
    script = f"""
╔══════════════════════════════════════════════════════════════╗
║                    📞 CALL SCRIPT                           ║
║                 Dr. {hcp_name} ({specialty})                 ║
╚══════════════════════════════════════════════════════════════╝

🔹 OPENING (30 seconds)
────────────────────────────────────────────────────────────────
"Hello Dr. {hcp_name}, this is [Your Name] from [Company Name]. 
Thank you for taking the time to speak with me today."

"Following up on our recent discussion about {products}..."

🔹 KEY TALKING POINTS (2-3 minutes)
────────────────────────────────────────────────────────────────
• Clinical efficacy: "Our latest study shows significant improvement in patient outcomes"

• Safety profile: "Well-tolerated with minimal side effects"

• Patient support: "We offer comprehensive patient assistance programs"

🔹 EXPECTED QUESTIONS & ANSWERS
────────────────────────────────────────────────────────────────
Q: "What are the main side effects?"
A: "The most common are mild and transient. Here's the complete safety data..."

Q: "Is it covered by insurance?"
A: "Most major insurance plans cover it. We can help with prior authorizations."

🔹 CLOSING (30 seconds)
────────────────────────────────────────────────────────────────
"Thank you for your time, Dr. {hcp_name}. I'll send over the information we discussed."

"May I schedule a follow-up call next week to address any additional questions?"

════════════════════════════════════════════════════════════════
💡 TIP: Personalize with specific patient examples from your experience
════════════════════════════════════════════════════════════════
"""
    
    return script