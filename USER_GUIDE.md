# Claude CLI Python Wrapper - Comprehensive User Guide

Welcome to the complete guide for using the Claude CLI Python Wrapper! This guide covers everything from basic setup to advanced usage patterns with real-world examples.

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Claude CLI installed and accessible in your PATH
- Basic familiarity with Python

### Installation
```bash
# Clone the repository
git clone <your-repo-url>
cd claude-cli-call

# No additional dependencies needed (uses Python standard library)
```

### Basic Usage Test
```bash
# Test if everything works
python3 claude_wrapper.py "What is 2+2?"
```

---

## 📚 Core Components

### 1. Base Wrapper (`claude_wrapper.py`)
The foundation of all functionality:

```python
from claude_wrapper import ClaudeCLI

# Initialize
claude = ClaudeCLI(default_model="haiku")

# Simple usage
response = claude.ask_simple("Your question here")
print(response)

# Detailed usage
result = claude.ask("Your question", model="sonnet", timeout=120)
if result["success"]:
    print(result["response"])
else:
    print(f"Error: {result['error']}")
```

**Key Methods:**
- `ask()` - Returns detailed response with metadata
- `ask_simple()` - Returns just the response text
- `is_available()` - Check if Claude CLI is working

---

## 🎯 Use Cases & Examples

### 1. Web Application (`examples/web_app.py`)

**What it does:** Full-featured Flask web interface with multiple endpoints for different use cases.

**Features:**
- Interactive web UI
- Multiple API endpoints
- Model selection interface
- Error handling and response formatting

**How to run:**
```bash
# Install Flask first
pip install flask

# Run the web application
python3 examples/web_app.py
```

**Access:** Open http://localhost:5000 in your browser

**API Endpoints:**
- `POST /ask` - General endpoint with model selection
- `POST /quick-answer` - Fast responses using haiku
- `POST /detailed-analysis` - Complex analysis using sonnet
- `GET /health` - Health check
- `GET /models` - Available models info

**Example API Usage:**
```bash
# Quick answer
curl -X POST http://localhost:5000/quick-answer \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is Python?"}'

# With model selection
curl -X POST http://localhost:5000/ask \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain quantum computing", "model": "sonnet"}'
```

### 2. Intelligent Task Router (`examples/intelligent_router.py`)

**What it does:** Automatically selects the best model based on task complexity using pattern matching and heuristics.

**Features:**
- Pattern-based complexity analysis
- Automatic model selection
- Usage statistics tracking
- Custom pattern support
- Interactive testing mode

**How to run:**
```bash
python3 examples/intelligent_router.py
```

**Key Features:**

**Smart Analysis:**
```python
from examples.intelligent_router import IntelligentClaude

intelligent = IntelligentClaude()

# Automatically selects appropriate model
result = intelligent.smart_ask("What is 2+2?")  # Uses haiku
result = intelligent.smart_ask("Analyze microservices architecture")  # Uses sonnet
```

**Batch Processing:**
```python
prompts = [
    "What's the capital of France?",
    "Explain machine learning in detail",
    "Write a creative story about AI"
]

results = intelligent.batch_process(prompts)
```

**Add Custom Patterns:**
```python
intelligent.add_custom_pattern("complex", r"research.*thoroughly")
```

### 3. Batch Processor (`examples/batch_processor.py`)

**What it does:** Efficiently process multiple tasks with intelligent model selection, parallel processing, and detailed reporting.

**Features:**
- Sequential and parallel processing
- Task categorization and model assignment
- Detailed statistics and reporting
- JSON export capabilities
- Progress tracking

**How to run:**
```bash
python3 examples/batch_processor.py
```

**Usage Patterns:**

**Sequential Processing (Safer):**
```python
from examples.batch_processor import BatchProcessor

processor = BatchProcessor(default_model="haiku")

tasks = [
    {"prompt": "What is 15 * 23?", "type": "math", "model": "haiku"},
    {"prompt": "Explain photosynthesis", "type": "explanation", "model": "sonnet"},
    {"prompt": "Write a poem about AI", "type": "creative", "model": "sonnet"}
]

results = processor.process_batch_sequential(tasks)
processor.save_results("my_results.json")
```

**Parallel Processing (Faster):**
```python
# Process multiple tasks simultaneously
processor = BatchProcessor(max_workers=3)
results = processor.process_batch_parallel(tasks)
```

**Create Tasks from Lists:**
```python
prompts = ["Question 1", "Question 2", "Question 3"]
task_types = ["factual", "explanation", "analysis"]
models = ["haiku", "sonnet", "sonnet"]

tasks = processor.create_task_batch(prompts, task_types, models)
```

### 4. Context-Aware Chatbot (`examples/chatbot.py`)

**What it does:** Intelligent conversational AI that maintains context, manages conversation history, and selects models based on conversation needs.

**Features:**
- Automatic context detection
- Conversation history management
- Intelligent model selection for conversations
- Save/load conversations
- Interactive commands
- Statistics tracking

**How to run:**
```bash
python3 examples/chatbot.py
```

**Key Capabilities:**

