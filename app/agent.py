from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from app.tools import log_interaction, edit_interaction, get_hcp_insights, schedule_followup, generate_call_script
import json
import re

class AgentState(TypedDict):
    messages: List[dict]
    current_intent: str
    extracted_data: dict
    pending_action: str
    interaction_id: int

def create_hcp_agent():
    workflow = StateGraph(AgentState)
    
    def understand_intent(state: AgentState) -> AgentState:
        last_message = state["messages"][-1]["content"]
        message_lower = last_message.lower()
        
        # Detect intent
        if any(word in message_lower for word in ["edit", "change", "update", "modify"]):
            state["current_intent"] = "EDIT_INTERACTION"
        elif any(word in message_lower for word in ["insight", "analyze", "tell me about", "what do you know"]):
            state["current_intent"] = "GET_INSIGHTS"
        elif any(word in message_lower for word in ["schedule", "follow", "reminder", "book", "appointment"]):
            state["current_intent"] = "SCHEDULE_FOLLOWUP"
        elif any(word in message_lower for word in ["script", "what to say", "talking points", "call guide"]):
            state["current_intent"] = "GENERATE_SCRIPT"
        else:
            state["current_intent"] = "LOG_INTERACTION"
        
        # Extract HCP name
        hcp_match = re.search(r'Dr\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', last_message)
        if hcp_match:
            state["extracted_data"] = {"hcp_name": f"Dr. {hcp_match.group(1)}"}
        else:
            state["extracted_data"] = {}
        
        # Always set a default interaction_id
        state["interaction_id"] = 1
            
        return state
    
    def route_to_tool(state: AgentState) -> AgentState:
        intent = state["current_intent"]
        last_message = state["messages"][-1]["content"]
        hcp_name = state["extracted_data"].get("hcp_name", "Dr. Smith")
        
        if intent == "LOG_INTERACTION":
            result = log_interaction.invoke({
                "hcp_name": hcp_name,
                "conversation_text": last_message
            })
            state["pending_action"] = "ready_to_log"
            state["extracted_data"] = result
            
        elif intent == "EDIT_INTERACTION":
            result = edit_interaction.invoke({
                "interaction_id": 1,
                "update_message": last_message,
                "current_data": {}
            })
            state["pending_action"] = "ready_to_edit"
            state["extracted_data"] = result
            
        elif intent == "GET_INSIGHTS":
            result = get_hcp_insights.invoke({
                "hcp_name": hcp_name,
                "past_interactions": []
            })
            state["pending_action"] = "insights_ready"
            state["extracted_data"] = result
            
        elif intent == "SCHEDULE_FOLLOWUP":
            result = schedule_followup.invoke({
                "hcp_name": hcp_name,
                "suggested_followup_text": last_message,
                "interaction_id": 1
            })
            state["pending_action"] = "followup_scheduled"
            state["extracted_data"] = result
            
        elif intent == "GENERATE_SCRIPT":
            result = generate_call_script.invoke({
                "hcp_name": hcp_name,
                "hcp_specialty": "General",
                "products_to_discuss": [],
                "previous_notes": ""
            })
            state["pending_action"] = "script_ready"
            state["extracted_data"] = {"script": result}
            
        return state
    
    workflow.add_node("understand_intent", understand_intent)
    workflow.add_node("route_to_tool", route_to_tool)
    
    workflow.set_entry_point("understand_intent")
    workflow.add_edge("understand_intent", "route_to_tool")
    workflow.add_edge("route_to_tool", END)
    
    return workflow.compile()

hcp_agent = create_hcp_agent()

async def process_chat_message(message: str, history: list = None) -> dict:
    initial_state = {
        "messages": history or [],
        "current_intent": "",
        "extracted_data": {},
        "pending_action": "",
        "interaction_id": 1
    }
    
    initial_state["messages"].append({"role": "user", "content": message})
    
    result = await hcp_agent.ainvoke(initial_state)
    extracted = result.get("extracted_data", {})
    intent = result.get("current_intent", "")
    action = result.get("pending_action", "")
    
    # Format reply based on intent
    if intent == "LOG_INTERACTION":
        reply = f"✅ **Extracted from your message:**\n\n"
        reply += f"👨‍⚕️ **HCP:** {extracted.get('hcp_name', 'Not found')}\n"
        reply += f"🏥 **Specialty:** {extracted.get('hcp_specialty', 'Not found')}\n"
        reply += f"🏛️ **Hospital:** {extracted.get('hcp_hospital', 'Not found')}\n"
        reply += f"📋 **Summary:** {extracted.get('summary', 'Not found')}\n"
        reply += f"💭 **Sentiment:** {extracted.get('sentiment', 'Not found')}\n"
        reply += f"📦 **Products:** {', '.join(extracted.get('products_discussed', [])) or 'None'}\n\n"
        reply += f"🔄 **Form auto-filled!**"
        
    elif intent == "EDIT_INTERACTION":
        updates = extracted.get('updates', {})
        reply = f"✅ **Edit successful!**\n\n"
        reply += f"Updated: {', '.join(updates.keys()) if updates else 'No changes'}\n\n"
        reply += f"📝 {extracted.get('message', 'Changes saved!')}"
        
    elif intent == "GET_INSIGHTS":
        reply = f"📊 **Insights for {extracted.get('hcp_name', 'HCP')}**\n\n"
        reply += f"💡 {extracted.get('insights', 'No insights available')}\n\n"
        reply += f"📈 **Engagement Level:** {extracted.get('engagement_level', 'Medium')}\n\n"
        reply += f"✅ **Recommendations:**\n"
        for step in extracted.get('recommended_next_steps', []):
            reply += f"   • {step}\n"
        
    elif intent == "SCHEDULE_FOLLOWUP":
        reply = f"📅 **Follow-up Scheduled!**\n\n"
        reply += f"👨‍⚕️ **HCP:** {extracted.get('hcp_name', 'Not specified')}\n"
        reply += f"📆 **Date:** {extracted.get('recommended_date', 'Not set')}\n"
        reply += f"📞 **Type:** {extracted.get('followup_type', 'Call')}\n"
        reply += f"⚡ **Priority:** {extracted.get('priority', 'Medium')}\n\n"
        reply += f"📝 **Notes:** {extracted.get('pre_call_notes', 'Review previous conversation')}\n\n"
        reply += f"💡 **Topics:** {', '.join(extracted.get('suggested_topics', []))}"
        
    elif intent == "GENERATE_SCRIPT":
        reply = extracted.get('script', 'Script generation failed')
        
    else:
        reply = f"✅ {action}: Ready!"
    
    return {
        "reply": reply,
        "extracted_data": extracted if intent == "LOG_INTERACTION" else {},
        "action": action
    }