import sys
from pathlib import Path

# Add parent directory to path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent))

from assignment_chat.main import get_graph
from langchain_core.messages import HumanMessage, AIMessage
import gradio as gr
from dotenv import load_dotenv
from utils.logger import get_logger

_logs = get_logger(__name__)

# Load environment variables from the correct path
secrets_path = Path(__file__).parent.parent / ".secrets"
load_dotenv(secrets_path)

# Initialize the graph
llm_graph = get_graph()


def baby_nutrition_chat(message: str, history: list[dict]) -> str:
    """
    Process a message through the Baby Nutrition Assistant.
    
    Args:
        message: The user's current message
        history: Conversation history in Gradio format
    
    Returns:
        The assistant's response
    """
    try:
        _logs.info("="*80)
        _logs.info(f"👤 USER QUESTION: {message}")
        _logs.info("="*80)
        
        # Convert Gradio history to LangChain messages
        langchain_messages = []
        for msg in history:
            if msg['role'] == 'user':
                langchain_messages.append(HumanMessage(content=msg['content']))
            elif msg['role'] == 'assistant':
                langchain_messages.append(AIMessage(content=msg['content']))
        
        # Add current message
        langchain_messages.append(HumanMessage(content=message))
        
        # Create state
        state = {"messages": langchain_messages}
        
        # Invoke graph
        _logs.info(f"📨 Starting LangGraph processing...")
        response = llm_graph.invoke(state)
        
        # Extract final response
        final_message = response['messages'][-1].content
        
        _logs.info(f"✅ FINAL RESPONSE: Generated {len(final_message)} characters")
        _logs.info("="*80 + "\n")
        
        return final_message
        
    except Exception as e:
        _logs.error(f"Error processing message: {e}")
        return ("I encountered an unexpected issue. Please try rephrasing your question, "
                "and I'll do my best to help! If the issue persists, you might want to "
                "refresh the page and try again.")


# Create Gradio interface with custom styling
chat_interface = gr.ChatInterface(
    fn=baby_nutrition_chat,
    type="messages",
    title="🍼 Baby Nutrition Assistant",
    description="""
    **Welcome, Parent!** 👶
    
    I'm your Baby Nutrition Assistant - here to help you navigate feeding your infant (0-24 months) 
    with confidence and knowledge.
    
    **What I Can Help With:**
    - 🥑 **Nutritional Information**: Get detailed info about any food for your baby
    - 📋 **Evidence-Based Guidance**: Search through trusted pediatric nutrition documents
    - 🍳 **Age-Appropriate Recipes**: Generate recipes tailored to your baby's age
    - ⚠️ **Safety Checks**: Learn about choking hazards and allergens
    - 📅 **Meal Planning**: Get sample meal plans and feeding timelines
    - ❓ **All Your Questions**: From "when can I start solids?" to "why is my baby refusing food?"
    
    **What Makes Me Different:**
    - I always explain the **WHY** behind every recommendation
    - I use reassuring, parent-friendly language (no confusing medical jargon!)
    - I focus on building your confidence through education
    - I ground everything in evidence-based pediatric nutrition science
    
    **Remember: I provide educational guidance. Always consult your pediatrician for your baby's 
    specific health needs!**
    """,
    examples=[
        "My baby is 6 months old and I want to start solids. Where do I begin?",
        "Can my 8-month-old eat eggs? I'm worried about allergies.",
        "What's a good recipe for sweet potato for a 7-month-old?"
    ],
    theme=gr.themes.Soft(
        primary_hue="green",
        secondary_hue="blue",
    )
)


if __name__ == "__main__":
    _logs.info('Starting Baby Nutrition Assistant...')
    chat_interface.launch(share=False)
