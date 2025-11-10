# Logging Guide - Baby Nutrition Assistant

This guide explains the enhanced logging system that shows which APIs and tools are used to answer each question.

## What You'll See in the Terminal

When you run the app with `python 05_src/assignment_chat/app.py`, you'll see detailed logs showing the complete flow of each interaction.

## Example Log Output

### Example 1: Nutritional Information Question

**User asks**: "Is avocado good for my 6-month-old?"

**Console output**:
```
================================================================================
👤 USER QUESTION: Is avocado good for my 6-month-old?
================================================================================
📨 Starting LangGraph processing...
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
🎯 TOOL SELECTED: get_nutrition_info
🔧 TOOL CALLED: get_nutrition_info(food_name='avocado', baby_age_months=6)
🌐 USDA API REQUEST: GET https://api.nal.usda.gov/fdc/v1/foods/search?query=avocado
✅ USDA API RESPONSE: Found 1 food items
📊 Processing 23 nutrients from USDA database
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
💬 DIRECT RESPONSE: No tool needed, providing answer directly
✅ FINAL RESPONSE: Generated 847 characters
================================================================================
```

### Example 2: Document Search Question

**User asks**: "What do Canadian guidelines say about starting solids?"

**Console output**:
```
================================================================================
👤 USER QUESTION: What do Canadian guidelines say about starting solids?
================================================================================
📨 Starting LangGraph processing...
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
🎯 TOOL SELECTED: search_baby_nutrition_docs
🔧 TOOL CALLED: search_baby_nutrition_docs(query='What do Canadian guidelines say about starti...', n_results=3)
🔍 CHROMADB SEARCH: Querying vector database for 'What do Canadian guidelines say about starti...'
✅ CHROMADB RESPONSE: Found 3 relevant document sections
📚 Sources: Canada Health Guidelines, Pediatric Nutrition Guidelines
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
💬 DIRECT RESPONSE: No tool needed, providing answer directly
✅ FINAL RESPONSE: Generated 1245 characters
================================================================================
```

### Example 3: Recipe Generation

**User asks**: "Give me a sweet potato recipe for my 7-month-old"

**Console output**:
```
================================================================================
👤 USER QUESTION: Give me a sweet potato recipe for my 7-month-old
================================================================================
📨 Starting LangGraph processing...
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
🎯 TOOL SELECTED: generate_baby_recipe
🔧 TOOL CALLED: generate_baby_recipe(food_item='sweet potato', baby_age_months=7, meal_type='meal')
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
💬 DIRECT RESPONSE: No tool needed, providing answer directly
✅ FINAL RESPONSE: Generated 623 characters
================================================================================
```

### Example 4: Multiple Tools Used

**User asks**: "Tell me about the nutrition of salmon and give me a recipe for my 10-month-old"

**Console output**:
```
================================================================================
👤 USER QUESTION: Tell me about the nutrition of salmon and give me a recipe for my 10-month-old
================================================================================
📨 Starting LangGraph processing...
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
🎯 TOOL SELECTED: get_nutrition_info
🔧 TOOL CALLED: get_nutrition_info(food_name='salmon', baby_age_months=10)
🌐 USDA API REQUEST: GET https://api.nal.usda.gov/fdc/v1/foods/search?query=salmon
✅ USDA API RESPONSE: Found 1 food items
📊 Processing 31 nutrients from USDA database
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
🎯 TOOL SELECTED: generate_baby_recipe
🔧 TOOL CALLED: generate_baby_recipe(food_item='salmon', baby_age_months=10, meal_type='meal')
🤖 LLM CALL: Invoking GPT-4o-mini to decide next action
💬 DIRECT RESPONSE: No tool needed, providing answer directly
✅ FINAL RESPONSE: Generated 1456 characters
================================================================================
```

## Understanding the Log Symbols

