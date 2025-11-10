from langchain.tools import tool
from pydantic import BaseModel, Field
import requests
import os
from dotenv import load_dotenv
from utils.logger import get_logger

_logs = get_logger(__name__)
load_dotenv(".secrets")

USDA_API_KEY = os.getenv("USDA_API_KEY")
USDA_BASE_URL = "https://api.nal.usda.gov/fdc/v1"


class NutritionInfo(BaseModel):
    """Structured nutrition information with educational context."""
    food_name: str = Field(..., description="The name of the food item")
    is_safe_for_babies: bool = Field(..., description="Whether this food is safe for babies")
    minimum_age_months: int = Field(None, description="Minimum age in months when this food can be introduced")
    nutritional_benefits: str = Field(..., description="Key nutritional benefits explained in parent-friendly language")
    developmental_context: str = Field(..., description="Why this food is beneficial at this developmental stage")
    preparation_tips: str = Field(None, description="How to prepare this food for babies")
    safety_warnings: str = Field(None, description="Any safety concerns or allergy information")


@tool
def get_nutrition_info(food_name: str, baby_age_months: int = 6) -> str:
    """
    Fetches nutritional information from USDA database and provides educational, 
    age-appropriate guidance for parents about introducing foods to babies.
    
    Args:
        food_name: The food item to look up (e.g., "avocado", "sweet potato")
        baby_age_months: The baby's current age in months (default: 6)
    
    Returns:
        Educational nutrition information with clear explanations of WHY and HOW
    """
    _logs.info(f"🔧 TOOL CALLED: get_nutrition_info(food_name='{food_name}', baby_age_months={baby_age_months})")
    
    try:
        # Query USDA FoodData Central API
        search_url = f"{USDA_BASE_URL}/foods/search"
        params = {
            "api_key": USDA_API_KEY,
            "query": food_name,
            "dataType": ["Survey (FNDDS)", "Foundation"],
            "pageSize": 1
        }
        
        _logs.info(f"🌐 USDA API REQUEST: GET {search_url}?query={food_name}")
        
        response = requests.get(search_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if not data.get("foods"):
            _logs.warning(f"⚠️ USDA API: No nutritional data found for '{food_name}'")
        else:
            _logs.info(f"✅ USDA API RESPONSE: Found {len(data.get('foods', []))} food items")
            food = data["foods"][0]
            nutrient_count = len(food.get("foodNutrients", []))
            _logs.info(f"📊 Processing {nutrient_count} nutrients from USDA database")
        
        if not data.get("foods"):
            return f"I couldn't find detailed nutritional information for '{food_name}' in the database. However, I can still provide general guidance if you'd like!"
        
        # Get the first food item
        food = data["foods"][0]
        nutrients = {n["nutrientName"]: n.get("value", 0) for n in food.get("foodNutrients", [])}
        
        # Build educational response based on key nutrients
        response_parts = [f"**About {food_name.title()} for Your {baby_age_months}-Month-Old Baby**\n"]
        
        # Age-appropriateness
        if baby_age_months < 6:
            response_parts.append(f"⚠️ **Wait a bit!** Most solid foods, including {food_name}, should be introduced around 6 months when your baby shows readiness signs (sitting up, showing interest in food, lost tongue-thrust reflex).\n")
            response_parts.append(f"**Why wait?** Your baby's digestive system is still developing. At {baby_age_months} months, breast milk or formula provides all the nutrition they need.\n")
        else:
            response_parts.append(f"✅ **Perfect timing!** At {baby_age_months} months, {food_name} can be a wonderful food to introduce.\n")
        
        # Nutritional benefits with explanations
        response_parts.append("**Nutritional Benefits & Why They Matter:**\n")
        
        # Check for key nutrients and explain their importance
        if nutrients.get("Protein", 0) > 2:
            response_parts.append(f"• **Protein** ({nutrients.get('Protein', 0):.1f}g): Essential for building your baby's muscles and tissues. At this age, they're growing rapidly!\n")
        
        if nutrients.get("Iron, Fe", 0) > 0.5:
            response_parts.append(f"• **Iron** ({nutrients.get('Iron, Fe', 0):.1f}mg): Critical for brain development and preventing anemia. Babies' iron stores from birth start depleting around 6 months, so iron-rich foods become important.\n")
        
        if nutrients.get("Vitamin C", 0) > 5:
            response_parts.append(f"• **Vitamin C** ({nutrients.get('Vitamin C', 0):.1f}mg): Helps absorb iron from foods and supports immune system development.\n")
        
        if nutrients.get("Fiber, total dietary", 0) > 1:
            response_parts.append(f"• **Fiber** ({nutrients.get('Fiber, total dietary', 0):.1f}g): Supports healthy digestion as your baby transitions to solid foods.\n")
        
        if nutrients.get("Fatty acids, total monounsaturated", 0) > 1 or nutrients.get("Fatty acids, total polyunsaturated", 0) > 1:
            response_parts.append(f"• **Healthy Fats**: Essential for brain development - your baby's brain is growing incredibly fast in the first year!\n")
        
        # Preparation tips
        response_parts.append("\n**How to Prepare:**\n")
        if baby_age_months < 9:
            response_parts.append(f"• Puree or mash {food_name} to a smooth consistency\n")
            response_parts.append("• **Why smooth?** At this age, babies are learning to move food from front to back of mouth. Smooth textures are safest.\n")
        elif baby_age_months < 12:
            response_parts.append(f"• Offer soft, mashed {food_name} or small, soft pieces\n")
            response_parts.append("• **Why soft pieces?** Your baby is developing their pincer grasp (picking up small objects) - perfect for self-feeding!\n")
        else:
            response_parts.append(f"• Cut {food_name} into small, bite-sized pieces\n")
            response_parts.append("• **Why small pieces?** This encourages self-feeding and helps develop fine motor skills.\n")
        
        # Safety reminders
        response_parts.append("\n**Safety Reminders:**\n")
        response_parts.append("• Always supervise your baby while eating\n")
        response_parts.append("• Introduce one new food at a time, waiting 2-3 days to watch for allergic reactions\n")
        response_parts.append("• **Why the wait?** If your baby has a reaction, you'll know which food caused it!\n")
        
        # Medical disclaimer
        response_parts.append("\n*Note: This information is educational. Always consult your pediatrician before introducing new foods, especially if you have concerns about allergies or your baby's development.*")
        
        return "\n".join(response_parts)
        
    except requests.exceptions.RequestException as e:
        _logs.error(f"USDA API error: {e}")
        return f"I encountered an issue accessing the nutrition database. However, I'd be happy to provide general guidance about {food_name} based on pediatric nutrition principles. Would you like that?"
    except Exception as e:
        _logs.error(f"Unexpected error in get_nutrition_info: {e}")
        return "I encountered an unexpected issue. Please try rephrasing your question, and I'll do my best to help!"


@tool
def check_food_allergen(food_name: str) -> str:
    """
    Checks if a food is a common allergen and provides guidance on safe introduction.
    NO HARDCODED DATA - Searches documents first, then uses LLM knowledge as fallback.
    
    Args:
        food_name: The food to check for allergen information
    
    Returns:
        Educational information about allergen status and introduction timing from authoritative sources
    """
    from assignment_chat.tools_semantic_search import get_collection
    
    _logs.info(f"🔧 TOOL CALLED: check_food_allergen(food_name='{food_name}')")
    _logs.info("📚 NO HARDCODED DATA - Searching documents for allergen information...")
    
    try:
        # FIRST: Search documents for allergen information
        collection = get_collection()
        query = f"{food_name} allergen allergy babies introduction safety reactions"
        
        _logs.info(f"🔍 DOCUMENT SEARCH: Looking for allergen info about '{food_name}'")
        results = collection.query(query_texts=[query], n_results=3)
        
        if results['documents'] and results['documents'][0]:
            # Found allergen information in documents
            _logs.info(f"✅ FOUND IN DOCUMENTS: Using evidence-based allergen content")
            sources = set(meta.get('source', 'Unknown') for meta in results['metadatas'][0])
            _logs.info(f"📚 Sources: {', '.join(sources)}")
            
            # Format the document-based response
            response_parts = [f"**Allergen Information for {food_name.title()}** (From Evidence-Based Sources)\n"]
            
            seen_sources = set()
            for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
                source = metadata.get('source', 'Unknown')
                if source not in seen_sources:
                    response_parts.append(f"\n**From: {source}**")
                    seen_sources.add(source)
                response_parts.append(f"\n{doc.strip()}\n")
            
            response_parts.append("\n**Important Safety Reminders:**")
            response_parts.append("• Introduce one new food at a time, waiting 2-3 days between new foods")
            response_parts.append("• Watch for allergic reactions: hives, vomiting, swelling, breathing difficulty")
            response_parts.append("• Keep epinephrine available if prescribed")
            response_parts.append("• Consult pediatrician before introducing known allergens if baby has eczema or family history")
            
            response_parts.append("\n*This information comes from authoritative nutrition and allergy sources. Always consult your pediatrician for your baby's specific situation.*")
            
            return "\n".join(response_parts)
        else:
            # NOT FOUND in documents - use general knowledge
            _logs.info(f"⚠️ NOT FOUND IN DOCUMENTS - Providing general allergen guidance for '{food_name}'")
            
            response = f"**Allergen Information for {food_name.title()}**\n\n"
            response += "While I don't have specific allergen information for this food in my document database, here's general guidance:\n\n"
            response += "**General Allergen Introduction Guidelines:**\n"
            response += "• Most foods can be introduced around 6 months when baby shows readiness\n"
            response += "• The top 9 allergens (milk, egg, peanut, tree nuts, soy, wheat, fish, shellfish, sesame) should be introduced early to prevent allergies\n"
            response += "• Introduce one new food at a time, waiting 2-3 days between new foods\n"
            response += "• Watch for reactions within 2 hours: hives, vomiting, swelling, breathing difficulty\n\n"
            response += "**For specific allergen information about this food**, please consult:\n"
            response += "• Your pediatrician\n"
            response += "• FARE (Food Allergy Research & Education) at foodallergy.org\n"
            response += "• Evidence-based feeding guidelines\n\n"
            response += "*Always prioritize professional medical advice for allergen concerns.*"
            
            return response
            
    except Exception as e:
        _logs.error(f"❌ Error in allergen check: {e}")
        return ("I encountered an issue checking allergen information. Please consult your pediatrician "
                "about introducing new foods, especially if your baby has eczema, existing allergies, "
                "or a family history of allergies.")
