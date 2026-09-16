from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
CSS = ROOT / "src/App.css"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not CSS.exists():
    stop("missing src/App.css")

text = CSS.read_text(encoding="utf-8")

old = '  color: #111 !important;'
new = '  color: #5A3A24 !important;'

if text.count(old) != 1:
    stop(f"Expected exactly one current Continue text color; found {text.count(old)}")

new_text = text.replace(old, new, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CONTINUE_TEXT_COLOR_BACKUP_{stamp}" / CSS.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(CSS, backup)

try:
    CSS.write_text(new_text, encoding="utf-8")
    written = CSS.read_text(encoding="utf-8")
    if '  color: #5A3A24 !important;' not in written:
        raise RuntimeError("verification failed")
except Exception as exc:
    shutil.copy2(backup, CSS)
    raise SystemExit("FAILED - previous App.css restored: " + str(exc))

print("OK - Continue/Explore paper-button text color updated")
print("New color: #5A3A24")
print("Only the existing .story-intro-continue text color was changed")
print("ROLLBACK:", backup.parent.parent)