**Context-Aware Conversations:**
```python
from examples.chatbot import ContextAwareChatbot

chatbot = ContextAwareChatbot(max_context_turns=5)

# First message
result1 = chatbot.chat("Tell me about Python programming")

# Follow-up with automatic context
result2 = chatbot.chat("What are its main advantages?")  # Automatically uses context
```

**Interactive Commands:**
- `/stats` - Show conversation statistics
- `/context` - View recent conversation context
- `/clear` - Clear conversation history
- `/summary` - Generate conversation summary
- `/save` - Save conversation to file
- `/quit` - Exit chatbot

**Advanced Features:**
```python
# Force context usage
result = chatbot.chat("Continue the discussion", force_context=True)

# Force specific model
result = chatbot.chat("Write a poem", force_model="sonnet")

# Get conversation summary
summary = chatbot.get_conversation_summary()

# Save conversation
chatbot.save_conversation("my_conversation.json")
```

### 5. Cost Optimizer (`examples/cost_optimizer.py`)

**What it does:** Intelligent cost management with budget tracking, fallback strategies, and usage optimization.

**Features:**
- Budget management and tracking
- Multiple fallback strategies
- Cost estimation and monitoring
- Usage analytics and reporting
- Intelligent model selection for cost optimization

**How to run:**
```bash
python3 examples/cost_optimizer.py
```

**Usage Strategies:**

**Budget-Based Usage:**
```python
from examples.cost_optimizer import CostOptimizedClaude

# Set daily budget limit
optimizer = CostOptimizedClaude(budget_limit=5.0)  # $5 daily limit

# Ask with fallback strategy
result = optimizer.ask_with_fallback(
    "Explain machine learning",
    max_model="sonnet",
    strategy="balanced"  # cost_first, quality_first, balanced
)
```

**Strategies Explained:**
- **cost_first**: Try cheapest models first
- **quality_first**: Try most capable models first, fallback if needed
- **balanced**: Analyze task complexity and start with appropriate model

**Budget Management:**
```python
# Check cost analysis
analysis = optimizer.get_cost_analysis()
print(f"Budget used: ${analysis['budget']['today_used']}")
print(f"Remaining: ${analysis['budget']['remaining']}")

# Ask within specific cost limit
result = optimizer.ask_within_budget("Simple question", max_cost=0.001)
```

**Usage Reports:**
```python
# Generate detailed usage report
report_file = optimizer.save_usage_report()
```

---

## 🔧 Advanced Configuration

### Model Selection Guidelines

**Haiku (Fast & Cheap):**
- Simple questions and answers
- Basic math calculations
- Quick factual lookups
- Short translations
- Simple explanations

**Sonnet (Balanced):**
- Detailed explanations
- Creative writing
- Code generation
- Analysis tasks
- Complex conversations

**Opus (Most Capable - if available):**
- Complex research tasks
- Long-form content creation
- Advanced reasoning
- Detailed analysis
- Complex coding problems

### Performance Tips

1. **Use Default Models Wisely:**
   ```python
   # For mostly simple tasks
   claude = ClaudeCLI(default_model="haiku")
   
   # For balanced usage
   claude = ClaudeCLI(default_model="sonnet")
   ```

2. **Batch Processing Optimization:**
   ```python
   # Sequential for API rate limits
   processor.process_batch_sequential(tasks)
   
   # Parallel for speed (monitor rate limits)
   processor.process_batch_parallel(tasks, max_workers=2)
   ```

3. **Context Management:**
   ```python
   # Limit context for cost optimization
   chatbot = ContextAwareChatbot(max_context_turns=3)
   
   # Clear context periodically
   chatbot.clear_context(keep_last_n=2)
   ```

---

## 🛠 Integration Patterns

### 1. Simple Integration
```python
from claude_wrapper import ClaudeCLI

claude = ClaudeCLI(default_model="haiku")

def answer_question(question):
    return claude.ask_simple(question)

# Usage
answer = answer_question("What is machine learning?")
```

### 2. Error-Resilient Integration
```python
def safe_ask_claude(question, retries=3):
    claude = ClaudeCLI()
    
    for attempt in range(retries):
        try:
            result = claude.ask(question, timeout=30)
            if result["success"]:
                return result["response"]
        except Exception as e:
            if attempt == retries - 1:
                return f"Error after {retries} attempts: {e}"
            time.sleep(1)  # Wait before retry
```

### 3. Model Selection Integration
```python
def intelligent_ask(question):
    claude = ClaudeCLI(default_model="haiku")
    
    # Analyze question complexity
    if len(question) > 100 or "analyze" in question.lower():
        model = "sonnet"
    else:
        model = None  # Use default
    
    return claude.ask_simple(question, model=model)
```

---

## 📊 Monitoring & Analytics

### Usage Tracking
All examples include built-in usage tracking:

```python
# Intelligent Router
stats = intelligent_claude.get_usage_stats()

# Batch Processor
processor.print_summary()

# Chatbot
stats = chatbot.get_statistics()

# Cost Optimizer
analysis = optimizer.get_cost_analysis()
```

