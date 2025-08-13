#!/usr/bin/env python3
"""
Cost-Optimized Usage Pattern - Intelligent model selection with fallback and cost tracking
"""

import sys
import os
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

# Add parent directory to path to import claude_wrapper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_wrapper import ClaudeCLI


@dataclass
class ModelCost:
    """Model cost configuration"""
    name: str
    cost_per_1k_tokens: float
    speed_multiplier: float  # Higher = faster
    capability_score: int    # 1-10, higher = more capable


class CostOptimizedClaude:
    """Cost-optimized Claude wrapper with intelligent fallback and usage tracking"""
    
    def __init__(self, budget_limit: float = 10.0):  # Daily budget in dollars
        self.claude = ClaudeCLI(default_model="haiku")
        self.budget_limit = budget_limit
        self.daily_usage = {}
        self.total_usage = {
            "requests": 0,
            "estimated_cost": 0.0,
            "tokens_used": 0,
            "model_usage": {}
        }
        
        # Model configurations (example pricing, adjust based on actual costs)
        self.models = {
            "haiku": ModelCost("haiku", 0.00025, 3.0, 6),      # Fastest, cheapest
            "sonnet": ModelCost("sonnet", 0.003, 2.0, 8),      # Balanced
            "opus": ModelCost("opus", 0.015, 1.0, 10)          # Most capable, expensive
        }
        
        self.model_hierarchy = ["haiku", "sonnet", "opus"]
        self.fallback_strategies = {
            "cost_first": self._cost_first_strategy,
            "quality_first": self._quality_first_strategy,
            "balanced": self._balanced_strategy
        }
    
    def _estimate_tokens(self, text: str) -> int:
        """Rough token estimation (4 characters ≈ 1 token)"""
        return max(1, len(text) // 4)
    
    def _estimate_cost(self, prompt: str, response: str, model: str) -> float:
        """Estimate cost for a request"""
        if model not in self.models:
            model = "haiku"  # Fallback
        
        model_config = self.models[model]
        total_tokens = self._estimate_tokens(prompt) + self._estimate_tokens(response)
        
        return (total_tokens / 1000) * model_config.cost_per_1k_tokens
    
    def _get_today_usage(self) -> Dict[str, Any]:
        """Get today's usage statistics"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        if today not in self.daily_usage:
            self.daily_usage[today] = {
                "requests": 0,
                "estimated_cost": 0.0,
                "model_usage": {}
            }
        
        return self.daily_usage[today]
    
    def _update_usage(self, model: str, estimated_cost: float):
        """Update usage statistics"""
        today_usage = self._get_today_usage()
        
        # Update daily usage
        today_usage["requests"] += 1
        today_usage["estimated_cost"] += estimated_cost
        today_usage["model_usage"][model] = today_usage["model_usage"].get(model, 0) + 1
        
        # Update total usage
        self.total_usage["requests"] += 1
        self.total_usage["estimated_cost"] += estimated_cost
        self.total_usage["model_usage"][model] = self.total_usage["model_usage"].get(model, 0) + 1
    
    def _check_budget(self, estimated_cost: float) -> bool:
        """Check if request fits within budget"""
        today_usage = self._get_today_usage()
        projected_cost = today_usage["estimated_cost"] + estimated_cost
        
        return projected_cost <= self.budget_limit
    
    def _cost_first_strategy(self, prompt: str, max_model: str) -> List[str]:
        """Strategy: Try cheapest models first"""
        max_index = self.model_hierarchy.index(max_model)
        return self.model_hierarchy[:max_index + 1]
    
    def _quality_first_strategy(self, prompt: str, max_model: str) -> List[str]:
        """Strategy: Try most capable model first, fallback to cheaper"""
        max_index = self.model_hierarchy.index(max_model)
        return list(reversed(self.model_hierarchy[:max_index + 1]))
    
    def _balanced_strategy(self, prompt: str, max_model: str) -> List[str]:
        """Strategy: Try medium model first, then adjust based on complexity"""
        
        # Analyze prompt complexity
        complex_indicators = [
            "analyze", "compare", "write", "create", "design", "explain in detail",
            "step by step", "comprehensive", "thorough", "elaborate"
        ]
        
        is_complex = any(indicator in prompt.lower() for indicator in complex_indicators)
        is_long = len(prompt) > 200
        
        max_index = self.model_hierarchy.index(max_model)
        available_models = self.model_hierarchy[:max_index + 1]
        
        if is_complex or is_long:
            # Start with more capable model for complex tasks
            return list(reversed(available_models))
        else:
            # Start with cheaper model for simple tasks
            return available_models
    
    def ask_with_fallback(self, prompt: str, max_model: str = "sonnet", 
                         strategy: str = "balanced", 
                         quality_threshold: int = 50) -> Dict[str, Any]:
        """
        Ask with intelligent fallback strategy
        
        Args:
            prompt: Question or task
            max_model: Maximum model to use
            strategy: Fallback strategy ("cost_first", "quality_first", "balanced")
            quality_threshold: Minimum response length for quality check
        
        Returns:
            Response with cost and fallback information
        """
        
        if strategy not in self.fallback_strategies:
            strategy = "balanced"
        
        model_order = self.fallback_strategies[strategy](prompt, max_model)
        
        for i, model in enumerate(model_order):
            # Estimate cost for this model
            estimated_tokens = self._estimate_tokens(prompt) + 150  # Assume 150 tokens response
            model_config = self.models[model]
            estimated_cost = (estimated_tokens / 1000) * model_config.cost_per_1k_tokens
            
            # Check budget
            if not self._check_budget(estimated_cost):
                print(f"💰 Budget limit would be exceeded with {model} model (${estimated_cost:.4f})")
                continue
            
            print(f"🤖 Trying {model} model (attempt {i+1}/{len(model_order)})")
            
            try:
                start_time = time.time()
                result = self.claude.ask(prompt, model=model, timeout=120)
                processing_time = time.time() - start_time
                
                if result["success"]:
                    response = result["response"]
                    
                    # Quality check
                    quality_score = len(response)
                    is_satisfactory = (
                        quality_score >= quality_threshold and
                        "Error:" not in response and
                        len(response.strip()) > 10
                    )
                    
                    if is_satisfactory:
                        # Calculate actual cost
                        actual_cost = self._estimate_cost(prompt, response, model)
                        self._update_usage(model, actual_cost)
                        
                        print(f"✅ Satisfied with {model} response (cost: ${actual_cost:.4f})")
                        
                        # Add cost information to result
                        result.update({
                            "model_used": model,
                            "estimated_cost": actual_cost,
                            "processing_time": round(processing_time, 2),
                            "attempts_made": i + 1,
                            "strategy": strategy,
                            "quality_score": quality_score,
                            "budget_remaining": self.budget_limit - self._get_today_usage()["estimated_cost"]
                        })
                        
                        return result
                    else:
                        print(f"⚠️ {model} response unsatisfactory (quality: {quality_score}), trying next model...")
                        continue
                else:
                    print(f"❌ {model} failed: {result['error']}")
                    continue
            
            except Exception as e:
                print(f"❌ {model} exception: {e}")
                continue
        
        # All models failed
        return {
            "success": False,
            "response": "",
            "error": "All models failed or exceeded budget",
            "model_used": None,
            "estimated_cost": 0.0,
            "attempts_made": len(model_order),
            "strategy": strategy
        }
    
    def ask_within_budget(self, prompt: str, max_cost: float = 0.01) -> Dict[str, Any]:
        """Ask with strict cost limit"""
        
        for model in self.model_hierarchy:
            estimated_tokens = self._estimate_tokens(prompt) + 150
            model_config = self.models[model]
            estimated_cost = (estimated_tokens / 1000) * model_config.cost_per_1k_tokens
            
            if estimated_cost <= max_cost and self._check_budget(estimated_cost):
                print(f"💰 Using {model} model (estimated cost: ${estimated_cost:.4f})")
                
                result = self.claude.ask(prompt, model=model)
                
                if result["success"]:
                    actual_cost = self._estimate_cost(prompt, result["response"], model)
                    self._update_usage(model, actual_cost)
                    
                    result.update({
                        "model_used": model,
                        "estimated_cost": actual_cost,
                        "max_cost": max_cost
                    })
                
                return result
        
        return {
            "success": False,
            "response": "",
            "error": f"No model available within ${max_cost:.4f} budget",
            "estimated_cost": 0.0
        }
    
    def get_cost_analysis(self) -> Dict[str, Any]:
        """Get detailed cost analysis"""
        today_usage = self._get_today_usage()
        
        # Calculate efficiency metrics
        if self.total_usage["requests"] > 0:
            avg_cost_per_request = self.total_usage["estimated_cost"] / self.total_usage["requests"]
            
            # Model efficiency (requests per dollar)
            model_efficiency = {}
            for model, count in self.total_usage["model_usage"].items():
                if count > 0:
                    model_cost_total = sum(
                        cost for cost in [self.models[model].cost_per_1k_tokens] * count
                    )
                    model_efficiency[model] = count / (model_cost_total * 0.15)  # Rough calculation
        else:
            avg_cost_per_request = 0
            model_efficiency = {}
        
        return {
            "budget": {
                "daily_limit": self.budget_limit,
                "today_used": today_usage["estimated_cost"],
                "remaining": self.budget_limit - today_usage["estimated_cost"],
                "percentage_used": (today_usage["estimated_cost"] / self.budget_limit) * 100
            },
            "usage": {
                "today": today_usage,
                "total": self.total_usage,
                "avg_cost_per_request": round(avg_cost_per_request, 4)
            },
            "efficiency": model_efficiency,
            "recommendations": self._get_recommendations()
        }
    
    def _get_recommendations(self) -> List[str]:
        """Get cost optimization recommendations"""
        recommendations = []
        today_usage = self._get_today_usage()
        
        if today_usage["estimated_cost"] > self.budget_limit * 0.8:
            recommendations.append("⚠️ Approaching daily budget limit")
        
        # Analyze model usage patterns
        if "opus" in today_usage["model_usage"] and today_usage["model_usage"]["opus"] > 5:
            recommendations.append("💡 Consider using sonnet for medium complexity tasks")
        
        if today_usage["requests"] > 0:
            haiku_percentage = today_usage["model_usage"].get("haiku", 0) / today_usage["requests"]
            if haiku_percentage < 0.5:
                recommendations.append("💡 Try using haiku model for simple questions")
        
        return recommendations
    
    def save_usage_report(self, filename: str = None) -> str:
        """Save usage report to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"usage_report_{timestamp}.json"
        
        report = {
            "report_generated": datetime.now().isoformat(),
            "budget_limit": self.budget_limit,
            "daily_usage": self.daily_usage,
            "total_usage": self.total_usage,
            "cost_analysis": self.get_cost_analysis(),
            "model_configurations": {
                model: {
                    "cost_per_1k_tokens": config.cost_per_1k_tokens,
                    "speed_multiplier": config.speed_multiplier,
                    "capability_score": config.capability_score
                }
                for model, config in self.models.items()
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"💾 Usage report saved to {filename}")
        return filename


def demo_cost_optimization():
    """Demonstrate cost optimization features"""
    print("💰 Cost-Optimized Claude Usage Demo")
    print("=" * 50)
    
    # Initialize with $1 daily budget for demo
    cost_optimizer = CostOptimizedClaude(budget_limit=1.0)
    
    # Check if Claude CLI is available
    if not cost_optimizer.claude.is_available():
        print("❌ Claude CLI is not available. Please ensure it's installed and in your PATH.")
        return
    
    print("✅ Claude CLI is available")
    print(f"💰 Daily Budget: ${cost_optimizer.budget_limit}")
    print()
    
    # Demo tasks with different complexity levels
    demo_tasks = [
        {
            "prompt": "What is 2+2?",
            "description": "Simple math (should use haiku)",
            "strategy": "cost_first"
        },
        {
            "prompt": "Explain the difference between lists and tuples in Python",
            "description": "Medium complexity (balanced approach)",
            "strategy": "balanced"
        },
        {
            "prompt": "Write a comprehensive analysis of the pros and cons of microservices architecture, including implementation challenges and best practices",
            "description": "Complex task (might need sonnet)",
            "strategy": "quality_first"
        }
    ]
    
    print("🧪 Testing different optimization strategies:")
    print("-" * 50)
    
    for i, task in enumerate(demo_tasks, 1):
        print(f"\n📝 Task {i}: {task['description']}")
        print(f"Strategy: {task['strategy']}")
        print(f"Prompt: {task['prompt'][:60]}...")
        
        result = cost_optimizer.ask_with_fallback(
            task["prompt"],
            max_model="sonnet",
            strategy=task["strategy"]
        )
        
        if result["success"]:
            print(f"✅ Success with {result['model_used']} model")
            print(f"💰 Cost: ${result['estimated_cost']:.4f}")
            print(f"⏱️ Time: {result['processing_time']}s")
            print(f"🔁 Attempts: {result['attempts_made']}")
            response_preview = result["response"][:100] + "..." if len(result["response"]) > 100 else result["response"]
            print(f"📄 Response: {response_preview}")
        else:
            print(f"❌ Failed: {result['error']}")
        
        print()
    
    # Show cost analysis
    print("📊 Cost Analysis:")
    print("-" * 30)
    analysis = cost_optimizer.get_cost_analysis()
    
    print(f"Budget Status:")
    print(f"   Daily Limit: ${analysis['budget']['daily_limit']}")
    print(f"   Used Today: ${analysis['budget']['today_used']:.4f}")
    print(f"   Remaining: ${analysis['budget']['remaining']:.4f}")
    print(f"   Percentage Used: {analysis['budget']['percentage_used']:.1f}%")
    
    print(f"\nUsage Summary:")
    print(f"   Total Requests: {analysis['usage']['total']['requests']}")
    print(f"   Total Cost: ${analysis['usage']['total']['estimated_cost']:.4f}")
    print(f"   Avg Cost/Request: ${analysis['usage']['avg_cost_per_request']:.4f}")
    
    print(f"\nModel Usage:")
    for model, count in analysis['usage']['total']['model_usage'].items():
        print(f"   {model}: {count} requests")
    
    if analysis['recommendations']:
        print(f"\n💡 Recommendations:")
        for rec in analysis['recommendations']:
            print(f"   {rec}")
    
    # Save usage report
    report_file = cost_optimizer.save_usage_report()
    
    print(f"\n📋 Interactive budget demo:")
    print("Try asking questions and see the cost optimization in action!")
    print("Commands: /analysis, /budget, /quit")
    
    while True:
        try:
            user_input = input("\nYour question: ").strip()
            
            if user_input.lower() == "/quit":
                break
            elif user_input.lower() == "/analysis":
                analysis = cost_optimizer.get_cost_analysis()
                print(f"💰 Budget: ${analysis['budget']['today_used']:.4f}/${analysis['budget']['daily_limit']} used")
                continue
            elif user_input.lower() == "/budget":
                new_budget = input("Enter new daily budget: $")
                try:
                    cost_optimizer.budget_limit = float(new_budget)
                    print(f"✅ Budget updated to ${cost_optimizer.budget_limit}")
                except ValueError:
                    print("❌ Invalid budget amount")
                continue
            
            if user_input:
                result = cost_optimizer.ask_with_fallback(user_input)
                
                if result["success"]:
                    print(f"🤖 ({result['model_used']}, ${result['estimated_cost']:.4f}): {result['response']}")
                else:
                    print(f"❌ {result['error']}")
        
        except KeyboardInterrupt:
            break
    
    print("\n👋 Demo complete!")
    print(f"📊 Final usage report saved to: {report_file}")


def main():
    """Run the cost optimization demo"""
    demo_cost_optimization()


if __name__ == "__main__":
    main()