#!/usr/bin/env python3
"""
Example usage of the Claude CLI wrapper
"""

from claude_wrapper import ClaudeCLI


def main():
    # Example 1: Initialize without default model
    print("Example 1: Basic usage without default model")
    claude = ClaudeCLI()
    
    # Check if Claude CLI is available
    if not claude.is_available():
        print("❌ Claude CLI is not available. Please ensure it's installed and in your PATH.")
        return
    
    print("✅ Claude CLI is available!")
    print("-" * 50)
    
    # Simple question without specifying model
    response = claude.ask_simple("What is 2+2?")
    print(f"Response (no model specified): {response}")
    print()
    
    # Example 2: Initialize with default model
    print("Example 2: Using default model")
    claude_with_default = ClaudeCLI(default_model="haiku")
    response = claude_with_default.ask_simple("What is Python?")
    print(f"Response (using default haiku model): {response}")
    print()
    
    # Example 3: Override default model for specific request
    print("Example 3: Override default model")
    result = claude_with_default.ask("Explain machine learning briefly", model="sonnet")
    if result["success"]:
        print(f"Response (overridden to sonnet): {result['response']}")
    else:
        print(f"Error: {result['error']}")
    print()
    
    # Example 4: Different models for different use cases
    print("Example 4: Different models for different tasks")
    claude_adaptive = ClaudeCLI(default_model="haiku")  # Fast model as default
    
    tasks = [
        ("Quick math", "What is 15 * 23?", "haiku"),
        ("Creative writing", "Write a haiku about coding", "sonnet"),
        ("Complex analysis", "Explain the time complexity of quicksort", "sonnet")
    ]
    
    for task_name, prompt, model in tasks:
        print(f"Task: {task_name} (using {model})")
        if model == claude_adaptive.default_model:
            # Use default model
            response = claude_adaptive.ask_simple(prompt)
        else:
            # Override model
            response = claude_adaptive.ask_simple(prompt, model=model)
        print(f"Response: {response}")
        print("-" * 30)
    
    # Example 5: Model comparison
    print("Example 5: Compare responses from different models")
    prompt = "What is artificial intelligence?"
    models = ["haiku", "sonnet"]
    
    for model in models:
        print(f"Model: {model}")
        response = claude.ask_simple(prompt, model=model)
        print(f"Response: {response}")
        print("-" * 30)


if __name__ == "__main__":
    main()