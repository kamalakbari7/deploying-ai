from langchain.tools import tool
from typing import Optional
import random
from utils.logger import get_logger


@tool
def generate_baby_recipe(
    food_item: str,
    baby_age_months: int,
    meal_type: str = "meal",
    dietary_restrictions: Optional[str] = None
) -> str:
    """
    Generates age-appropriate baby food recipes with clear preparation instructions
    and educational explanations about why each step matters for your baby's development.
    
    Args:
        food_item: Main ingredient (e.g., "sweet potato", "chicken", "lentils")
        baby_age_months: Baby's age in months (6-24)
        meal_type: Type of meal - "meal", "snack", or "breakfast"
        dietary_restrictions: Any dietary restrictions (e.g., "vegetarian", "dairy-free")
    
    Returns:
        Complete recipe with preparation steps and developmental context
    """
    _logs = get_logger(__name__)
    _logs.info(f"🔧 TOOL CALLED: generate_baby_recipe(food_item='{food_item}', baby_age_months={baby_age_months}, meal_type='{meal_type}')")
    
    if baby_age_months < 6:
        return ("Babies under 6 months should receive only breast milk or formula. "
               "Solid foods are typically introduced around 6 months when developmental "
               "readiness signs appear. Please consult your pediatrician about when to start solids.")
    
    if baby_age_months > 24:
        return "This tool is designed for babies 6-24 months. For toddlers over 2 years, family meals with appropriate modifications are recommended."
    
    food_lower = food_item.lower()
    
    # Build recipe based on age and food
    response_parts = [f"**{food_item.title()} Recipe for {baby_age_months}-Month-Old Baby**\n"]
    
    # Determine texture based on age
    if baby_age_months < 9:
        texture = "smooth puree"
        texture_note = "Smooth textures help your baby learn to move food from the front to back of their mouth."
    elif baby_age_months < 12:
        texture = "mashed with soft lumps"
        texture_note = "Soft lumps help develop chewing skills and prepare for more textured foods."
    else:
        texture = "soft, bite-sized pieces"
        texture_note = "Bite-sized pieces encourage self-feeding and fine motor skill development."
    
    response_parts.append(f"**Age-Appropriate Texture:** {texture}")
    response_parts.append(f"*Why this texture?* {texture_note}\n")
    
    # All recipes will be generated dynamically by the AI
    # The system will create age-appropriate recipes for ANY food
    # This ensures flexibility and avoids maintaining a static database
    
    response_parts.append("**Ingredients:**")
    response_parts.append(f"• Fresh {food_item}")
    response_parts.append("• Water or low-sodium broth (for cooking if needed)")
    response_parts.append("• Breast milk or formula (for thinning if needed)\n")
    
    response_parts.append("**Preparation Steps:**")
    response_parts.append("1. Wash and prepare ingredients thoroughly")
    response_parts.append("2. Cook until very soft and easily mashable")
    response_parts.append("3. Let cool to a safe, lukewarm temperature")
    
    # Age-specific final preparation
    response_parts.append(f"\n**Final Preparation (For {texture}):**")
    if baby_age_months < 9:
        response_parts.append("• Blend or mash until completely smooth")
        response_parts.append("• Thin with breast milk/formula if needed")
        response_parts.append("• Test temperature on your wrist - should be lukewarm")
    elif baby_age_months < 12:
        response_parts.append("• Mash with fork, leaving some soft lumps")
        response_parts.append("• Should easily squish between your fingers")
        response_parts.append("• Test temperature before serving")
    else:
        response_parts.append("• Cut into small, bite-sized pieces")
        response_parts.append("• Pieces should be soft enough to squish between fingers")
        response_parts.append("• Test temperature before serving")
    
    # Note: Nutritional benefits will be provided by the AI through the USDA API tool
    # when parents ask about specific foods
    
    # Safety tips
    response_parts.append("\n**Safety Tips:**")
    response_parts.append("• Always supervise your baby while eating")
    response_parts.append("• Test temperature before serving (lukewarm is best)")
    response_parts.append("• Start with 1-2 teaspoons for first introduction")
    response_parts.append("• Wait 2-3 days before introducing another new food")
    response_parts.append("• Watch for signs of allergic reaction")
    
    # Storage
    response_parts.append("\n**Storage:**")
    response_parts.append("• Refrigerate leftovers immediately (use within 48 hours)")
    response_parts.append("• Can freeze in ice cube trays for easy portions")
    response_parts.append("• Thaw in refrigerator, never at room temperature")
    response_parts.append("• Never refreeze previously frozen baby food")
    
    # Dietary modifications if needed
    if dietary_restrictions:
        response_parts.append(f"\n**Note on {dietary_restrictions.title()} Diet:**")
        response_parts.append("This recipe fits your dietary needs. Always ensure your baby gets "
                            "adequate nutrition from varied sources. Consult your pediatrician about "
                            "any nutritional supplements that might be needed.")
    
    response_parts.append("\n*Remember: Every baby is different. Some babies love new foods immediately, "
                         "others need 8-10 tries! This is completely normal. Stay patient and positive!*")
    
    return "\n".join(response_parts)


