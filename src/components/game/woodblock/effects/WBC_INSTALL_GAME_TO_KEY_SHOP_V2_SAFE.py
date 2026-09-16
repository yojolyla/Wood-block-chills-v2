from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
TARGET = ROOT / "src/components/game/GameScreen.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not TARGET.exists():
    stop("missing src/components/game/GameScreen.tsx")

text = TARGET.read_text(encoding="utf-8")

required = [
    'import StoryGameFlow from "../story/StoryGameFlow";',
    'import WoodBlockGame from "./woodblock/WoodBlockGame";',
    'export default function GameScreen({ onReturnToLibrary }: Props){',
    '<StoryGameFlow onEndingExplore={onReturnToLibrary}>',
    '<WoodBlockGame',
    'onResetToLibrary={onReturnToLibrary}',
]
for token in required:
    if token not in text:
        stop("GameScreen.tsx differs from the verified structure: " + token)

if 'WBC_GAME_TO_KEY_SHOP_V2' in text or 'import KeyShop from "../KeyShop";' in text:
    stop("Game-to-Key-Shop patch already appears installed")

# 1) add imports
new_text = text.replace(
    'import StoryGameFlow from "../story/StoryGameFlow";',
    'import { useState } from "react";\nimport KeyShop from "../KeyShop";\nimport StoryGameFlow from "../story/StoryGameFlow";',
    1,
)

# 2) add state
fn_anchor = 'export default function GameScreen({ onReturnToLibrary }: Props){\n'
if fn_anchor not in new_text:
    stop("Could not locate GameScreen function opening")
new_text = new_text.replace(
    fn_anchor,
    fn_anchor + '  const [shopOpen, setShopOpen] = useState(false); // WBC_GAME_TO_KEY_SHOP_V2\n',
    1,
)

# 3) disable game input while shop is open
old_pointer = 'pointerEvents: gameVisible ? "auto" : "none",'
if old_pointer not in new_text:
    stop("Could not locate game pointerEvents line")
new_text = new_text.replace(
    old_pointer,
    'pointerEvents: gameVisible && !shopOpen ? "auto" : "none",',
    1,
)

# 4) insert shop button before game div
game_div_anchor = '''        <div
          style={{
            opacity: gameVisible ? 1 : 0,
'''
if game_div_anchor not in new_text:
    stop("Could not locate game container anchor")

button_block = '''        {gameVisible && !shopOpen && (
          <button
            type="button"
            aria-label="Open Key Shop"
            onClick={() => setShopOpen(true)}
            style={{
              position: "fixed",
              right: 14,
              bottom: 14,
              zIndex: 12500,
              padding: "10px 15px",
              border: "1px solid rgba(220, 178, 111, .72)",
              borderRadius: 999,
              background: "rgba(35, 18, 12, .9)",
              color: "#f3dfb8",
              fontFamily: 'Georgia, "Times New Roman", serif',
              fontWeight: 700,
              letterSpacing: ".04em",
              boxShadow: "0 8px 24px rgba(0,0,0,.35)",
              cursor: "pointer",
            }}
          >
            KEY SHOP
          </button>
        )}

'''
new_text = new_text.replace(game_div_anchor, button_block + game_div_anchor, 1)

# 5) insert shop overlay after game div, before fragment closing
wood_end_anchor = '''        </div>
        </>
'''
if wood_end_anchor not in new_text:
    stop("Could not locate GameScreen closing anchor")

shop_overlay = '''        </div>

        {shopOpen && (
          <div style={{ position: "fixed", inset: 0, zIndex: 14000 }}>
            <KeyShop onBack={() => setShopOpen(false)} />
          </div>
        )}
        </>
'''
new_text = new_text.replace(wood_end_anchor, shop_overlay, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_GAME_TO_KEY_SHOP_V2_BACKUP_{stamp}.tsx"
shutil.copy2(TARGET, backup)

try:
    TARGET.write_text(new_text, encoding="utf-8")
    check = TARGET.read_text(encoding="utf-8")
    for token in [
        'WBC_GAME_TO_KEY_SHOP_V2',
        'import KeyShop from "../KeyShop";',
        'const [shopOpen, setShopOpen] = useState(false);',
        'KEY SHOP',
        '<KeyShop onBack={() => setShopOpen(false)} />',
        'pointerEvents: gameVisible && !shopOpen ? "auto" : "none"',
    ]:
        if token not in check:
            raise RuntimeError("post-write verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, TARGET)
    raise SystemExit("FAILED - GameScreen.tsx restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_GAME_TO_KEY_SHOP_V2.py"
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
print("OK - game component stays mounted while shop is open")
print("OK - game input is disabled while shop is open")
print("OK - KeyShop back returns to the same game state")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_GAME_TO_KEY_SHOP_V2.py")
