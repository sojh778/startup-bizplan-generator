import os

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 4096

TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "(별첨1) 2026년도 초기창업패키지(일반형) 사업계획서 양식.docx")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
