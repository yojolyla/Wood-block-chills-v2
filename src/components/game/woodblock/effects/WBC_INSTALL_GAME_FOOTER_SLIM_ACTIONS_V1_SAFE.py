from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
GAME = ROOT / "src/components/game/GameScreen.tsx"
CSS = ROOT / "src/App.css"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not GAME.exists() or not CSS.exists():
    stop("GameScreen.tsx or App.css is missing")

game = GAME.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")

for token in [
    'WBC_GAME_TO_KEY_SHOP_V3',
    'WBC_REMOVE_ADS_V1',
    'className="wbc-game-remove-ads"',
    'className="wbc-game-ad-free-badge"',
    'aria-label="Open Key Shop"',
    'KEY SHOP',
]:
    if token not in game:
        stop("GameScreen.tsx differs from verified state: " + token)

for token in [
    '/* ===== WBC_REMOVE_ADS_V1 ===== */',
    '.wbc-game-remove-ads,',
    '.wbc-game-ad-free-badge {',
]:
    if token not in css:
        stop("App.css differs from verified state: " + token)

if "WBC_GAME_FOOTER_SLIM_ACTIONS_V1" in game or "WBC_GAME_FOOTER_SLIM_ACTIONS_V1" in css:
    stop("Slim footer actions V1 already appears installed")

pattern = re.compile(
    r'(<button\s*\n(?:(?!</button>).)*?aria-label="Open Key Shop"\s*\n)(?:(?!</button>).)*?(>\s*\n\s*KEY SHOP\s*\n\s*</button>)',
    re.S,
)
match = pattern.search(game)
if not match:
    stop("Could not safely locate the existing KEY SHOP button")

button_block = match.group(0)
if 'className="wbc-game-key-shop"' not in button_block:
    if 'type="button"' not in button_block:
        stop("KEY SHOP button has no type attribute")
    button_block = button_block.replace(
        'type="button"',
        'type="button"\n              className="wbc-game-key-shop" // WBC_GAME_FOOTER_SLIM_ACTIONS_V1',
        1,
    )

game_new = game[:match.start()] + button_block + game[match.end():]

css_add = r"""
/* ===== WBC_GAME_FOOTER_SLIM_ACTIONS_V1 ===== */
.wbc-game-remove-ads,
.wbc-game-ad-free-badge,
.wbc-game-key-shop {
  position: fixed !important;
  bottom: 28px !important;
  z-index: 12600 !important;
  height: 30px !important;
  min-height: 30px !important;
  padding: 0 14px !important;
  border: 1px solid rgba(214, 181, 123, .42) !important;
  border-radius: 999px !important;
  background: linear-gradient(180deg, rgba(39, 26, 20, .80), rgba(23, 16, 13, .82)) !important;
  color: rgba(239, 220, 184, .94) !important;
  font-family: Georgia, "Times New Roman", serif !important;
  font-size: 12px !important;
  font-weight: 500 !important;
  line-height: 28px !important;
  letter-spacing: .045em !important;
  white-space: nowrap !important;
  box-shadow: inset 0 0 0 1px rgba(255, 238, 201, .045), 0 2px 7px rgba(0, 0, 0, .18) !important;
  text-shadow: 0 1px 2px rgba(0,0,0,.45) !important;
  backdrop-filter: blur(2px);
  -webkit-backdrop-filter: blur(2px);
}

.wbc-game-remove-ads,
.wbc-game-ad-free-badge {
  left: calc(50% - 78px) !important;
  right: auto !important;
  width: 142px !important;
  transform: translateX(-50%) !important;
}

.wbc-game-key-shop {
  left: calc(50% + 70px) !important;
  right: auto !important;
  width: 126px !important;
  transform: translateX(-50%) !important;
  cursor: pointer !important;
}

.wbc-game-remove-ads {
  cursor: pointer !important;
}

.wbc-game-remove-ads span {
  margin-right: 6px !important;
  font-weight: 500 !important;
}

.wbc-game-remove-ads strong {
  color: rgba(247, 229, 194, .96) !important;
  font-size: 12px !important;
  font-weight: 500 !important;
}

.wbc-game-ad-free-badge {
  pointer-events: none !important;
  text-align: center !important;
  opacity: .84 !important;
  font-weight: 500 !important;
}

.wbc-game-remove-ads:hover,
.wbc-game-key-shop:hover {
  border-color: rgba(226, 194, 137, .56) !important;
  background: linear-gradient(180deg, rgba(45, 30, 23, .84), rgba(27, 18, 14, .86)) !important;
}

.wbc-game-remove-ads:active,
.wbc-game-key-shop:active {
  transform: translateX(-50%) translateY(1px) !important;
}

@media (max-width: 430px) {
  .wbc-game-remove-ads,
  .wbc-game-ad-free-badge {
    left: calc(50% - 69px) !important;
    width: 126px !important;
    padding: 0 10px !important;
    font-size: 11px !important;
  }

  .wbc-game-key-shop {
    left: calc(50% + 63px) !important;
    width: 112px !important;
    padding: 0 10px !important;
    font-size: 11px !important;
  }
}
"""

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_GAME_FOOTER_SLIM_ACTIONS_V1_BACKUP_{stamp}"

for src in (GAME, CSS):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

try:
    GAME.write_text(game_new, encoding="utf-8")
    CSS.write_text(css + css_add, encoding="utf-8")

    check_game = GAME.read_text(encoding="utf-8")
    check_css = CSS.read_text(encoding="utf-8")

    for token in [
        'className="wbc-game-key-shop"',
        'WBC_GAME_FOOTER_SLIM_ACTIONS_V1',
        'KEY SHOP',
        'className="wbc-game-remove-ads"',
    ]:
        if token not in check_game:
            raise RuntimeError("GameScreen verification failed: " + token)

    for token in [
        'WBC_GAME_FOOTER_SLIM_ACTIONS_V1',
        '.wbc-game-key-shop',
        'height: 30px !important;',
        'width: 142px !important;',
        'width: 126px !important;',
    ]:
        if token not in check_css:
            raise RuntimeError("CSS verification failed: " + token)

except Exception as exc:
    for src in (GAME, CSS):
        dst = backup / src.relative_to(ROOT)
        if dst.exists():
            shutil.copy2(dst, src)
    raise SystemExit("FAILED - previous files restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_GAME_FOOTER_SLIM_ACTIONS_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'FILES=[ROOT/"src/components/game/GameScreen.tsx",ROOT/"src/App.css"]\n'
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + '    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))\n'
    + '    shutil.copy2(b,f)\n'
    + 'print("OK - slim game footer buttons rolled back")\n',
    encoding="utf-8",
)

print("OK - slim centered game footer buttons installed")
print("OK - NO ADS $4.99 and KEY SHOP centered side-by-side")
print("OK - height reduced to 30px with thin muted antique-gold frame")
print("OK - existing click behavior preserved")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_GAME_FOOTER_SLIM_ACTIONS_V1.py")
