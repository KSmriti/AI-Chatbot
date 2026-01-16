from flask import Flask, request, jsonify
from chatbot import get_chatbot_response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()  # Extract JSON payload
    if not data or "message" not in data:
        return jsonify({"error": "Invalid request, message is required"}), 400  

    user_input = data["message"]
    response = get_chatbot_response(user_input)
    
    return jsonify({"response": response})

if __name__ == "__main__":
    app.run(debug=True)