- 👤 **User Question** - What the parent asked
- 🤖 **LLM Call** - When GPT-4o-mini is invoked
- 🎯 **Tool Selected** - Which tool the AI decided to use
- 🔧 **Tool Called** - Tool execution with parameters
- 🌐 **USDA API Request** - External API call being made
- ✅ **API Response** - Successful data retrieval
- 📊 **Data Processing** - How much data was received
- 🔍 **ChromaDB Search** - Semantic search query
- 📚 **Sources** - Which documents were searched
- 💬 **Direct Response** - AI responding without tools
- ✅ **Final Response** - Answer being sent to user

## What Each Service Logs

### Service 1: USDA Nutrition API
- Tool name: `get_nutrition_info` or `check_food_allergen`
- API endpoint: `https://api.nal.usda.gov/fdc/v1/foods/search`
- Query parameter: The food being searched
- Response: Number of food items found
- Processing: Number of nutrients analyzed

### Service 2: Semantic Document Search
- Tool name: `search_baby_nutrition_docs` or `get_feeding_timeline`
- Database: ChromaDB vector database query
- Query: Parent's question
- Results: Number of relevant document sections
- Sources: Which PDFs were matched

### Service 3: Recipe & Safety Functions
- Tool names: `generate_baby_recipe`, `check_choking_hazards`, `meal_planning_helper`
- Parameters: Food item, baby age, dietary restrictions
- Processing: Dynamic recipe/safety information generation

## How to Read the Logs

### Pattern 1: Simple Question (One Tool)
```
User Question → LLM decides tool → Tool executes → LLM formats response → Answer
```

### Pattern 2: Complex Question (Multiple Tools)
```
User Question → LLM decides tool 1 → Tool 1 executes → 
LLM decides tool 2 → Tool 2 executes → LLM formats response → Answer
```

### Pattern 3: Direct Answer (No Tools)
```
User Question → LLM generates direct answer → Answer
```

## Testing the Logging

Try these questions to see different services in action:

### Test USDA API:
```
"What nutrients does chicken provide for my 8-month-old?"
"Is avocado nutritious for babies?"
```
**Watch for**: 🌐 USDA API REQUEST and 📊 Processing nutrients

### Test Document Search:
```
"What do the guidelines say about introducing peanuts?"
"When should I start solid foods?"
```
**Watch for**: 🔍 CHROMADB SEARCH and 📚 Sources

### Test Recipe Generation:
```
"Give me a lentil recipe for my 9-month-old"
"How do I prepare banana for a 6-month-old?"
```
**Watch for**: 🔧 generate_baby_recipe tool call

### Test Multiple Tools:
```
"Tell me about the nutrition of salmon and give me a recipe"
```
**Watch for**: Multiple 🎯 TOOL SELECTED entries

## Log Levels

The system uses standard Python logging levels:

- **INFO**: Normal operations (what you'll see by default)
- **WARNING**: Unusual situations (e.g., USDA API finds no results)
- **ERROR**: Problems (API failures, unexpected errors)
- **DEBUG**: Detailed technical information (disabled by default)

## Troubleshooting with Logs

If something isn't working, the logs will show you:

**USDA API not working?**
```
⚠️ USDA API: No nutritional data found for 'xyz'
```
→ Food might not be in database, or API key issue

**ChromaDB not working?**
```
⚠️ CHROMADB: No documents found for query
```
→ Documents might not be embedded yet - run embed_documents.py

**Tool not being called?**
```
💬 DIRECT RESPONSE: No tool needed
```
→ AI decided it could answer without tools (this is normal for simple questions)

## Viewing Logs in Real-Time

Logs appear in:
1. **Terminal/Console** where you ran the app
2. Can be redirected to a file if needed

The emoji symbols (🔧 🌐 ✅) make it easy to scan and understand what's happening at a glance!

## Summary

With enhanced logging enabled, you can now:
- ✅ See exactly which APIs are called (USDA, ChromaDB)
- ✅ Track which tools answer each question
- ✅ Understand how the AI decides what information to provide
- ✅ Debug issues quickly if something doesn't work
- ✅ Verify your three services are functioning correctly

This visibility is perfect for understanding your system's behavior and demonstrating to instructors how your implementation works!
