#!/usr/bin/env python3
"""
Web Application Example - Flask API with Claude CLI integration
"""

from flask import Flask, request, jsonify, render_template_string
import sys
import os

# Add parent directory to path to import claude_wrapper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_wrapper import ClaudeCLI

app = Flask(__name__)

# Initialize Claude with fast model as default
claude = ClaudeCLI(default_model="haiku")

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Claude CLI Web Interface</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .container { margin-bottom: 20px; }
        textarea { width: 100%; height: 100px; margin: 10px 0; }
        select, button { padding: 8px; margin: 5px; }
        .response { background: #f5f5f5; padding: 15px; border-radius: 5px; margin-top: 10px; }
        .endpoint { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .error { color: red; }
        .success { color: green; }
    </style>
</head>
<body>
    <h1>Claude CLI Web Interface</h1>
    
    <div class="endpoint">
        <h2>General Ask</h2>
        <textarea id="prompt" placeholder="Enter your question here..."></textarea>
        <select id="model">
            <option value="">Default (haiku)</option>
            <option value="haiku">Haiku (Fast)</option>
            <option value="sonnet">Sonnet (Balanced)</option>
            <option value="opus">Opus (Most Capable)</option>
        </select>
        <button onclick="askClaude()">Ask Claude</button>
        <div id="response" class="response" style="display:none;"></div>
    </div>
    
    <div class="endpoint">
        <h2>Quick Answer (Fast Response)</h2>
        <textarea id="quickPrompt" placeholder="Simple question for quick answer..."></textarea>
        <button onclick="getQuickAnswer()">Get Quick Answer</button>
        <div id="quickResponse" class="response" style="display:none;"></div>
    </div>
    
    <div class="endpoint">
        <h2>Detailed Analysis (Powerful Model)</h2>
        <textarea id="analysisPrompt" placeholder="Complex question requiring detailed analysis..."></textarea>
        <button onclick="getDetailedAnalysis()">Get Detailed Analysis</button>
        <div id="analysisResponse" class="response" style="display:none;"></div>
    </div>

    <script>
        async function askClaude() {
            const prompt = document.getElementById('prompt').value;
            const model = document.getElementById('model').value;
            const responseDiv = document.getElementById('response');
            
            if (!prompt.trim()) {
                alert('Please enter a question');
                return;
            }
            
            responseDiv.innerHTML = 'Loading...';
            responseDiv.style.display = 'block';
            
            try {
                const response = await fetch('/ask', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ prompt, model: model || undefined })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    responseDiv.innerHTML = `
                        <div class="success"><strong>✅ Success</strong></div>
                        <p><strong>Response:</strong> ${data.response}</p>
                        <small>Model: ${model || 'haiku (default)'}</small>
                    `;
                } else {
                    responseDiv.innerHTML = `
                        <div class="error"><strong>❌ Error</strong></div>
                        <p>${data.error}</p>
                    `;
                }
            } catch (error) {
                responseDiv.innerHTML = `
                    <div class="error"><strong>❌ Network Error</strong></div>
                    <p>${error.message}</p>
                `;
            }
        }
        
        async function getQuickAnswer() {
            const prompt = document.getElementById('quickPrompt').value;
            const responseDiv = document.getElementById('quickResponse');
            
            if (!prompt.trim()) {
                alert('Please enter a question');
                return;
            }
            
            responseDiv.innerHTML = 'Loading...';
            responseDiv.style.display = 'block';
            
            try {
                const response = await fetch('/quick-answer', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ prompt })
                });
                
                const data = await response.json();
                responseDiv.innerHTML = `
                    <div class="success"><strong>⚡ Quick Answer (Haiku)</strong></div>
                    <p>${data.answer}</p>
                `;
            } catch (error) {
                responseDiv.innerHTML = `
                    <div class="error"><strong>❌ Error</strong></div>
                    <p>${error.message}</p>
                `;
            }
        }
        
        async function getDetailedAnalysis() {
            const prompt = document.getElementById('analysisPrompt').value;
            const responseDiv = document.getElementById('analysisResponse');
            
            if (!prompt.trim()) {
                alert('Please enter a question');
                return;
            }
            
            responseDiv.innerHTML = 'Loading...';
            responseDiv.style.display = 'block';
            
            try {
                const response = await fetch('/detailed-analysis', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ prompt })
                });
                
                const data = await response.json();
                responseDiv.innerHTML = `
                    <div class="success"><strong>🧠 Detailed Analysis (Sonnet)</strong></div>
                    <p>${data.analysis}</p>
                `;
            } catch (error) {
                responseDiv.innerHTML = `
                    <div class="error"><strong>❌ Error</strong></div>
                    <p>${error.message}</p>
                `;
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    """Serve the web interface"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/ask', methods=['POST'])
def ask_claude():
    """General endpoint with optional model selection"""
    try:
        data = request.json
        prompt = data.get('prompt')
        model = data.get('model')
        
        if not prompt:
            return jsonify({"success": False, "error": "Prompt is required"}), 400
        
        result = claude.ask(prompt, model=model)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/quick-answer', methods=['POST'])
def quick_answer():
    """Fast endpoint for simple questions using default haiku model"""
    try:
        data = request.json
        prompt = data.get('prompt')
        
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400
        
        # Uses default haiku model for speed
        response = claude.ask_simple(prompt)
        return jsonify({"answer": response})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/detailed-analysis', methods=['POST'])
def detailed_analysis():
    """Powerful endpoint for complex analysis using sonnet model"""
    try:
        data = request.json
        prompt = data.get('prompt')
        
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400
        
        # Override to use more capable sonnet model
        response = claude.ask_simple(prompt, model="sonnet")
        return jsonify({"analysis": response})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    is_available = claude.is_available()
    return jsonify({
        "status": "healthy" if is_available else "unhealthy",
        "claude_cli_available": is_available
    })

@app.route('/models', methods=['GET'])
def get_models():
    """Return available models information"""
    return jsonify({
        "available_models": ["haiku", "sonnet", "opus"],
        "default_model": claude.default_model or "haiku",
        "model_descriptions": {
            "haiku": "Fast and efficient for simple tasks",
            "sonnet": "Balanced performance and capability",
            "opus": "Most capable, best for complex tasks"
        }
    })

if __name__ == '__main__':
    # Check if Claude CLI is available
    if not claude.is_available():
        print("❌ Warning: Claude CLI is not available. The web app will not function properly.")
        print("Please ensure Claude CLI is installed and accessible.")
    else:
        print("✅ Claude CLI is available")
    
    print("\n🌐 Starting Claude CLI Web Interface...")
    print("📍 Access the web interface at: http://localhost:5000")
    print("📋 API endpoints:")
    print("   • POST /ask - General endpoint with model selection")
    print("   • POST /quick-answer - Fast responses (haiku)")
    print("   • POST /detailed-analysis - Detailed responses (sonnet)")
    print("   • GET /health - Health check")
    print("   • GET /models - Available models info")
    
    app.run(debug=True, host='0.0.0.0', port=5000)