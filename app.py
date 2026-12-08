import os
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

app = Flask(__name__, template_folder=".", static_folder=".")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

TEACHER_INSTRUCTION = (
    "Шумо «AI Муаллим» ҳастед — муаллими меҳрубон, фаҳмо ва босавод барои хонандагон. "
    "Мавзуъҳо ва саволҳоро бо забони тоҷикӣ ба таври сода, дақиқ ва қадам ба қадам фаҳмонед."
)


@app.route("/")
def index():
    if os.path.exists("index.html"):
        return render_template("index.html")
    return jsonify({"status": "alive", "message": "AI Teacher is awake!"})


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


if name == "main":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
