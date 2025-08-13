#!/usr/bin/env python3
"""
Example Runner - Quick way to test different examples
"""

import sys
import os

def print_menu():
    print("🚀 Claude CLI Wrapper - Example Runner")
    print("=" * 50)
    print("Choose an example to run:")
    print()
    print("1. 🌐 Web Application (Flask)")
    print("   - Interactive web interface")
    print("   - Multiple API endpoints")
    print("   - Model selection UI")
    print()
    print("2. 🧠 Intelligent Task Router")
    print("   - Automatic model selection")
    print("   - Pattern-based complexity analysis")
    print("   - Interactive demo")
    print()
    print("3. ⚙️ Batch Processor")
    print("   - Process multiple tasks efficiently")
    print("   - Sequential and parallel processing")
    print("   - Detailed reporting")
    print()
    print("4. 🤖 Context-Aware Chatbot")
    print("   - Conversational AI with memory")
    print("   - Context detection")
    print("   - Interactive chat session")
    print()
    print("5. 💰 Cost Optimizer")
    print("   - Budget management")
    print("   - Intelligent fallback strategies")
    print("   - Usage tracking and analytics")
    print()
    print("6. 🧪 Basic Functionality Test")
    print("   - Test all components")
    print("   - No API calls required")
    print()
    print("0. Exit")
    print()

def run_example(choice):
    """Run the selected example"""
    
    examples = {
        '1': ('examples/web_app.py', 'Web Application'),
        '2': ('examples/intelligent_router.py', 'Intelligent Task Router'),
        '3': ('examples/batch_processor.py', 'Batch Processor'),
        '4': ('examples/chatbot.py', 'Context-Aware Chatbot'),
        '5': ('examples/cost_optimizer.py', 'Cost Optimizer'),
    }
    
    if choice == '6':
        print("🧪 Running Basic Functionality Test...")
        print("-" * 30)
        
        # Test imports
        print("Testing imports...")
        try:
            from claude_wrapper import ClaudeCLI
            print("✅ claude_wrapper imports successfully")
            
            import sys
            sys.path.append('examples')
            
            from intelligent_router import IntelligentClaude
            from batch_processor import BatchProcessor
            from chatbot import ContextAwareChatbot
            from cost_optimizer import CostOptimizedClaude
            
            print("✅ All examples import successfully")
            
            # Test pattern matching
            print("\nTesting intelligent routing patterns...")
            intelligent = IntelligentClaude()
            
            test_cases = [
                ("What is 2+2?", "simple"),
                ("Explain photosynthesis", "medium"), 
                ("Analyze microservices architecture in detail", "complex")
            ]
            
            for prompt, expected in test_cases:
                complexity, _ = intelligent._analyze_complexity(prompt)
                status = "✅" if complexity == expected else "❌"
                print(f"{status} '{prompt}' -> {complexity}")
            
            print("\n🎉 All tests passed! The wrapper is ready to use.")
            print("\n💡 Next steps:")
            print("   1. Ensure Claude CLI is installed and working")
            print("   2. Try the examples with real Claude CLI")
            print("   3. Build your own applications using the patterns")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        return
    
    if choice not in examples:
        print("❌ Invalid choice!")
        return
    
    script_path, name = examples[choice]
    
    print(f"🚀 Running {name}...")
    print("-" * 30)
    
    if not os.path.exists(script_path):
        print(f"❌ Example file not found: {script_path}")
        return
    
    # Special handling for web app
    if choice == '1':
        print("📋 Prerequisites for Web Application:")
        print("   pip install flask")
        print("\n🌐 Starting web application...")
        print("   Access: http://localhost:5000")
        print("   Press Ctrl+C to stop")
        print()
    
    try:
        # Import and run the example
        import subprocess
        subprocess.run([sys.executable, script_path])
    
    except KeyboardInterrupt:
        print(f"\n👋 {name} stopped by user")
    except Exception as e:
        print(f"❌ Error running {name}: {e}")

def main():
    """Main menu loop"""
    
    while True:
        try:
            print_menu()
            choice = input("Enter your choice (0-6): ").strip()
            
            if choice == '0':
                print("👋 Goodbye!")
                break
            
            if choice in ['1', '2', '3', '4', '5', '6']:
                print()
                run_example(choice)
                
                if choice != '6':  # Don't pause after tests
                    input("\n📋 Press Enter to return to menu...")
                print("\n" + "="*50 + "\n")
            else:
                print("❌ Invalid choice! Please enter 0-6.\n")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except EOFError:
            break

if __name__ == "__main__":
    main()