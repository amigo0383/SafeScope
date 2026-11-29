import os
import sys
from pathlib import Path

APP_NAME = "SafeScope"
APP_VERSION = "0.2.0"


def get_app_root() -> Path:
    # Allow launcher to pin the real app root.
    env_root = os.environ.get("SAFESCOPE_APP_ROOT")
    if env_root:
        return Path(env_root).resolve()
    # Frozen exe: keep data next to executable; dev: project root.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


APP_ROOT = get_app_root()
DATA_DIR = APP_ROOT / "data"
REPORTS_DIR = DATA_DIR / "reports"
SECURE_DIR = DATA_DIR / "config"
RUNTIME_DIR = APP_ROOT / "runtime"
DEPS_DIR = RUNTIME_DIR / "deps"

for _p in (DATA_DIR, REPORTS_DIR, SECURE_DIR, RUNTIME_DIR, DEPS_DIR):
    _p.mkdir(parents=True, exist_ok=True)

KEY_FILE = SECURE_DIR / "local.key"
CONFIG_FILE = SECURE_DIR / "config.enc"

# Free-tier example available in many regions; users can replace with any compatible endpoint.
DEFAULT_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "qwen/qwen-2.5-7b-instruct:free"
REQUEST_TIMEOUT = 120

DEFAULT_LANGUAGE = "en"
DEFAULT_THEME = "light"

# Safety/size limits
MAX_FILES = 40
MAX_FILE_BYTES = 120_000
MAX_TOTAL_CHARS = 160_000
MAX_WEB_CHARS = 100_000

ALLOWED_CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".cs", ".go", ".rb", ".php",
    ".c", ".cpp", ".h", ".hpp", ".rs", ".swift", ".kt", ".sql", ".html", ".css",
    ".json", ".yml", ".yaml", ".xml", ".env", ".ini", ".cfg", ".toml", ".md",
    ".ps1", ".sh", ".bat"
}

IGNORED_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "__pycache__",
    "dist", "build", ".idea", ".vscode", "reports", "data", "runtime", ".safescope"
}

# Output/content guardrails
BLOCKED_OUTPUT_PATTERNS = [
    r"(?i)\bexploit\b.*\bpayload\b",
    r"(?i)\b(rce|remote code execution)\b.*\bpayload\b",
    r"(?i)\bcurl\b[^\n]*\b(-d|--data|token|cookie)\b",
    r"(?i)\bpowershell\b.*\b-i?ex\b",
    r"(?i)\bmsfconsole\b|\bmetasploit\b|\bsqlmap\b|\bnmap\b\s+-p",
    r"(?i)<script>[^<]*</script>",
]

MAX_REPRO_STEPS = 6
MAX_REMEDIATION_ITEMS = 6
MAX_FINDINGS = 20
