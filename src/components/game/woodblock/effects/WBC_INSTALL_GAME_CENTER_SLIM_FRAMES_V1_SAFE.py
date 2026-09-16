from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path('/workspaces/Wood-block-chills-v2')
GAME = ROOT / 'src/components/game/GameScreen.tsx'
KEYSHOP = ROOT / 'src/components/KeyShop.tsx'
CSS = ROOT / 'src/App.css'

def stop(msg: str):
    raise SystemExit('STOP - ' + msg + '\nNo file was changed.')

for p in (GAME, KEYSHOP, CSS):
    if not p.exists():
        stop('Missing required file: ' + str(p))

game = GAME.read_text(encoding='utf-8')
keyshop = KEYSHOP.read_text(encoding='utf-8')
css = CSS.read_text(encoding='utf-8')

for token in [
    'WBC_REMOVE_ADS_V1',
    'WBC_GAME_TO_KEY_SHOP_V3',
    'className="wbc-game-remove-ads"',
    'KEY SHOP',
]:
    if token not in game:
        stop('GameScreen.tsx differs from verified state: ' + token)

for token in [
    'WBC_REMOVE_ADS_V1',
    'className={`key-shop-remove-ads ${adsRemoved ? "is-owned" : ""}`}',
    'PLAY WITHOUT ADS',
    'ADS REMOVED ✓',
]:
    if token not in keyshop:
        stop('KeyShop.tsx differs from verified state: ' + token)

for token in [
    '/* ===== WBC_REMOVE_ADS_V1 ===== */',
    '.key-shop-remove-ads {',
    '.wbc-game-remove-ads,',
]:
    if token not in css:
        stop('App.css differs from verified state: ' + token)

if 'WBC_GAME_CENTER_SLIM_FRAMES_V1' in game or 'WBC_GAME_CENTER_SLIM_FRAMES_V1' in css:
    stop('This patch already appears installed')

stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup = ROOT / f'WBC_GAME_CENTER_SLIM_FRAMES_V1_BACKUP_{stamp}'
for src in (GAME, KEYSHOP, CSS):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

# GameScreen: add a class to existing KEY SHOP button
pattern = re.compile(
    r'(<button\s*\n(?:(?!</button>).)*?aria-label="Open Key Shop"\s*\n)(?:(?!</button>).)*?(>\s*\n\s*KEY SHOP\s*\n\s*</button>)',
    re.S,
)
match = pattern.search(game)
if not match:
    stop('Could not safely locate KEY SHOP button')

block = match.group(0)
if 'className="wbc-game-key-shop"' not in block:
    if 'type="button"' not in block:
        stop('KEY SHOP button has no type attribute')
    block = block.replace(
        'type="button"',
        'type="button"\n              className="wbc-game-key-shop" // WBC_GAME_CENTER_SLIM_FRAMES_V1',
        1,
    )
game_new = game[:match.start()] + block + game[match.end():]

# KeyShop: remove ad-specific import/state/effect/handler/button
keyshop_new = keyshop

keyshop_new = re.sub(
    r'\n?import \{[^;\n]*hasRemoveAdsEntitlement[^;\n]*\} from "\.\./lib/entitlements";\n',
    '\n',
    keyshop_new,
    count=1,
)

keyshop_new = re.sub(
    r'\n\s*const \[adsRemoved,\s*setAdsRemoved\] = useState\(\(\) => hasRemoveAdsEntitlement\(\)\);[^\n]*\n',
    '\n',
    keyshop_new,
    count=1,
)

keyshop_new = re.sub(
    r'\n\s*useEffect\(\(\) => subscribeEntitlementsChanged\(\(\) => setAdsRemoved\(hasRemoveAdsEntitlement\(\)\)\), \[\]\);\n',
    '\n',
    keyshop_new,
    count=1,
)

keyshop_new = re.sub(
    r'\n\s*const handleRemoveAdsPurchase = \(\) => \{\n(?:(?!\n\s*\};).)*\n\s*\};\n',
    '\n',
    keyshop_new,
    count=1,
    flags=re.S,
)

keyshop_new = re.sub(
    r'\n\s*<button\n(?:(?!</button>).)*?className=\{`key-shop-remove-ads \$\{adsRemoved \? "is-owned" : ""\}`\}(?:(?!</button>).)*?</button>\n',
    '\n',
    keyshop_new,
    count=1,
    flags=re.S,
)

for token in ['key-shop-remove-ads', 'PLAY WITHOUT ADS', 'ADS REMOVED', 'adsRemoved']:
    if token in keyshop_new:
        stop('Could not fully remove Key Shop ad-purchase UI safely: ' + token)

