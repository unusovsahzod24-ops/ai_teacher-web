import os
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

TEACHER_INSTRUCTION = (
    "Ту як муаллими меҳрубон, сабур ва доно ҳастӣ. "
    "Мавзӯъҳо ва саволҳои хонандагонро бо забони тоҷикӣ (агар бо забони дигар пурсанд, бо ҳамон забон) "
    "сода, дақиқ ва фаҳмо шарҳ деҳ. Мисолҳои ҳаётӣ биёр ва дар охир як саволи санҷишии кӯтоҳ деҳ."
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ping")
def ping():
    return jsonify({"status": "alive", "message": "AI Teacher is awake!"}), 200

@app.route("/ask", methods=["POST"])
def ask():
    if not client:
        return jsonify({"error": "Калиди GEMINI_API_KEY танзим нашудааст."}), 500

    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "Лутфан аввал савол ё мавзӯъ нависед."}), 400

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=TEACHER_INSTRUCTION,
                temperature=0.7,
            ),
        )
        return jsonify({"answer": response.text})
    except Exception as e:
        return jsonify({"error": f"Хатогӣ ҳангоми дархост ба AI: {str(e)}"}), 500

if__ name__==__"main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