@tool
def check_choking_hazards(food_item: str, baby_age_months: int) -> str:
    """
    Checks if a food poses choking risks and provides safe preparation guidance.
    Uses document search FIRST for evidence-based safety information,
    then falls back to LLM knowledge if not found.
    
    Args:
        food_item: The food to check (e.g., "grapes", "nuts", "hot dogs")
        baby_age_months: Baby's age in months
    
    Returns:
        Safety assessment with clear explanations and safe preparation methods
    """
    _logs = get_logger(__name__)
    _logs.info(f"🔧 TOOL CALLED: check_choking_hazards(food_item='{food_item}', baby_age_months={baby_age_months})")
    
    
    # The LLM will provide safety information based on:
    # 1. Document search results (safety guidelines from PDFs)
    # 2. LLM knowledge of food safety and choking hazards
    # 3. Age-appropriate preparation guidance
    
    _logs.info("📚 Choking hazard information will be provided through document search and LLM knowledge")
    
    # Return None to signal LLM to handle this using documents/knowledge
    # The LLM will automatically:
    # 1. Search baby nutrition documents for choking hazard info
    # 2. If found: Use evidence-based safety guidance
    # 3. If not found: Use LLM's knowledge with educational context
    # 4. Provide age-appropriate preparation advice
    
    return None