css_add = r'''
/* ===== WBC_GAME_CENTER_SLIM_FRAMES_V1 =====
   Game screen only: slim framed NO ADS + KEY SHOP centered on the desk.
   Key Shop contains no ad-purchase UI.
*/
.wbc-game-remove-ads,
.wbc-game-ad-free-badge,
.wbc-game-key-shop {
  position: fixed !important;
  bottom: 26px !important;
  z-index: 12600 !important;
  height: 28px !important;
  min-height: 28px !important;
  padding: 0 13px !important;
  border: 1px solid rgba(218, 187, 132, .72) !important;
  border-radius: 999px !important;
  background: linear-gradient(180deg, rgba(49, 34, 27, .86), rgba(26, 18, 15, .88)) !important;
  color: rgba(242, 224, 191, .96) !important;
  font-family: Georgia, "Times New Roman", serif !important;
  font-size: 11.5px !important;
  font-weight: 500 !important;
  line-height: 26px !important;
  letter-spacing: .05em !important;
  white-space: nowrap !important;
  box-shadow:
    inset 0 0 0 1px rgba(255, 239, 208, .12),
    0 0 0 1px rgba(110, 79, 49, .18),
    0 3px 8px rgba(0, 0, 0, .16) !important;
  text-shadow: 0 1px 2px rgba(0,0,0,.46) !important;
  overflow: hidden !important;
}

.wbc-game-remove-ads::before,
.wbc-game-ad-free-badge::before,
.wbc-game-key-shop::before {
  content: "";
  position: absolute;
  inset: 2px;
  border: 1px solid rgba(244, 219, 174, .22);
  border-radius: 999px;
  pointer-events: none;
}

.wbc-game-remove-ads,
.wbc-game-ad-free-badge {
  left: calc(50% - 72px) !important;
  right: auto !important;
  width: 132px !important;
  transform: translateX(-50%) !important;
}

.wbc-game-key-shop {
  left: calc(50% + 64px) !important;
  right: auto !important;
  width: 116px !important;
  transform: translateX(-50%) !important;
  cursor: pointer !important;
}

.wbc-game-remove-ads span {
  margin-right: 5px !important;
  font-weight: 500 !important;
}

.wbc-game-remove-ads strong {
  color: rgba(247, 229, 195, .98) !important;
  font-size: 11.5px !important;
  font-weight: 500 !important;
}

.wbc-game-ad-free-badge {
  text-align: center !important;
  pointer-events: none !important;
  opacity: .86 !important;
}

.wbc-game-remove-ads:hover,
.wbc-game-key-shop:hover {
  border-color: rgba(232, 201, 145, .86) !important;
  background: linear-gradient(180deg, rgba(56, 39, 31, .90), rgba(30, 21, 17, .90)) !important;
}

.wbc-game-remove-ads:active,
.wbc-game-key-shop:active {
  transform: translateX(-50%) translateY(1px) !important;
}

.key-shop-remove-ads,
.key-shop-no-ads,
.key-shop-ad-frame,
.key-shop-ad-card,
.key-shop-ad-panel,
.key-shop-ad-free,
.key-shop-ad-free-badge,
.key-shop-ad-button {
  display: none !important;
}

@media (max-width: 430px) {
  .wbc-game-remove-ads,
  .wbc-game-ad-free-badge {
    left: calc(50% - 64px) !important;
    width: 118px !important;
    font-size: 10.5px !important;
  }

  .wbc-game-key-shop {
    left: calc(50% + 58px) !important;
    width: 106px !important;
    font-size: 10.5px !important;
  }
}
'''

try:
    GAME.write_text(game_new, encoding='utf-8')
    KEYSHOP.write_text(keyshop_new, encoding='utf-8')
    CSS.write_text(css + css_add, encoding='utf-8')

    g = GAME.read_text(encoding='utf-8')
    k = KEYSHOP.read_text(encoding='utf-8')
    c = CSS.read_text(encoding='utf-8')

    for token in [
        'WBC_GAME_CENTER_SLIM_FRAMES_V1',
        'className="wbc-game-key-shop"',
        'className="wbc-game-remove-ads"',
    ]:
        if token not in g:
            raise RuntimeError('GameScreen verification failed: ' + token)

    for token in ['key-shop-remove-ads', 'PLAY WITHOUT ADS', 'ADS REMOVED', 'adsRemoved']:
        if token in k:
            raise RuntimeError('KeyShop ad UI still present: ' + token)

    for token in [
        'WBC_GAME_CENTER_SLIM_FRAMES_V1',
        '.wbc-game-key-shop',
        'height: 28px !important;',
    ]:
        if token not in c:
            raise RuntimeError('CSS verification failed: ' + token)

except Exception as exc:
    for src in (GAME, KEYSHOP, CSS):
        b = backup / src.relative_to(ROOT)
        if b.exists():
            shutil.copy2(b, src)
    raise SystemExit('FAILED - previous files restored: ' + str(exc))

rollback = ROOT / 'WBC_ROLLBACK_GAME_CENTER_SLIM_FRAMES_V1.py'
rollback.write_text(
    'from pathlib import Path\n'
    'import shutil\n'
    "ROOT=Path('/workspaces/Wood-block-chills-v2')\n"
    + 'BACKUP=Path(' + repr(str(backup)) + ')\n'
    + "FILES=[ROOT/'src/components/game/GameScreen.tsx',ROOT/'src/components/KeyShop.tsx',ROOT/'src/App.css']\n"
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + '    if not b.exists(): raise SystemExit(\'ROLLBACK STOP - missing backup: \' + str(b))\n'
    + '    shutil.copy2(b,f)\n'
    + "print('OK - centered slim framed buttons patch rolled back')\n",
    encoding='utf-8',
)

print('OK - game screen NO ADS and KEY SHOP centered with slim framed style')
print('OK - Key Shop ad-purchase UI removed completely')
print('OK - existing game NO ADS entitlement behavior preserved')
print('Backup:', backup)
print('ROLLBACK COMMAND: python WBC_ROLLBACK_GAME_CENTER_SLIM_FRAMES_V1.py')
