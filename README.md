# Claude CLI Python Wrapper

A simple Python wrapper for calling Claude CLI and getting responses programmatically.

## Features

- Simple Python interface for Claude CLI
- **Model selection with default model support**
- **Per-request model override capability**
- Synchronous response handling with timeout support
- Comprehensive error handling
- Easy integration into Python applications
- Command-line interface included

## 📖 Documentation

- **[📚 Comprehensive User Guide](USER_GUIDE.md)** - Complete guide with examples, best practices, and advanced usage patterns
- **[🎯 Quick Start](#usage)** - Basic usage examples below
- **[🚀 Interactive Examples](#command-line-usage)** - Try the examples with `python3 run_example.py`

## Installation

1. Make sure Claude CLI is installed and available in your PATH
2. Clone or download this project
3. Install dependencies (minimal - uses only Python standard library)

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from claude_wrapper import ClaudeCLI

# Initialize the wrapper
claude = ClaudeCLI()

# Simple question
response = claude.ask_simple("What is 2+2?")
print(response)

# Detailed response with error handling
result = claude.ask("Explain Python in one sentence")
if result["success"]:
    print(result["response"])
else:
    print(f"Error: {result['error']}")
```

### Model Selection

#### Setting a Default Model

```python
# Initialize with a default model
claude = ClaudeCLI(default_model="haiku")

# All requests will use haiku unless overridden
response = claude.ask_simple("What is Python?")  # Uses haiku
```

#### Override Model Per Request

```python
# Use default model for most requests
claude = ClaudeCLI(default_model="haiku")

# Quick question with default model
quick_answer = claude.ask_simple("What is 2+2?")

# Complex question with override model
complex_answer = claude.ask_simple(
    "Explain quantum computing in detail", 
    model="sonnet"
)
```

#### Smart Model Selection Strategy

```python
# Use fast model as default, override for complex tasks
claude = ClaudeCLI(default_model="haiku")

# Simple tasks - use default (fast)
math_result = claude.ask_simple("Calculate 15 * 23")
definition = claude.ask_simple("What is HTTP?")

# Complex tasks - override with powerful model
analysis = claude.ask_simple(
    "Analyze the time complexity of quicksort algorithm",
    model="sonnet"
)

creative_writing = claude.ask_simple(
    "Write a creative story about AI",
    model="sonnet"
)
```

#### Model Comparison

```python
# Compare responses from different models
prompt = "Explain machine learning"
models = ["haiku", "sonnet", "opus"]

for model in models:
    response = claude.ask_simple(prompt, model=model)
    print(f"Model {model}: {response}")
```

### Advanced Usage

```python
# Custom Claude CLI path with default model
claude = ClaudeCLI(
    claude_cli_path="/path/to/claude",
    default_model="sonnet"
)

# With timeout and model override
result = claude.ask(
    "Complex question", 
    model="opus",
    timeout=120
)

# Check if Claude CLI is available
if claude.is_available():
    response = claude.ask_simple("Your question here")
```

### Available Models

Common Claude models you can use:
- `haiku` - Fast, efficient for simple tasks
- `sonnet` - Balanced performance and capability  
- `opus` - Most capable, best for complex tasks

*Note: Available models depend on your Claude CLI configuration and access.*

### Command Line Usage

```bash
# Run the wrapper directly
python claude_wrapper.py "What is machine learning?"

# Run the example
python example.py
```

## API Reference

### ClaudeCLI Class

#### `__init__(claude_cli_path="claude", default_model=None)`
Initialize the wrapper with optional custom CLI path and default model.

**Parameters:**
- `claude_cli_path` (str): Path to Claude CLI executable (default: "claude")
- `default_model` (str, optional): Default model for all requests (e.g., "haiku", "sonnet", "opus")

**Examples:**
```python
# Basic initialization
claude = ClaudeCLI()

# With custom CLI path
claude = ClaudeCLI(claude_cli_path="/usr/local/bin/claude")

# With default model
claude = ClaudeCLI(default_model="haiku")

# With both custom path and default model
claude = ClaudeCLI(
    claude_cli_path="/usr/local/bin/claude",
    default_model="sonnet"
)
```

#### `ask(prompt, model=None, timeout=60)`
Send a prompt and get detailed response with metadata.

**Parameters:**
- `prompt` (str): The question or prompt to send to Claude
- `model` (str, optional): Model to use for this request (overrides default_model)
- `timeout` (int): Timeout in seconds (default: 60)

**Returns:**
```python
{
    "success": bool,        # True if request succeeded
    "response": str,        # Claude's response text
    "error": str or None,   # Error message if failed
    "return_code": int      # Process return code
}
```

**Examples:**
```python
# Basic usage
result = claude.ask("What is Python?")

# With model override
result = claude.ask("Complex question", model="sonnet")

# With custom timeout
result = claude.ask("Long analysis", model="opus", timeout=180)
```

#### `ask_simple(prompt, model=None, timeout=60)`
Send a prompt and get just the response text (simplified version).

**Parameters:**
- `prompt` (str): The question or prompt to send to Claude
- `model` (str, optional): Model to use for this request (overrides default_model)  
- `timeout` (int): Timeout in seconds (default: 60)

**Returns:**
- `str`: Claude's response text, or error message if failed

**Examples:**
```python
# Basic usage
response = claude.ask_simple("What is 2+2?")

# With model selection
response = claude.ask_simple("Write a poem", model="sonnet")
```

#### `is_available()`
Check if Claude CLI is available and working.

**Returns:**
- `bool`: True if Claude CLI is accessible, False otherwise

**Example:**
```python
if claude.is_available():
    response = claude.ask_simple("Your question")
else:
    print("Claude CLI not found")
```

## Integration Examples

### Web Application with Model Selection

```python
from flask import Flask, request, jsonify
from claude_wrapper import ClaudeCLI

app = Flask(__name__)
# Initialize with fast model as default
claude = ClaudeCLI(default_model="haiku")

@app.route('/ask', methods=['POST'])
def ask_claude():
    data = request.json
    prompt = data.get('prompt')
    model = data.get('model')  # Optional model override
    
    result = claude.ask(prompt, model=model)
    return jsonify(result)

@app.route('/quick-answer', methods=['POST'])
def quick_answer():
    """Fast endpoint for simple questions"""
    prompt = request.json.get('prompt')
    # Uses default haiku model for speed
    response = claude.ask_simple(prompt)
    return {"answer": response}

@app.route('/detailed-analysis', methods=['POST'])
def detailed_analysis():
    """Powerful endpoint for complex analysis"""
    prompt = request.json.get('prompt')
    # Override to use more capable model
    response = claude.ask_simple(prompt, model="sonnet")
    return {"analysis": response}
```

### Intelligent Task Router

```python
import re
from claude_wrapper import ClaudeCLI

class IntelligentClaude:
    def __init__(self):
        self.claude = ClaudeCLI(default_model="haiku")
    
    def smart_ask(self, prompt):
        """Automatically select best model based on prompt complexity"""
        
        # Simple patterns that suggest complex tasks
        complex_indicators = [
            r'explain.*detail', r'analyze', r'compare.*contrast',
            r'write.*story', r'create.*code', r'design.*system'
        ]
        
        # Check if prompt suggests complex task
        is_complex = any(re.search(pattern, prompt.lower()) 
                        for pattern in complex_indicators)
        
        # Choose model based on complexity
        if is_complex or len(prompt) > 100:
            model = "sonnet"
            print(f"Using {model} for complex task")
        else:
            model = None  # Use default haiku
            print("Using default haiku for simple task")
            
        return self.claude.ask_simple(prompt, model=model)

# Usage
intelligent_claude = IntelligentClaude()

# Simple question -> uses haiku
response1 = intelligent_claude.smart_ask("What is 2+2?")

# Complex question -> uses sonnet  
response2 = intelligent_claude.smart_ask("Analyze the pros and cons of microservices architecture")
```

### Batch Processing with Model Selection

```python
from claude_wrapper import ClaudeCLI

# Define different types of tasks with appropriate models
tasks = [
    {"prompt": "What is 15 * 23?", "type": "math", "model": "haiku"},
    {"prompt": "Explain quantum computing", "type": "explanation", "model": "sonnet"},
    {"prompt": "Write a creative poem about AI", "type": "creative", "model": "sonnet"},
    {"prompt": "What's the capital of France?", "type": "factual", "model": "haiku"},
]

claude = ClaudeCLI(default_model="haiku")
results = []

for task in tasks:
    print(f"Processing {task['type']} task with {task['model']} model")
    
    response = claude.ask_simple(
        task["prompt"], 
        model=task["model"]
    )
    
    results.append({
        "prompt": task["prompt"],
        "type": task["type"], 
        "model": task["model"],
        "response": response
    })

# Print results
for result in results:
    print(f"\n{result['type'].title()} ({result['model']}):")
    print(f"Q: {result['prompt']}")
    print(f"A: {result['response']}")
```

### Chatbot with Context and Model Management

```python
from claude_wrapper import ClaudeCLI
from datetime import datetime

class ContextAwareChatbot:
    def __init__(self):
        self.claude = ClaudeCLI(default_model="haiku")
        self.conversation_history = []
        
    def chat(self, user_input, use_context=True):
        # Build context from conversation history
        if use_context and self.conversation_history:
            context = "\n".join([
                f"User: {item['user']}\nClaude: {item['claude']}" 
                for item in self.conversation_history[-3:]  # Last 3 exchanges
            ])
            full_prompt = f"Previous conversation:\n{context}\n\nUser: {user_input}"
            
            # Use more capable model for context-aware responses
            model = "sonnet"
        else:
            full_prompt = user_input
            model = None  # Use default haiku
        
        # Get response
        response = self.claude.ask_simple(full_prompt, model=model)
        
        # Store in conversation history
        self.conversation_history.append({
            "user": user_input,
            "claude": response,
            "timestamp": datetime.now(),
            "model": model or "haiku"
        })
        
        return response

# Usage
chatbot = ContextAwareChatbot()

# Simple greeting
response1 = chatbot.chat("Hello!")  # Uses haiku

# Follow-up with context
response2 = chatbot.chat("What did I just say?")  # Uses sonnet with context

print(f"Response 1: {response1}")
print(f"Response 2: {response2}")
```

### Cost-Optimized Usage Pattern

```python
from claude_wrapper import ClaudeCLI
import time

class CostOptimizedClaude:
    def __init__(self):
        self.claude = ClaudeCLI(default_model="haiku")  # Cheapest as default
        self.usage_stats = {"haiku": 0, "sonnet": 0, "opus": 0}
    
    def ask_with_fallback(self, prompt, max_model="sonnet"):
        """Try with cheaper model first, fallback to better model if needed"""
        
        models_hierarchy = ["haiku", "sonnet", "opus"]
        max_index = models_hierarchy.index(max_model)
        
        for i, model in enumerate(models_hierarchy[:max_index + 1]):
            try:
                response = self.claude.ask_simple(prompt, model=model)
                self.usage_stats[model] += 1
                
                # Simple check for unsatisfactory response
                if len(response) > 50 and "Error:" not in response:
                    print(f"✅ Satisfied with {model} response")
                    return response
                else:
                    print(f"⚠️ {model} response unsatisfactory, trying next model...")
                    continue
                    
            except Exception as e:
                print(f"❌ {model} failed: {e}")
                continue
        
        return "All models failed"
    
    def get_usage_stats(self):
        return self.usage_stats

# Usage
cost_claude = CostOptimizedClaude()

# Try cost-optimized approach
response = cost_claude.ask_with_fallback(
    "Explain machine learning algorithms in detail",
    max_model="sonnet"
)

print("Usage stats:", cost_claude.get_usage_stats())
```

## Requirements

- Python 3.7+
- Claude CLI installed and accessible
- No additional Python dependencies required

## Error Handling

The wrapper handles common errors:
- Claude CLI not found
- Timeout errors
- Process execution errors
- Invalid responses

## License

MIT License