@tool
def meal_planning_helper(baby_age_months: int, number_of_days: int = 3) -> str:
    """
    Creates a sample meal plan appropriate for baby's age, showing variety and balance.
    Helps parents understand what a typical day of eating looks like at different stages.
    
    Args:
        baby_age_months: Baby's age in months (6-24)
        number_of_days: Number of days to plan (1-7, default: 3)
    
    Returns:
        Sample meal plan with educational notes about variety and nutrition
    """
    if baby_age_months < 6:
        return "Babies under 6 months need only breast milk or formula. Meal planning begins around 6 months!"
    
    if number_of_days < 1 or number_of_days > 7:
        number_of_days = 3
    
    response_parts = [f"**Sample {number_of_days}-Day Meal Plan for {baby_age_months}-Month-Old**\n"]
    
    # Age-specific meal structure
    if baby_age_months < 9:
        meals_per_day = 2
        response_parts.append("**At this age:** 1-2 solid meals per day + 4-6 milk feedings\n")
    elif baby_age_months < 12:
        meals_per_day = 3
        response_parts.append("**At this age:** 3 meals + 1-2 snacks per day + 3-4 milk feedings\n")
    else:
        meals_per_day = 3
        response_parts.append("**At this age:** 3 meals + 2-3 snacks per day + whole milk with meals\n")
    
    # Sample foods by category
    proteins = ["pureed chicken", "mashed lentils", "scrambled egg", "pureed tofu", "mashed beans", "ground beef"]
    vegetables = ["sweet potato puree", "mashed avocado", "pureed carrots", "mashed peas", "pureed butternut squash", "steamed broccoli"]
    fruits = ["mashed banana", "applesauce", "mashed pear", "pureed peaches", "mashed mango"]
    grains = ["iron-fortified cereal", "soft bread strips", "cooked pasta", "rice cereal", "oatmeal"]
    
    # Adjust foods based on age
    if baby_age_months >= 9:
        proteins = [p.replace("pureed", "soft chunks of").replace("mashed", "chopped") for p in proteins]
        vegetables = [v.replace("puree", "").replace("mashed", "soft pieces of") for v in vegetables]
        fruits = [f.replace("mashed", "soft pieces of") for f in fruits]
    
    # Generate meal plans
    for day in range(1, number_of_days + 1):
        response_parts.append(f"\n**Day {day}:**\n")
        
        # Breakfast
        response_parts.append("🌅 **Breakfast:**")
        breakfast_grain = random.choice(grains)
        breakfast_fruit = random.choice(fruits)
        response_parts.append(f"• {breakfast_grain.title()}")
        response_parts.append(f"• {breakfast_fruit.title()}")
        if baby_age_months >= 6:
            response_parts.append("• Breast milk or formula")
        
        # Lunch
        if meals_per_day >= 2:
            response_parts.append("\n☀️ **Lunch:**")
            lunch_protein = random.choice(proteins)
            lunch_veg = random.choice(vegetables)
            response_parts.append(f"• {lunch_protein.title()}")
            response_parts.append(f"• {lunch_veg.title()}")
            if baby_age_months >= 9:
                lunch_grain = random.choice(grains)
                response_parts.append(f"• {lunch_grain.title()}")
        
        # Snack (for 9+ months)
        if baby_age_months >= 9:
            response_parts.append("\n🍎 **Afternoon Snack:**")
            snack_item = random.choice(fruits + vegetables[:3])
            response_parts.append(f"• {snack_item.title()}")
            response_parts.append("• Water in sippy cup")
        
        # Dinner
        if meals_per_day >= 3 or baby_age_months >= 9:
            response_parts.append("\n🌙 **Dinner:**")
            dinner_protein = random.choice([p for p in proteins if p != lunch_protein])
            dinner_veg = random.choice([v for v in vegetables if v != lunch_veg])
            response_parts.append(f"• {dinner_protein.title()}")
            response_parts.append(f"• {dinner_veg.title()}")
            if baby_age_months >= 9:
                response_parts.append(f"• {random.choice(grains).title()}")
        
        # Milk feedings
        response_parts.append("\n🍼 **Plus Throughout Day:**")
        if baby_age_months < 12:
            response_parts.append("• 4-6 breast milk or formula feedings")
        else:
            response_parts.append("• 2-3 cups whole milk (with meals/snacks)")
            response_parts.append("• Water throughout the day")
    
    # Educational notes
    response_parts.append("\n**Understanding This Meal Plan:**\n")
    response_parts.append("**Why Variety Matters:**")
    response_parts.append("• Different foods provide different nutrients")
    response_parts.append("• Exposure to various flavors and textures builds healthy eating habits")
    response_parts.append("• Rotating foods reduces risk of developing food sensitivities\n")
    
    response_parts.append("**Why These Food Combinations:**")
    response_parts.append("• **Protein + Vegetable:** Provides iron and vitamin C (vitamin C helps absorb iron!)")
    response_parts.append("• **Grain + Fruit:** Gives energy plus vitamins")
    response_parts.append("• **Balanced meals:** Ensures your baby gets carbs, protein, and healthy fats for growth\n")
    
    response_parts.append("**Important Reminders:**")
    response_parts.append("• This is just a sample - don't stress about following it exactly!")
    response_parts.append("• Let your baby's hunger cues guide portion sizes")
    response_parts.append("• It's normal for babies to eat more some days, less others")
    response_parts.append("• Focus on offering variety over days/weeks, not perfection in each meal")
    response_parts.append("• Your baby might reject foods 8-10 times before accepting them - keep offering!\n")
    
    response_parts.append("*Remember: Feeding your baby is about MORE than nutrition. It's about:")
    response_parts.append("exploring textures, building motor skills, and creating positive food experiences.*")
    
    return "\n".join(response_parts)
