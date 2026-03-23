"""Flask 웹 애플리케이션 - 사업계획서 자동 생성."""

import os
import uuid
from flask import Flask, render_template, request, send_file, jsonify
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, MAX_TOKENS, TEMPLATE_PATH, OUTPUT_DIR
from services.ai_generator import AIGenerator
from services.docx_filler import fill_template

app = Flask(__name__)

os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.route("/")
def index():
    has_api_key = bool(ANTHROPIC_API_KEY)
    return render_template("index.html", has_api_key=has_api_key)


@app.route("/generate", methods=["POST"])
def generate():
    keyword = request.form.get("keyword", "").strip()
    if not keyword:
        return jsonify({"error": "창업 아이템 키워드를 입력해주세요."}), 400

    if not ANTHROPIC_API_KEY:
        return jsonify({"error": "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다."}), 500

    if not os.path.exists(TEMPLATE_PATH):
        return jsonify({"error": "템플릿 파일을 찾을 수 없습니다."}), 500

    try:
        # AI 콘텐츠 생성
        generator = AIGenerator(
            api_key=ANTHROPIC_API_KEY,
            model=CLAUDE_MODEL,
            max_tokens=MAX_TOKENS,
        )
        content = generator.generate_all(keyword)

        # DOCX 파일 생성
        file_id = str(uuid.uuid4())[:8]
        safe_keyword = "".join(c for c in keyword if c.isalnum() or c in " _-")[:20]
        output_filename = f"사업계획서_{safe_keyword}_{file_id}.docx"
        output_path = os.path.join(OUTPUT_DIR, output_filename)

        fill_template(TEMPLATE_PATH, content, output_path)

        return jsonify({
            "success": True,
            "filename": output_filename,
            "message": f"사업계획서가 성공적으로 생성되었습니다.",
        })

    except Exception as e:
        return jsonify({"error": f"생성 중 오류가 발생했습니다: {str(e)}"}), 500


@app.route("/download/<filename>")
def download(filename):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        return "파일을 찾을 수 없습니다.", 404
    return send_file(file_path, as_attachment=True, download_name=filename)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
