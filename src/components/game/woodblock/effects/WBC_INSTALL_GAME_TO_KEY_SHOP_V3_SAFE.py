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

# Flexible verification: ignore CRLF/spacing differences around function signature.
required_literals = [
    'import StoryGameFlow from "../story/StoryGameFlow";',
    'import WoodBlockGame from "./woodblock/WoodBlockGame";',
    '<StoryGameFlow onEndingExplore={onReturnToLibrary}>',
    '<WoodBlockGame',
    'onResetToLibrary={onReturnToLibrary}',
]
for token in required_literals:
    if token not in text:
        stop("GameScreen.tsx missing required structure: " + token)

if not re.search(r'export\s+default\s+function\s+GameScreen\s*\(\s*\{\s*onReturnToLibrary\s*\}\s*:\s*Props\s*\)\s*\{', text):
    stop("Could not find GameScreen function signature")

if 'WBC_GAME_TO_KEY_SHOP_V3' in text or 'import KeyShop from "../KeyShop";' in text:
    stop("Game-to-Key-Shop patch already appears installed")

new_text = text

# Imports
new_text = new_text.replace(
    'import StoryGameFlow from "../story/StoryGameFlow";',
    'import { useState } from "react";\nimport KeyShop from "../KeyShop";\nimport StoryGameFlow from "../story/StoryGameFlow";',
    1,
)

# State insertion using regex, preserving existing spacing.
sig = re.search(
    r'(export\s+default\s+function\s+GameScreen\s*\(\s*\{\s*onReturnToLibrary\s*\}\s*:\s*Props\s*\)\s*\{)',
    new_text
)
if not sig:
    stop("Could not locate GameScreen signature after import change")

insert_at = sig.end()
new_text = new_text[:insert_at] + '\n  const [shopOpen, setShopOpen] = useState(false); // WBC_GAME_TO_KEY_SHOP_V3' + new_text[insert_at:]

# Game input disable
if 'pointerEvents: gameVisible ? "auto" : "none",' not in new_text:
    stop("Could not locate game pointerEvents line")
new_text = new_text.replace(
    'pointerEvents: gameVisible ? "auto" : "none",',
    'pointerEvents: gameVisible && !shopOpen ? "auto" : "none",',
    1,
)

# Find the main game div by its opacity line and insert shop button immediately before it.
game_div_match = re.search(
    r'(?P<indent>[ \t]*)<div\s*\n(?P=indent)\s*style=\{\{\s*\n(?P=indent)\s*opacity:\s*gameVisible\s*\?\s*1\s*:\s*0,',
    new_text
)
if not game_div_match:
    stop("Could not locate main game container")

indent = game_div_match.group('indent')
button_block = f'''{indent}{{gameVisible && !shopOpen && (
{indent}  <button
{indent}    type="button"
{indent}    aria-label="Open Key Shop"
{indent}    onClick={{() => setShopOpen(true)}}
{indent}    style={{{{
{indent}      position: "fixed",
{indent}      right: 14,
{indent}      bottom: 14,
{indent}      zIndex: 12500,
{indent}      padding: "10px 15px",
{indent}      border: "1px solid rgba(220, 178, 111, .72)",
{indent}      borderRadius: 999,
{indent}      background: "rgba(35, 18, 12, .9)",
{indent}      color: "#f3dfb8",
{indent}      fontFamily: 'Georgia, "Times New Roman", serif',
{indent}      fontWeight: 700,
{indent}      letterSpacing: ".04em",
{indent}      boxShadow: "0 8px 24px rgba(0,0,0,.35)",
{indent}      cursor: "pointer",
{indent}    }}}}
{indent}  >
{indent}    KEY SHOP
{indent}  </button>
{indent})}}

'''
new_text = new_text[:game_div_match.start()] + button_block + new_text[game_div_match.start():]

# Insert shop overlay after the WoodBlockGame container by locating onReset line and the next closing div.
reset_pos = new_text.find('onResetToLibrary={onReturnToLibrary}')
if reset_pos == -1:
    stop("Could not locate WoodBlockGame reset prop")

close_div_pos = new_text.find('</div>', reset_pos)
if close_div_pos == -1:
    stop("Could not locate main game container closing div")
close_div_end = close_div_pos + len('</div>')

shop_overlay = f'''

{indent}{{shopOpen && (
{indent}  <div style={{{{ position: "fixed", inset: 0, zIndex: 14000 }}}}>
{indent}    <KeyShop onBack={{() => setShopOpen(false)}} />
{indent}  </div>
{indent})}}'''
new_text = new_text[:close_div_end] + shop_overlay + new_text[close_div_end:]

# Backup before write
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_GAME_TO_KEY_SHOP_V3_BACKUP_{stamp}.tsx"
shutil.copy2(TARGET, backup)

try:
    TARGET.write_text(new_text, encoding="utf-8")
    check = TARGET.read_text(encoding="utf-8")
    verify = [
        'WBC_GAME_TO_KEY_SHOP_V3',
        'import { useState } from "react";',
        'import KeyShop from "../KeyShop";',
        'KEY SHOP',
        '<KeyShop onBack={() => setShopOpen(false)} />',
        'pointerEvents: gameVisible && !shopOpen ? "auto" : "none"',
    ]
    for token in verify:
        if token not in check:
            raise RuntimeError("post-write verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, TARGET)
    raise SystemExit("FAILED - GameScreen.tsx restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_GAME_TO_KEY_SHOP_V3.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'TARGET=ROOT/"src/components/game/GameScreen.tsx"\n'
    + 'if not BACKUP.exists(): raise SystemExit("ROLLBACK STOP - missing backup")\n'
    + 'shutil.copy2(BACKUP,TARGET)\n'
    + 'print("OK - GameScreen Key Shop entry rolled back")\n',
    encoding="utf-8",
)

print("OK - KEY SHOP button added to game screen")
print("OK - shop opens as overlay; WoodBlockGame stays mounted")
print("OK - returning from shop preserves game state")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_GAME_TO_KEY_SHOP_V3.py")
