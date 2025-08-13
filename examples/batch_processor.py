#!/usr/bin/env python3
"""
Batch Processing Example - Process multiple tasks efficiently with appropriate model selection
"""

import sys
import os
import json
import time
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# Add parent directory to path to import claude_wrapper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_wrapper import ClaudeCLI


class BatchProcessor:
    """Efficient batch processing with intelligent model selection"""
    
    def __init__(self, default_model: str = "haiku", max_workers: int = 3):
        self.claude = ClaudeCLI(default_model=default_model)
        self.max_workers = max_workers
        self.results = []
        self.stats = {
            "total_tasks": 0,
            "successful_tasks": 0,
            "failed_tasks": 0,
            "model_usage": {},
            "start_time": None,
            "end_time": None
        }
    
    def process_single_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single task"""
        start_time = time.time()
        
        try:
            prompt = task["prompt"]
            model = task.get("model")
            task_type = task.get("type", "unknown")
            task_id = task.get("id", f"task_{int(time.time())}")
            
            print(f"🔄 Processing {task_id} ({task_type}) with {model or 'default'} model")
            
            result = self.claude.ask(prompt, model=model)
            
            processing_time = time.time() - start_time
            
            # Update stats
            if result["success"]:
                self.stats["successful_tasks"] += 1
            else:
                self.stats["failed_tasks"] += 1
            
            used_model = model or self.claude.default_model or "haiku"
            self.stats["model_usage"][used_model] = self.stats["model_usage"].get(used_model, 0) + 1
            
            return {
                "task_id": task_id,
                "task_type": task_type,
                "prompt": prompt,
                "model": used_model,
                "success": result["success"],
                "response": result["response"],
                "error": result.get("error"),
                "processing_time": round(processing_time, 2),
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            processing_time = time.time() - start_time
            self.stats["failed_tasks"] += 1
            
            return {
                "task_id": task.get("id", "unknown"),
                "task_type": task.get("type", "unknown"),
                "prompt": task.get("prompt", ""),
                "model": task.get("model", "unknown"),
                "success": False,
                "response": "",
                "error": str(e),
                "processing_time": round(processing_time, 2),
                "timestamp": datetime.now().isoformat()
            }
    
    def process_batch_sequential(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process tasks sequentially (safer, but slower)"""
        print(f"🔄 Processing {len(tasks)} tasks sequentially...")
        
        self.stats["start_time"] = datetime.now().isoformat()
        self.stats["total_tasks"] = len(tasks)
        
        results = []
        for i, task in enumerate(tasks, 1):
            print(f"Progress: {i}/{len(tasks)}")
            result = self.process_single_task(task)
            results.append(result)
            
            # Small delay to be respectful to API
            time.sleep(0.1)
        
        self.stats["end_time"] = datetime.now().isoformat()
        self.results = results
        return results
    
    def process_batch_parallel(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process tasks in parallel (faster, but use with caution)"""
        print(f"⚡ Processing {len(tasks)} tasks in parallel with {self.max_workers} workers...")
        
        self.stats["start_time"] = datetime.now().isoformat()
        self.stats["total_tasks"] = len(tasks)
        
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_task = {executor.submit(self.process_single_task, task): task for task in tasks}
            
            # Process completed tasks
            for future in as_completed(future_to_task):
                result = future.result()
                results.append(result)
                
                completed = len(results)
                print(f"Progress: {completed}/{len(tasks)} - {result['task_id']} ({'✅' if result['success'] else '❌'})")
        
        self.stats["end_time"] = datetime.now().isoformat()
        self.results = results
        return results
    
    def create_task_batch(self, prompts: List[str], task_types: List[str] = None, 
                         models: List[str] = None) -> List[Dict[str, Any]]:
        """Create a batch of tasks from prompts"""
        tasks = []
        
        for i, prompt in enumerate(prompts):
            task = {
                "id": f"task_{i+1:03d}",
                "prompt": prompt,
                "type": task_types[i] if task_types and i < len(task_types) else "general",
                "model": models[i] if models and i < len(models) else None
            }
            tasks.append(task)
        
        return tasks
    
    def save_results(self, filename: str = None):
        """Save results to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"batch_results_{timestamp}.json"
        
        output = {
            "metadata": {
                "batch_processed_at": datetime.now().isoformat(),
                "total_tasks": len(self.results),
                "statistics": self.stats
            },
            "results": self.results
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"💾 Results saved to {filename}")
        return filename
    
    def print_summary(self):
        """Print batch processing summary"""
        if not self.results:
            print("No results to summarize")
            return
        
        print("\n" + "="*60)
        print("📊 BATCH PROCESSING SUMMARY")
        print("="*60)
        
        # Overall stats
        total_time = 0
        if self.stats["start_time"] and self.stats["end_time"]:
            start = datetime.fromisoformat(self.stats["start_time"])
            end = datetime.fromisoformat(self.stats["end_time"])
            total_time = (end - start).total_seconds()
        
        print(f"📈 Overall Statistics:")
        print(f"   Total Tasks: {self.stats['total_tasks']}")
        print(f"   Successful: {self.stats['successful_tasks']} ({self.stats['successful_tasks']/self.stats['total_tasks']*100:.1f}%)")
        print(f"   Failed: {self.stats['failed_tasks']} ({self.stats['failed_tasks']/self.stats['total_tasks']*100:.1f}%)")
        print(f"   Total Time: {total_time:.1f} seconds")
        print(f"   Average Time per Task: {total_time/len(self.results):.1f} seconds")
        
        print(f"\n🤖 Model Usage:")
        for model, count in self.stats["model_usage"].items():
            percentage = count / self.stats["total_tasks"] * 100
            print(f"   {model}: {count} tasks ({percentage:.1f}%)")
        
        # Task type breakdown
        type_stats = {}
        for result in self.results:
            task_type = result["task_type"]
            if task_type not in type_stats:
                type_stats[task_type] = {"total": 0, "successful": 0, "failed": 0}
            
            type_stats[task_type]["total"] += 1
            if result["success"]:
                type_stats[task_type]["successful"] += 1
            else:
                type_stats[task_type]["failed"] += 1
        
        print(f"\n📋 Task Type Breakdown:")
        for task_type, stats in type_stats.items():
            success_rate = stats["successful"] / stats["total"] * 100
            print(f"   {task_type}: {stats['total']} tasks ({success_rate:.1f}% success rate)")
        
        # Failed tasks details
        failed_tasks = [r for r in self.results if not r["success"]]
        if failed_tasks:
            print(f"\n❌ Failed Tasks ({len(failed_tasks)}):")
            for task in failed_tasks[:5]:  # Show first 5 failed tasks
                print(f"   {task['task_id']}: {task['error']}")
            if len(failed_tasks) > 5:
                print(f"   ... and {len(failed_tasks) - 5} more")


def create_sample_tasks() -> List[Dict[str, Any]]:
    """Create sample tasks for demonstration"""
    
    sample_prompts = [
        # Math tasks (simple, use haiku)
        {"prompt": "What is 25 * 16?", "type": "math", "model": "haiku"},
        {"prompt": "Calculate the square root of 144", "type": "math", "model": "haiku"},
        {"prompt": "What is 15% of 200?", "type": "math", "model": "haiku"},
        
        # Factual questions (simple, use haiku)
        {"prompt": "What's the capital of Australia?", "type": "factual", "model": "haiku"},
        {"prompt": "When was the Internet invented?", "type": "factual", "model": "haiku"},
        {"prompt": "Who wrote Romeo and Juliet?", "type": "factual", "model": "haiku"},
        
        # Explanations (medium complexity, use sonnet)
        {"prompt": "Explain how photosynthesis works", "type": "explanation", "model": "sonnet"},
        {"prompt": "What is blockchain technology?", "type": "explanation", "model": "sonnet"},
        {"prompt": "How do neural networks learn?", "type": "explanation", "model": "sonnet"},
        
        # Creative tasks (complex, use sonnet)
        {"prompt": "Write a short poem about technology", "type": "creative", "model": "sonnet"},
        {"prompt": "Create a story about a robot learning to paint", "type": "creative", "model": "sonnet"},
        
        # Analysis tasks (complex, use sonnet)
        {"prompt": "Compare the advantages of Python vs JavaScript", "type": "analysis", "model": "sonnet"},
        {"prompt": "Analyze the impact of social media on communication", "type": "analysis", "model": "sonnet"},
    ]
    
    # Add task IDs
    for i, task in enumerate(sample_prompts):
        task["id"] = f"sample_{i+1:03d}"
    
    return sample_prompts


def main():
    """Demonstrate batch processing"""
    print("⚙️ Claude CLI Batch Processor Demo")
    print("=" * 50)
    
    # Initialize batch processor
    processor = BatchProcessor(default_model="haiku", max_workers=2)
    
    # Check if Claude CLI is available
    if not processor.claude.is_available():
        print("❌ Claude CLI is not available. Please ensure it's installed and in your PATH.")
        return
    
    print("✅ Claude CLI is available")
    print()
    
    # Create sample tasks
    tasks = create_sample_tasks()
    
    print(f"📋 Created {len(tasks)} sample tasks:")
    task_types = {}
    for task in tasks:
        task_type = task["type"]
        task_types[task_type] = task_types.get(task_type, 0) + 1
    
    for task_type, count in task_types.items():
        print(f"   {task_type}: {count} tasks")
    print()
    
    # Ask user for processing method
    print("Choose processing method:")
    print("1. Sequential (safer, slower)")
    print("2. Parallel (faster, but uses more resources)")
    
    try:
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == "2":
            print("⚠️  Using parallel processing. Monitor your API usage limits.")
            results = processor.process_batch_parallel(tasks)
        else:
            results = processor.process_batch_sequential(tasks)
        
        # Print summary
        processor.print_summary()
        
        # Save results
        filename = processor.save_results()
        
        # Show some sample results
        print(f"\n📝 Sample Results (showing first 3):")
        for i, result in enumerate(results[:3]):
            status = "✅" if result["success"] else "❌"
            print(f"\n{i+1}. {status} {result['task_id']} ({result['task_type']}, {result['model']}):")
            print(f"   Prompt: {result['prompt']}")
            if result["success"]:
                response = result["response"][:100] + "..." if len(result["response"]) > 100 else result["response"]
                print(f"   Response: {response}")
            else:
                print(f"   Error: {result['error']}")
            print(f"   Time: {result['processing_time']}s")
        
        print(f"\n💾 Full results saved to: {filename}")
    
    except KeyboardInterrupt:
        print("\n👋 Batch processing cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()