### Export Capabilities
- JSON exports for all data
- Conversation history preservation
- Usage reports with recommendations
- Batch processing results

---

## 🚨 Best Practices

### 1. Error Handling
```python
# Always check for success
result = claude.ask("Your question")
if result["success"]:
    # Process response
    print(result["response"])
else:
    # Handle error
    logger.error(f"Claude request failed: {result['error']}")
```

### 2. Timeout Management
```python
# Set appropriate timeouts for different tasks
quick_result = claude.ask("Simple question", timeout=30)
complex_result = claude.ask("Complex analysis", timeout=180)
```

### 3. Model Selection
```python
# Use specific models for specific tasks
math_answer = claude.ask_simple("2+2", model="haiku")
story = claude.ask_simple("Write a story", model="sonnet")
```

### 4. Cost Management
```python
# Monitor usage regularly
if optimizer.get_cost_analysis()["budget"]["percentage_used"] > 80:
    print("Warning: Approaching budget limit")
```

---

## 🔍 Troubleshooting

### Common Issues

**1. Claude CLI Not Found**
```bash
# Check if Claude CLI is installed
which claude

# If not found, install Claude CLI first
# Then ensure it's in your PATH
```

**2. Permission Errors**
```bash
# Make sure Claude CLI is executable
chmod +x /path/to/claude
```

**3. Timeout Issues**
```python
# Increase timeout for complex tasks
result = claude.ask("Complex task", timeout=300)
```

**4. Model Not Available**
```python
# Check available models
result = claude.ask("test", model="haiku")
if not result["success"] and "model" in result["error"]:
    print("Model not available, using default")
```

### Debugging Tips

**Enable Verbose Output:**
```python
# For intelligent router
result = intelligent.smart_ask("question", explain_reasoning=True)

# For chatbot
result = chatbot.chat("message", explain_reasoning=True)
```

**Test Connectivity:**
```python
if claude.is_available():
    print("✅ Claude CLI is working")
else:
    print("❌ Claude CLI issues detected")
```

---

## 📈 Performance Optimization

### 1. Batch Processing
- Use batch processing for multiple similar tasks
- Choose appropriate concurrency levels
- Monitor API rate limits

### 2. Caching
```python
# Simple caching example
cache = {}
def cached_ask(question):
    if question in cache:
        return cache[question]
    
    response = claude.ask_simple(question)
    cache[question] = response
    return response
```

### 3. Model Efficiency
- Use haiku for simple tasks
- Reserve sonnet/opus for complex tasks
- Implement intelligent fallback strategies

---

## 🎓 Example Projects

### 1. Customer Support Bot
```python
# Combine chatbot with cost optimization
support_bot = ContextAwareChatbot(default_model="haiku")
cost_optimizer = CostOptimizedClaude(budget_limit=10.0)

def handle_support_query(query, customer_id):
    # Use context for follow-up questions
    response = support_bot.chat(query)
    
    # Log for analytics
    log_interaction(customer_id, query, response)
    
    return response["response"]
```

### 2. Content Generation Pipeline
```python
# Use batch processor for content generation
processor = BatchProcessor(default_model="sonnet", max_workers=2)

content_tasks = [
    {"prompt": f"Write blog intro about {topic}", "type": "content"}
    for topic in topics
]

results = processor.process_batch_parallel(content_tasks)
```

### 3. Research Assistant
```python
# Use intelligent router for varied research tasks
assistant = IntelligentClaude()

def research_topic(topic):
    # Generate research questions
    questions = [
        f"What is {topic}?",
        f"What are the key benefits of {topic}?",
        f"What are the challenges with {topic}?",
        f"What are the future trends in {topic}?"
    ]
    
    # Process with intelligent routing
    results = assistant.batch_process(questions)
    return compile_research_report(results)
```

---

## 🔮 Future Enhancements

The wrapper is designed to be extensible. You can:

1. **Add New Models**: Update model configurations
2. **Custom Strategies**: Implement your own fallback strategies  
3. **Enhanced Analytics**: Add custom metrics tracking
4. **Integration Middleware**: Add authentication, logging, etc.
5. **Async Support**: Implement async versions of methods

---

## 📞 Support & Resources

- **Examples Directory**: `/examples/` contains all working implementations
- **Test Each Component**: Each example can be run independently
- **Start Simple**: Begin with basic `claude_wrapper.py` usage
- **Scale Up**: Add complexity with intelligent routing and optimization

---

## 🎉 Getting Started Checklist

- [ ] Install Claude CLI and verify it works
- [ ] Test basic wrapper: `python3 claude_wrapper.py "test"`
- [ ] Try the web app: `python3 examples/web_app.py`
- [ ] Experiment with intelligent routing: `python3 examples/intelligent_router.py`
- [ ] Test batch processing: `python3 examples/batch_processor.py`
- [ ] Try the chatbot: `python3 examples/chatbot.py`
- [ ] Explore cost optimization: `python3 examples/cost_optimizer.py`
- [ ] Build your own integration using the patterns above

**You're now ready to build powerful applications with Claude CLI!** 🚀