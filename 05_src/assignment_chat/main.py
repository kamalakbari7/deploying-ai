import sys
from pathlib import Path
import os

# Disable LangSmith tracing to avoid authentication errors
os.environ["LANGCHAIN_TRACING_V2"] = "false"

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from langgraph.graph import StateGraph, MessagesState, START
from langchain.chat_models import init_chat_model
from langgraph.prebuilt.tool_node import ToolNode, tools_condition
from langchain_core.messages import SystemMessage
from dotenv import load_dotenv

from assignment_chat.prompts import get_system_instructions
from assignment_chat.tools_nutrition_api import get_nutrition_info, check_food_allergen
from assignment_chat.tools_semantic_search import search_baby_nutrition_docs, get_feeding_timeline
from assignment_chat.tools_baby_recipes import generate_baby_recipe, check_choking_hazards, meal_planning_helper
from utils.logger import get_logger

_logs = get_logger(__name__)

# Load environment variables from the correct path
secrets_path = Path(__file__).parent.parent / ".secrets"
load_dotenv(secrets_path)

# Initialize chat model
chat_agent = init_chat_model("openai:gpt-4o-mini")

# Register all tools
tools = [
    get_nutrition_info,
    check_food_allergen,
    search_baby_nutrition_docs,
    get_feeding_timeline,
    generate_baby_recipe,
    check_choking_hazards,
    meal_planning_helper
]

# Get system instructions
instructions = get_system_instructions()


def call_model(state: MessagesState):
    """
    LLM decides whether to call a tool or respond directly.
    System instructions are prepended to every call.
    """
    _logs.info("🤖 LLM CALL: Invoking GPT-4o-mini to decide next action")
    
    messages = [SystemMessage(content=instructions)] + state["messages"]
    response = chat_agent.bind_tools(tools).invoke(messages)
    
    # Log tool decisions
    if hasattr(response, 'tool_calls') and response.tool_calls:
        for tool_call in response.tool_calls:
            _logs.info(f"🎯 TOOL SELECTED: {tool_call.get('name', 'Unknown tool')}")
    else:
        _logs.info("💬 DIRECT RESPONSE: No tool needed, providing answer directly")
    
    return {"messages": [response]}


def get_graph():
    """
    Creates and compiles the LangGraph workflow for the Baby Nutrition Assistant.
    
    Returns:
        Compiled graph ready to process messages
    """
    builder = StateGraph(MessagesState)
    
    # Add nodes
    builder.add_node("call_model", call_model)
    builder.add_node("tools", ToolNode(tools))
    
    # Add edges
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges(
        "call_model",
        tools_condition,
    )
    builder.add_edge("tools", "call_model")
    
    # Compile graph
    graph = builder.compile()
    
    _logs.info("Baby Nutrition Assistant graph compiled successfully")
    return graph
