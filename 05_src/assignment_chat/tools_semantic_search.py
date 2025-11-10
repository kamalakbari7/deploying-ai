from langchain.tools import tool
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
import os
from dotenv import load_dotenv
from utils.logger import get_logger

_logs = get_logger(__name__)
load_dotenv(".secrets")

# Initialize ChromaDB client
CHROMA_PATH = "05_src/assignment_chat/data/chroma_db"


def get_collection():
    """Get the ChromaDB collection"""
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    embedding_function = OpenAIEmbeddingFunction(
        api_key=os.getenv("OPENAI_API_KEY"),
        model_name="text-embedding-3-small"
    )
    collection = client.get_collection(
        name="baby_nutrition_docs",
        embedding_function=embedding_function
    )
    return collection


@tool
def search_baby_nutrition_docs(query: str, n_results: int = 3) -> str:
    """
    Searches through evidence-based baby nutrition documents to answer questions.
    Uses semantic search to find the most relevant information from trusted sources
    including pediatric guidelines, feeding recommendations, and expert advice.
    
    Args:
        query: The parent's question about baby nutrition
        n_results: Number of relevant document sections to retrieve (default: 3)
    
    Returns:
        Educational information from trusted sources with explanations
    """
    _logs.info(f"🔧 TOOL CALLED: search_baby_nutrition_docs(query='{query[:50]}...', n_results={n_results})")
    
    try:
        collection = get_collection()
        _logs.info(f"🔍 CHROMADB SEARCH: Querying vector database for '{query[:50]}...'")
        
        # Perform semantic search
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        if results['documents'] and results['documents'][0]:
            _logs.info(f"✅ CHROMADB RESPONSE: Found {len(results['documents'][0])} relevant document sections")
            sources = set(meta.get('source', 'Unknown') for meta in results['metadatas'][0])
            _logs.info(f"📚 Sources: {', '.join(sources)}")
        else:
            _logs.warning(f"⚠️ CHROMADB: No documents found for query")
        
        if not results['documents'] or not results['documents'][0]:
            return ("I couldn't find specific information about that in my document database. "
                   "However, I'd be happy to provide general guidance based on pediatric nutrition principles. "
                   "For detailed medical advice, please consult your pediatrician.")
        
        # Build educational response
        response_parts = ["**Based on Evidence-Based Guidelines:**\n"]
        
        # Process each result
        seen_sources = set()
        for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0])):
            source = metadata.get('source', 'Unknown Source')
            
            # Add source header only once per source
            if source not in seen_sources:
                response_parts.append(f"\n**From: {source}**")
                seen_sources.add(source)
            
            # Add the content with educational framing
            response_parts.append(f"\n{doc.strip()}\n")
        
        # Add educational context
        response_parts.append("\n**Why This Information Matters:**")
        response_parts.append("These recommendations are based on research and expert consensus from:")
        response_parts.append("• Health Canada guidelines for infant nutrition")
        response_parts.append("• Pediatric nutrition experts and professional organizations")
        response_parts.append("• Current scientific evidence about infant development")
        
        response_parts.append("\n**Understanding the Reasoning:**")
        response_parts.append("Infant feeding guidelines are designed around your baby's developmental stages. "
                            "What's safe and beneficial at 6 months may not be appropriate at 4 months because "
                            "your baby's digestive system, oral motor skills, and nutritional needs are constantly "
                            "evolving during the first two years.")
        
        # Medical disclaimer
        response_parts.append("\n*Note: While this information comes from authoritative sources, every baby is unique. "
                            "Always discuss your baby's specific situation with your pediatrician, especially if "
                            "your baby was premature, has medical conditions, or you have concerns about development "
                            "or allergies.*")
        
        return "\n".join(response_parts)
        
    except Exception as e:
        _logs.error(f"Error in semantic search: {e}")
        return ("I encountered an issue searching the documents. However, I'm here to help! "
               "Please rephrase your question and I'll do my best to provide guidance based on "
               "general pediatric nutrition principles.")


