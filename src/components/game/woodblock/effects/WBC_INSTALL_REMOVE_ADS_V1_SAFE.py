from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
KEYSHOP = ROOT / "src/components/KeyShop.tsx"
GAMESCREEN = ROOT / "src/components/game/GameScreen.tsx"
CSS = ROOT / "src/App.css"
ENTITLE = ROOT / "src/lib/entitlements.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (KEYSHOP, GAMESCREEN, CSS):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

keyshop = KEYSHOP.read_text(encoding="utf-8")
game = GAMESCREEN.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")

required_keyshop = [
    'export default function KeyShop({ onBack }: Props)',
    'const BLOSSOM_KEY = "wbc-wallet-blossom-keys";',
    '<div className="key-shop-screen">',
]
for token in required_keyshop:
    if token not in keyshop:
        stop("KeyShop.tsx differs from verified structure: " + token)

required_game = [
    'import WoodBlockGame from "./woodblock/WoodBlockGame";',
    '<WoodBlockGame',
    'onResetToLibrary={onReturnToLibrary}',
]
for token in required_game:
    if token not in game:
        stop("GameScreen.tsx differs from verified structure: " + token)

if "WBC_REMOVE_ADS_V1" in keyshop or "WBC_REMOVE_ADS_V1" in game or ENTITLE.exists():
    stop("Remove Ads V1 appears already installed")

# ---------- shared entitlement helper ----------
entitlement_code = '''const REMOVE_ADS_KEY = "wbc-entitlement-remove-ads";

export function hasRemoveAdsEntitlement() {
  return localStorage.getItem(REMOVE_ADS_KEY) === "1";
}

export function setRemoveAdsEntitlement(enabled: boolean) {
  localStorage.setItem(REMOVE_ADS_KEY, enabled ? "1" : "0");
  window.dispatchEvent(new Event("wbc-entitlements-changed"));
}

export function subscribeEntitlementsChanged(listener: () => void) {
  window.addEventListener("wbc-entitlements-changed", listener);
  return () => window.removeEventListener("wbc-entitlements-changed", listener);
}
'''

# ---------- KeyShop patch ----------
keyshop_new = keyshop.replace(
    'import { useEffect, useState } from "react";',
    'import { useEffect, useState } from "react";\nimport { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../lib/entitlements";',
    1,
)

state_anchor = '  const [fragments, setFragments] = useState(() => readCount(FRAGMENT_KEY));\n'
if state_anchor not in keyshop_new:
    stop("Could not locate KeyShop fragments state")

keyshop_new = keyshop_new.replace(
    state_anchor,
    state_anchor + '  const [adsRemoved, setAdsRemoved] = useState(() => hasRemoveAdsEntitlement()); // WBC_REMOVE_ADS_V1\n',
    1,
)

effect_anchor = '  useEffect(() => localStorage.setItem(FRAGMENT_KEY, String(fragments)), [fragments]);\n'
if effect_anchor not in keyshop_new:
    stop("Could not locate KeyShop effects")

keyshop_new = keyshop_new.replace(
    effect_anchor,
    effect_anchor + '''
  useEffect(() => subscribeEntitlementsChanged(() => setAdsRemoved(hasRemoveAdsEntitlement())), []);

  const handleRemoveAdsPurchase = () => {
    // DEV preview only. Production Google Play Billing will replace this handler later.
    if (!import.meta.env.DEV || adsRemoved) return;
    setRemoveAdsEntitlement(true);
    setAdsRemoved(true);
  };
''',
    1,
)

shop_wrap_anchor = '      <div className="key-shop-wrap">\n'
if shop_wrap_anchor not in keyshop_new:
    stop("Could not locate key-shop-wrap")

keyshop_button = '''      <div className="key-shop-wrap">
        <button
          type="button"
          className={`key-shop-remove-ads ${adsRemoved ? "is-owned" : ""}`}
          onClick={handleRemoveAdsPurchase}
          aria-label={adsRemoved ? "Ads removed" : "Play without ads for $4.99"}
          disabled={adsRemoved}
        >
          <span>{adsRemoved ? "ADS REMOVED ✓" : "PLAY WITHOUT ADS"}</span>
          {!adsRemoved && <strong>$4.99</strong>}
        </button>
'''
keyshop_new = keyshop_new.replace(shop_wrap_anchor, keyshop_button, 1)

# ---------- GameScreen patch ----------
if 'import { useState } from "react";' in game:
    game_new = game.replace(
        'import { useState } from "react";',
        'import { useEffect, useState } from "react";\nimport { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";',
        1,
    )
else:
    game_new = game.replace(
        'import StoryGameFlow from "../story/StoryGameFlow";',
        'import { useEffect, useState } from "react";\nimport { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";\nimport StoryGameFlow from "../story/StoryGameFlow";',
        1,
    )

sig = re.search(r'(export\s+default\s+function\s+GameScreen\s*\(\s*\{\s*onReturnToLibrary\s*\}\s*:\s*Props\s*\)\s*\{)', game_new)
if not sig:
    stop("Could not locate GameScreen function signature")

insert_at = sig.end()
game_new = (
    game_new[:insert_at]
    + '\n  const [adsRemoved, setAdsRemoved] = useState(() => hasRemoveAdsEntitlement()); // WBC_REMOVE_ADS_V1\n'
      '  useEffect(() => subscribeEntitlementsChanged(() => setAdsRemoved(hasRemoveAdsEntitlement())), []);\n'
      '  const handleRemoveAdsPurchase = () => {\n'
      '    if (!import.meta.env.DEV || adsRemoved) return;\n'
      '    setRemoveAdsEntitlement(true);\n'
      '    setAdsRemoved(true);\n'
      '  };\n'
    + game_new[insert_at:]
)

