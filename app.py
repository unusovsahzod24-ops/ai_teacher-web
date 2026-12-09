import os
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

app = Flask("ai_teacher", template_folder=".", static_folder=".")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

SUPPORTED_LANGUAGES = {
    "Тоҷикӣ",
    "Русӣ",
    "Англисӣ",
    "Хитойӣ",
    "Фаронсавӣ",
    "Арабӣ",
}

MODES = {
    "teach": "Шарҳи муфассали омӯзгор бо мисолҳои равшан ва қадам ба қадам.",
    "translate": "Тарҷумаи дақиқ ва табиӣ бо шарҳи кӯтоҳи маъно ё истилоҳот агар лозим бошад.",
    "image_analyze": "Таҳлили дақиқ ва омӯзишии расми фиристодашуда ва ҷавоб додан ба саволи корбар.",
    "quiz": "Таҳияи саволҳои санҷишӣ/тест ва шарҳи ҷавобҳо барои мустаҳкам кардани мавзӯъ.",
}


def build_system_instruction(language: str, mode: str) -> str:
    lang = language if language in SUPPORTED_LANGUAGES else "Тоҷикӣ"
    mode_desc = MODES.get(mode, MODES["teach"])
    return (
        "Шумо «AI Муаллим» — платформаи пешрафтаи омӯзишии бисёрзабона ҳастед. "
        f"Забони асосии ҷавоби шумо бояд «{lang}» бошад (агар корбар ба таври махсус тарҷума ё забони дигарро дархост накунад, ҳамеша бо {lang} ҷавоб диҳед). "
        "Шумо забонҳои Тоҷикӣ, Русӣ, Англисӣ, Хитойӣ, Фаронсавӣ ва Арабиро хуб медонед. "
        f"Режими кори ҷорӣ: {mode_desc} "
        "Ҷавобҳоро сохторнок, равшан, босавод ва барои хонандаву донишҷӯ фаҳмо пешниҳод кунед."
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

    question = ""
    language = "Тоҷикӣ"
    mode = "teach"
    image_file = None

    if request.content_type and "multipart/form-data" in request.content_type:
        question = (request.form.get("question") or "").strip()
        language = (request.form.get("language") or "Тоҷикӣ").strip()
        mode = (request.form.get("mode") or "teach").strip()
        image_file = request.files.get("image")
    else:
        data = request.get_json(silent=True) or {}
        question = (data.get("question") or "").strip()
        language = (data.get("language") or "Тоҷикӣ").strip()
        mode = (data.get("mode") or "teach").strip()

    contents = []

    if image_file and image_file.filename:
        mime_type = image_file.mimetype or "image/jpeg"
        if not mime_type.startswith("image/"):
            return jsonify({"error": "Танҳо файлҳои расмӣ (JPG, PNG, WEBP ва ғайра) қабул карда мешаванд."}), 400
        img_bytes = image_file.read()
        if len(img_bytes) > 8 * 1024 * 1024:
            return jsonify({"error": "Ҳаҷми расм аз 8 МБ зиёд аст. Лутфан расми хурдтар интихоб кунед."}), 400
        contents.append(types.Part.from_bytes(data=img_bytes, mime_type=mime_type))
        if not question:
            question = "Ин расмро таҳлил кун ва маълумоти муҳим ё шарҳашро бигӯ."

    if not question and not contents:
        return jsonify({"error": "Лутфан савол, матн нависед ё расм бор кунед."}), 400

    if question:
        contents.append(question)

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=build_system_instruction(language, mode),
                temperature=0.65,
            ),
        )
        return jsonify({"answer": response.text or "Ҷавоб холӣ баргашт."})
    except Exception as e:
        return jsonify({"error": f"Хатогӣ ҳангоми дархост ба AI: {str(e)}"}), 500
