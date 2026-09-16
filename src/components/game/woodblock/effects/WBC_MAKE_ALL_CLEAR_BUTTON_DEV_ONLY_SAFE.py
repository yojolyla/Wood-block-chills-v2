from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
TARGET = ROOT / "src/components/game/GameScreen.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not TARGET.exists():
    stop("missing src/components/game/GameScreen.tsx")

text = TARGET.read_text(encoding="utf-8")

# Require the current debug button to exist exactly once before converting it.
pattern = re.compile(
    r'(?P<indent>[ \t]*)<button\b(?=[^>]*\bonClick=\{onAllClear\})[^>]*>\s*TEST ALL CLEAR\s*</button>',
    re.S,
)
matches = list(pattern.finditer(text))
if len(matches) != 1:
    stop(f"expected exactly one current TEST ALL CLEAR button, found {len(matches)}")

m = matches[0]
indent = m.group("indent")

replacement = (
    indent + '{import.meta.env.DEV && (\n'
    + indent + '  <button onClick={onAllClear}>\n'
    + indent + '    TEST ALL CLEAR\n'
    + indent + '  </button>\n'
    + indent + ')}'
)

new_text = text[:m.start()] + replacement + text[m.end():]

# Safety checks.
if new_text.count("TEST ALL CLEAR") != 1:
    stop("planned edit would produce an unexpected TEST ALL CLEAR count")

if new_text.count("import.meta.env.DEV") != 1:
    stop("planned edit would produce an unexpected DEV guard count")

if "onAllClear" not in new_text:
    stop("planned edit would remove onAllClear wiring")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_DEV_ONLY_ALL_CLEAR_BACKUP_{stamp}.tsx"
shutil.copy2(TARGET, backup)

try:
    TARGET.write_text(new_text, encoding="utf-8")
    check = TARGET.read_text(encoding="utf-8")

    if check.count("TEST ALL CLEAR") != 1:
        raise RuntimeError("debug button verification failed")
    if check.count("import.meta.env.DEV") != 1:
        raise RuntimeError("DEV guard verification failed")
    if "onAllClear" not in check:
        raise RuntimeError("onAllClear wiring missing")

except Exception as exc:
    shutil.copy2(backup, TARGET)
    raise SystemExit("FAILED - original GameScreen.tsx restored: " + str(exc))

print("OK - TEST ALL CLEAR is now development-only")
print("DEV server: button visible")
print("Production build: button hidden")
print("StoryGameFlow onAllClear wiring preserved")
print("Backup:", backup)