# Add game no-ads button inside fragment, before main game container or before WoodBlockGame div.
insert_marker = '          {import.meta.env.DEV && (\n            <button onClick={onAllClear}>'
pos = game_new.find(insert_marker)
if pos == -1:
    stop("Could not locate TEST ALL CLEAR block")

# Find end of dev clear block
end_dev = game_new.find('          )}', pos)
if end_dev == -1:
    stop("Could not locate end of TEST ALL CLEAR block")
end_dev += len('          )}')

game_button = '''

          {!adsRemoved && (
            <button
              type="button"
              className="wbc-game-remove-ads"
              onClick={handleRemoveAdsPurchase}
              aria-label="Remove ads forever for $4.99"
            >
              <span>NO ADS</span>
              <strong>$4.99</strong>
            </button>
          )}

          {adsRemoved && (
            <div className="wbc-game-ad-free-badge" aria-label="Ads removed">
              AD-FREE ✓
            </div>
          )}
'''
game_new = game_new[:end_dev] + game_button + game_new[end_dev:]

# ---------- CSS ----------
css_add = r'''

/* ===== WBC_REMOVE_ADS_V1 ===== */
.key-shop-remove-ads {
  position: absolute;
  left: 50%;
  bottom: 3.2%;
  transform: translateX(-50%);
  z-index: 9;
  min-width: 44%;
  padding: 9px 16px 8px;
  border: 1px solid rgba(219, 177, 108, .72);
  border-radius: 999px;
  background: rgba(35, 18, 12, .90);
  color: #f3dfb8;
  font-family: Georgia, "Times New Roman", serif;
  text-align: center;
  box-shadow: 0 8px 24px rgba(0,0,0,.28);
  cursor: pointer;
}
.key-shop-remove-ads span {
  display: inline-block;
  margin-right: 10px;
  font-weight: 700;
  letter-spacing: .045em;
}
.key-shop-remove-ads strong {
  color: #f8e6bf;
  font-size: 1.04em;
}
.key-shop-remove-ads.is-owned {
  cursor: default;
  opacity: .82;
}

.wbc-game-remove-ads,
.wbc-game-ad-free-badge {
  position: fixed;
  right: 14px;
  bottom: 66px;
  z-index: 12600;
  border: 1px solid rgba(219, 177, 108, .72);
  border-radius: 999px;
  padding: 8px 12px;
  background: rgba(35, 18, 12, .90);
  color: #f3dfb8;
  font-family: Georgia, "Times New Roman", serif;
  box-shadow: 0 8px 24px rgba(0,0,0,.30);
}
.wbc-game-remove-ads {
  cursor: pointer;
}
.wbc-game-remove-ads span {
  margin-right: 7px;
  font-weight: 700;
}
.wbc-game-remove-ads strong {
  color: #f8e6bf;
}
.wbc-game-ad-free-badge {
  pointer-events: none;
  opacity: .82;
  font-weight: 700;
  letter-spacing: .04em;
}
'''

# ---------- backup/write ----------
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_REMOVE_ADS_V1_BACKUP_{stamp}"

for src in (KEYSHOP, GAMESCREEN, CSS):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

try:
    ENTITLE.parent.mkdir(parents=True, exist_ok=True)
    ENTITLE.write_text(entitlement_code, encoding="utf-8")
    KEYSHOP.write_text(keyshop_new, encoding="utf-8")
    GAMESCREEN.write_text(game_new, encoding="utf-8")
    CSS.write_text(css + css_add, encoding="utf-8")

    checks = {
        KEYSHOP: ["WBC_REMOVE_ADS_V1", "PLAY WITHOUT ADS", "$4.99", "ADS REMOVED ✓"],
        GAMESCREEN: ["WBC_REMOVE_ADS_V1", "NO ADS", "$4.99", "AD-FREE ✓"],
        CSS: ["WBC_REMOVE_ADS_V1", ".key-shop-remove-ads", ".wbc-game-remove-ads"],
        ENTITLE: ["wbc-entitlement-remove-ads", "setRemoveAdsEntitlement"],
    }
    for path, tokens in checks.items():
        content = path.read_text(encoding="utf-8")
        for token in tokens:
            if token not in content:
                raise RuntimeError(f"verification failed in {path.name}: {token}")

except Exception as exc:
    for src in (KEYSHOP, GAMESCREEN, CSS):
        dst = backup / src.relative_to(ROOT)
        if dst.exists():
            shutil.copy2(dst, src)
    ENTITLE.unlink(missing_ok=True)
    raise SystemExit("FAILED - previous files restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_REMOVE_ADS_V1.py"
rollback.write_text(
    "from pathlib import Path\nimport shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'FILES=[ROOT/"src/components/KeyShop.tsx",ROOT/"src/components/game/GameScreen.tsx",ROOT/"src/App.css"]\n'
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + '    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))\n'
    + '    shutil.copy2(b,f)\n'
    + '(ROOT/"src/lib/entitlements.ts").unlink(missing_ok=True)\n'
    + 'print("OK - Remove Ads V1 rolled back")\n',
    encoding="utf-8",
)

print("OK - Remove Ads V1 installed")
print("OK - Key Shop: PLAY WITHOUT ADS · $4.99")
print("OK - Game screen: NO ADS · $4.99")
print("OK - DEV purchase simulation stores permanent local entitlement")
print("OK - Production button remains visible but DEV-only simulation does not activate there")
print("OK - Shared entitlement state syncs between game and shop")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_REMOVE_ADS_V1.py")
