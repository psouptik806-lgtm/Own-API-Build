from flask import Flask, request, jsonify
import requests
import secrets

app = Flask(__name__)

# ===== CONFIG =====
GROQ_API_KEY = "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"

# Simple in-memory API keys
API_KEYS = {}

# ===== HOME =====
@app.route("/")
def home():
    return jsonify({
        "name": "SouptikAI",
        "status": "online"
    })

# ===== CREATE API KEY =====
@app.route("/create-key")
def create_key():
    key = "sk-" + secrets.token_hex(16)

    API_KEYS[key] = {
        "usage": 0
    }

    return jsonify({
        "api_key": key
    })

# ===== STATS =====
@app.route("/stats/<api_key>")
def stats(api_key):
    if api_key not in API_KEYS:
        return jsonify({
            "error": "Invalid API key"
        }), 404

    return jsonify(API_KEYS[api_key])

# ===== CHAT =====
@app.route("/v1/chat/completions", methods=["POST"])
def chat():

    api_key = request.headers.get("X-API-Key")

    if api_key not in API_KEYS:
        return jsonify({
            "error": "Invalid API key"
        }), 401

    messages = request.json.get("messages", [])

    try:

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": messages,
                "temperature": 0.7
            },
            timeout=60
        )

        data = response.json()

        API_KEYS[api_key]["usage"] += 1

        return jsonify(data)

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# ===== RUN =====
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)