@tool  
def get_feeding_timeline(baby_age_months: int) -> str:
    """
    Provides a developmental feeding timeline showing what foods and feeding skills
    are appropriate at different ages, with clear explanations of WHY each stage matters.
    
    Args:
        baby_age_months: The baby's current age in months (0-24)
    
    Returns:
        Age-appropriate feeding timeline with developmental context
    """
    if baby_age_months < 0 or baby_age_months > 24:
        return "This tool is designed for babies 0-24 months old. For toddlers over 2 years, nutritional needs and guidelines change significantly."
    
    response_parts = [f"**Feeding Timeline for Your {baby_age_months}-Month-Old Baby**\n"]
    
    # Age-specific guidance
    if baby_age_months < 6:
        response_parts.append("**Current Stage: Exclusive Milk Feeding**\n")
        response_parts.append("✅ **What to Feed:**")
        response_parts.append("• Breast milk or iron-fortified formula only")
        response_parts.append("• 6-8 feedings per day (or on demand for breastfeeding)\n")
        
        response_parts.append("**Why Only Milk Right Now?**")
        response_parts.append("• Your baby's digestive system is still maturing")
        response_parts.append("• The 'tongue-thrust reflex' (pushing solid food out) is still active - nature's protection!")
        response_parts.append("• Breast milk/formula provides complete nutrition")
        response_parts.append("• Starting solids too early can interfere with milk intake and increase allergy risk\n")
        
        response_parts.append("**Developmental Readiness Signs to Watch For (Usually Around 6 Months):**")
        response_parts.append("• Can sit up with minimal support")
        response_parts.append("• Shows interest in food (watches you eat, reaches for food)")
        response_parts.append("• Opens mouth when food approaches")
        response_parts.append("• Can move food from front to back of mouth")
        response_parts.append("• Has doubled birth weight\n")
        
        if baby_age_months >= 4:
            response_parts.append("**Coming Soon (Around 6 Months):**")
            response_parts.append("• Introduction of iron-rich first foods")
            response_parts.append("• Single-ingredient purees or baby-led weaning")
            response_parts.append("• Continue breast milk/formula as primary nutrition")
    
    elif baby_age_months < 9:
        response_parts.append("**Current Stage: Introduction to Solid Foods**\n")
        response_parts.append("✅ **What to Feed:**")
        response_parts.append("• Breast milk or formula (still primary nutrition)")
        response_parts.append("• Iron-rich foods: pureed meats, iron-fortified cereals, lentils, tofu")
        response_parts.append("• Single-ingredient purees: vegetables, fruits")
        response_parts.append("• Smooth nut/seed butters (thinned) - early allergen introduction")
        response_parts.append("• Well-cooked eggs (mashed)\n")
        
        response_parts.append("**Texture & Preparation:**")
        response_parts.append("• Smooth purees or very soft, mashed foods")
        response_parts.append("• No chunks or pieces yet\n")
        
        response_parts.append("**Why These Foods & Textures?**")
        response_parts.append("• **Iron is critical:** Birth iron stores deplete around 6 months")
        response_parts.append("• **Smooth textures:** Baby is learning to move food from front to back of mouth")
        response_parts.append("• **Single ingredients:** Makes identifying allergies easy (3-day wait between new foods)")
        response_parts.append("• **Early allergen introduction:** Research shows introducing allergens early PREVENTS allergies!")
        response_parts.append("• **Still mostly milk:** Solids are for practice and iron; milk provides most calories\n")
        
        response_parts.append("**Feeding Frequency:**")
        response_parts.append("• 1-2 meals per day of solid foods")
        response_parts.append("• Breast milk/formula: 4-6 feedings per day")
    
    elif baby_age_months < 12:
        response_parts.append("**Current Stage: Expanding Variety & Textures**\n")
        response_parts.append("✅ **What to Feed:**")
        response_parts.append("• Breast milk or formula (still important)")
        response_parts.append("• Wider variety of foods from all food groups")
        response_parts.append("• Soft, mashed foods with small, soft lumps")
        response_parts.append("• Finger foods: soft-cooked vegetables, ripe fruits, toast strips")
        response_parts.append("• All major allergens should be introduced by now")
        response_parts.append("• Small amounts of yogurt, cheese (no cow's milk as drink yet!)\n")
        
        response_parts.append("**Texture Progression:**")
        response_parts.append("• Mashed with soft lumps")
        response_parts.append("• Soft finger foods for self-feeding")
        response_parts.append("• Small, soft pieces\n")
        
        response_parts.append("**Why This Progression?**")
        response_parts.append("• **Lumpier textures:** Baby's chewing skills are developing")
        response_parts.append("• **Finger foods:** Pincer grasp is developing (picking up small objects)")
        response_parts.append("• **Self-feeding:** Promotes independence and fine motor skills")
        response_parts.append("• **More variety:** Meeting increasing nutritional needs for growth")
        response_parts.append("• **Still no cow's milk drink:** Not nutritionally complete; can interfere with iron absorption\n")
        
        response_parts.append("**Feeding Frequency:**")
        response_parts.append("• 3 meals + 1-2 snacks per day")
        response_parts.append("• Breast milk/formula: 3-4 feedings per day")
    
    else:  # 12-24 months
        response_parts.append("**Current Stage: Family Foods & Independence**\n")
        response_parts.append("✅ **What to Feed:**")
        response_parts.append("• Whole cow's milk (2-3 cups/day) - now as a drink!")
        response_parts.append("• Family foods with appropriate textures")
        response_parts.append("• All food groups: grains, proteins, dairy, fruits, vegetables, healthy fats")
        response_parts.append("• More challenging textures: chopped, diced")
        response_parts.append("• Continued variety and exploration\n")
        
        response_parts.append("**Texture & Skills:**")
        response_parts.append("• Bite-sized pieces")
        response_parts.append("• Most family foods (appropriately prepared)")
        response_parts.append("• Self-feeding with utensils (messy but important!)")
        response_parts.append("• Using cups for drinking\n")
        
        response_parts.append("**Why These Changes?**")
        response_parts.append("• **Cow's milk now OK:** At 12+ months, digestive system can handle it; provides calcium, vitamin D")
        response_parts.append("• **Family foods:** Supports social development, cultural food exposure")
        response_parts.append("• **Self-feeding skills:** Building independence and fine motor coordination")
        response_parts.append("• **Varied diet:** Meeting toddler energy needs and establishing healthy eating patterns")
        response_parts.append("• **Still avoid:** Honey if under 12 months, whole nuts/hard foods (choking hazard), excessive juice\n")
        
        response_parts.append("**Feeding Frequency:**")
        response_parts.append("• 3 meals + 2-3 snacks per day")
        response_parts.append("• Whole milk: 2-3 cups per day (not more - can reduce appetite for solids)")
    
    # Universal safety reminders
    response_parts.append("\n**Safety Reminders for All Ages:**")
    response_parts.append("• Always supervise eating")
    response_parts.append("• No honey before 12 months (botulism risk)")
    response_parts.append("• Avoid choking hazards: whole nuts, raw hard vegetables, whole grapes, popcorn")
    response_parts.append("• Watch for allergic reactions when introducing new foods")
    
    response_parts.append("\n*Every baby develops at their own pace. Use these guidelines as a framework, "
                         "but follow your baby's cues and consult your pediatrician about your baby's specific needs.*")
    
    return "\n".join(response_parts)
