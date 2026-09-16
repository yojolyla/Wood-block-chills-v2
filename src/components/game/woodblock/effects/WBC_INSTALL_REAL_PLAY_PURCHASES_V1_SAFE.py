from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
KEYSHOP = ROOT / "src/components/KeyShop.tsx"
GAME = ROOT / "src/components/game/GameScreen.tsx"
ENT = ROOT / "src/lib/entitlements.ts"
BILL = ROOT / "src/lib/googlePlayBilling.ts"
LEDGER = ROOT / "src/lib/purchaseLedger.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\\nNo file was changed.")

for p in (KEYSHOP, GAME, ENT, BILL):
    if not p.exists():
        stop("Missing required file: " + str(p))

keyshop = KEYSHOP.read_text(encoding="utf-8")
game = GAME.read_text(encoding="utf-8")
ent = ENT.read_text(encoding="utf-8")
bill = BILL.read_text(encoding="utf-8")

for token in [
    'const testPurchase = (kind: "blossom" | "luna" | "fragments") => {',
    'onClick={() => testPurchase("blossom")}',
    'onClick={() =>testPurchase("luna")}',
    'onClick={() => testPurchase("fragments")}',
    'DEV purchase simulation',
]:
    if token not in keyshop:
        stop("KeyShop.tsx differs from verified state: " + token)

for token in [
    'const handleRemoveAdsPurchase = () => {',
    'setRemoveAdsEntitlement(true);',
    'className="wbc-game-remove-ads"',
]:
    if token not in game:
        stop("GameScreen.tsx differs from verified state: " + token)

for token in [
    'export function setRemoveAdsEntitlement',
    'wbc-entitlement-remove-ads',
]:
    if token not in ent:
        stop("entitlements.ts differs from verified state: " + token)

for token in [
    'PLAY_PRODUCT_IDS',
    'launchGooglePlayPurchase',
    'finishGooglePlayPurchase',
    'onGooglePlayPurchaseUpdated',
    'restoreGooglePlayPurchases',
]:
    if token not in bill:
        stop("googlePlayBilling.ts foundation missing token: " + token)

if LEDGER.exists():
    stop("src/lib/purchaseLedger.ts already exists")

if "WBC_REAL_PLAY_PURCHASES_V1" in keyshop or "WBC_REAL_PLAY_PURCHASES_V1" in game:
    stop("Real purchase wiring V1 already appears installed")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_REAL_PLAY_PURCHASES_V1_BACKUP_{stamp}"
for src in (KEYSHOP, GAME, ENT):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

ledger = 'const LEDGER_KEY = "wbc-play-processed-purchase-tokens-v1";\n\nfunction readTokens(): Set<string> {\n  try {\n    const raw = localStorage.getItem(LEDGER_KEY);\n    if (!raw) return new Set();\n    const parsed = JSON.parse(raw);\n    if (!Array.isArray(parsed)) return new Set();\n    return new Set(parsed.filter((v): v is string => typeof v === "string"));\n  } catch {\n    return new Set();\n  }\n}\n\nfunction writeTokens(tokens: Set<string>) {\n  localStorage.setItem(LEDGER_KEY, JSON.stringify([...tokens]));\n}\n\nexport function hasProcessedPurchaseToken(token: string) {\n  return readTokens().has(token);\n}\n\nexport function markPurchaseTokenProcessed(token: string) {\n  const tokens = readTokens();\n  tokens.add(token);\n  writeTokens(tokens);\n}\n'

keyshop_new = keyshop.replace(
    'import { useEffect, useState } from "react";',
    '''import { useEffect, useState } from "react";
import {
  PLAY_PRODUCT_IDS,
  finishGooglePlayPurchase,
  isGooglePlayBillingAvailable,
  launchGooglePlayPurchase,
  onGooglePlayPurchaseUpdated,
  queryGooglePlayProducts,
} from "../lib/googlePlayBilling";
import {
  hasProcessedPurchaseToken,
  markPurchaseTokenProcessed,
} from "../lib/purchaseLedger";''',
    1,
)

pattern = re.compile(
    r'\n  const testPurchase = \(kind: "blossom" \| "luna" \| "fragments"\) => \{\n'
    r'    if \(!import\.meta\.env\.DEV\) return;\n'
    r'    if \(kind === "blossom"\) setBlossomKeys\(\(v\) => v \+ 1\);\n'
    r'    if \(kind === "luna"\) setLunaKeys\(\(v\) => v \+ 3\);[^\n]*\n'
    r'    if \(kind === "fragments"\) setFragments\(\(v\) => v \+ 3\);\n'
    r'  \};\n',
    re.S,
)
if not pattern.search(keyshop_new):
    stop("Could not safely locate DEV KeyShop purchase function")

replacement = '''
  const [purchaseMessage, setPurchaseMessage] = useState("");

  useEffect(() => {
    if (!isGooglePlayBillingAvailable()) return;

    let removeListener: (() => Promise<void>) | undefined;
    let alive = true;

    void (async () => {
      try {
        await queryGooglePlayProducts();

        const handle = await onGooglePlayPurchaseUpdated(async (event) => {
          if (!alive) return;

          if (event.status === "pending") {
            setPurchaseMessage("PAYMENT PENDING");
            return;
          }

          if (event.status === "cancelled") {
            setPurchaseMessage("");
            return;
          }

          if (event.status !== "purchased" || !event.productId || !event.purchaseToken) {
            if (event.status === "error") setPurchaseMessage("PURCHASE ERROR");
            return;
          }

          if (hasProcessedPurchaseToken(event.purchaseToken)) return;

          const productId = event.productId;

          try {
            await finishGooglePlayPurchase(productId, event.purchaseToken);

            if (productId === PLAY_PRODUCT_IDS.blossom) {
              setBlossomKeys((v) => v + 1);
            } else if (productId === PLAY_PRODUCT_IDS.luna) {
              setLunaKeys((v) => v + 3);
            } else if (productId === PLAY_PRODUCT_IDS.fragments) {
              setFragments((v) => v + 3);
            } else {
              return;
            }

            markPurchaseTokenProcessed(event.purchaseToken);
            setPurchaseMessage("PURCHASE COMPLETE");
          } catch (error) {
            console.error("[WBC Billing] finish/grant failed", error);
            setPurchaseMessage("PURCHASE ERROR");
          }
        });

        removeListener = handle.remove;
      } catch (error) {
        console.error("[WBC Billing] Key Shop init failed", error);
        if (alive) setPurchaseMessage("STORE UNAVAILABLE");
      }
    })();

    return () => {
      alive = false;
      if (removeListener) void removeListener();
    };
  }, []);

  const buyProduct = async (
    productId:
      | typeof PLAY_PRODUCT_IDS.blossom
      | typeof PLAY_PRODUCT_IDS.luna
      | typeof PLAY_PRODUCT_IDS.fragments,
  ) => {
    if (!isGooglePlayBillingAvailable()) {
      setPurchaseMessage("ANDROID PURCHASE ONLY");
      return;
    }

    try {
      setPurchaseMessage("OPENING GOOGLE PLAY…");
      await launchGooglePlayPurchase(productId);
    } catch (error) {
      console.error("[WBC Billing] launch failed", error);
      setPurchaseMessage("STORE UNAVAILABLE");
    }
  };
'''

keyshop_new = pattern.sub("\n" + replacement, keyshop_new, count=1)
keyshop_new = keyshop_new.replace(
    'onClick={() => testPurchase("blossom")}',
    'onClick={() => void buyProduct(PLAY_PRODUCT_IDS.blossom)}',
    1,
).replace(
    'onClick={() =>testPurchase("luna")}',
    'onClick={() => void buyProduct(PLAY_PRODUCT_IDS.luna)}',
    1,
).replace(
    'onClick={() => testPurchase("fragments")}',
    'onClick={() => void buyProduct(PLAY_PRODUCT_IDS.fragments)}',
    1,
)
keyshop_new = keyshop_new.replace(
    '{import.meta.env.DEV && <div className="key-shop-dev-note">DEV purchase simulation</div>}',
    '{purchaseMessage && <div className="key-shop-dev-note">{purchaseMessage}</div>}',
    1,
)

game_new = game.replace(
    'import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement,subscribeEntitlementsChanged } from "../../lib/entitlements";',
    '''import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";
import {
  PLAY_PRODUCT_IDS,
  finishGooglePlayPurchase,
  isGooglePlayBillingAvailable,
  launchGooglePlayPurchase,
  onGooglePlayPurchaseUpdated,
  queryGooglePlayProducts,
  restoreGooglePlayPurchases,
} from "../../lib/googlePlayBilling";
import {
  hasProcessedPurchaseToken,
  markPurchaseTokenProcessed,
} from "../../lib/purchaseLedger";''',
    1,
)

old_handler = '''  const handleRemoveAdsPurchase = () => {
    if (!import.meta.env.DEV || adsRemoved) return;
    setRemoveAdsEntitlement(true);
    setAdsRemoved(true);
  };
'''
if old_handler not in game_new:
    stop("Could not safely locate current remove-ads DEV handler")

new_handler = '''  useEffect(() => {
    if (!isGooglePlayBillingAvailable()) return;

    let removeListener: (() => Promise<void>) | undefined;
    let alive = true;

    void (async () => {
      try {
        await queryGooglePlayProducts();

        const restored = await restoreGooglePlayPurchases();
        if (
          restored.purchases.some(
            (purchase) =>
              purchase.productId === PLAY_PRODUCT_IDS.removeAds &&
              purchase.status === "purchased",
          )
        ) {
          setRemoveAdsEntitlement(true);
          if (alive) setAdsRemoved(true);
        }

        const handle = await onGooglePlayPurchaseUpdated(async (event) => {
          if (
            !alive ||
            event.status !== "purchased" ||
            event.productId !== PLAY_PRODUCT_IDS.removeAds ||
            !event.purchaseToken
          ) {
            return;
          }

          if (hasProcessedPurchaseToken(event.purchaseToken)) {
            setRemoveAdsEntitlement(true);
            setAdsRemoved(true);
            return;
          }

          try {
            if (!event.acknowledged) {
              await finishGooglePlayPurchase(
                PLAY_PRODUCT_IDS.removeAds,
                event.purchaseToken,
              );
            }

            setRemoveAdsEntitlement(true);
            setAdsRemoved(true);
            markPurchaseTokenProcessed(event.purchaseToken);
          } catch (error) {
            console.error("[WBC Billing] remove-ads finish failed", error);
          }
        });

        removeListener = handle.remove;
      } catch (error) {
        console.error("[WBC Billing] remove-ads init failed", error);
      }
    })();

    return () => {
      alive = false;
      if (removeListener) void removeListener();
    };
  }, []);

  const handleRemoveAdsPurchase = async () => {
    if (adsRemoved) return;

    if (!isGooglePlayBillingAvailable()) {
      console.info("[WBC Billing] Purchases are available in the Android app.");
      return;
    }

    try {
      await launchGooglePlayPurchase(PLAY_PRODUCT_IDS.removeAds);
    } catch (error) {
      console.error("[WBC Billing] remove-ads launch failed", error);
    }
  };
'''
game_new = game_new.replace(old_handler, new_handler, 1)

try:
    LEDGER.write_text(ledger, encoding="utf-8")
    KEYSHOP.write_text(keyshop_new, encoding="utf-8")
    GAME.write_text(game_new, encoding="utf-8")

    if "DEV purchase simulation" in KEYSHOP.read_text(encoding="utf-8"):
        raise RuntimeError("DEV Key Shop purchase simulation still present")
    if "if (!import.meta.env.DEV || adsRemoved) return;" in GAME.read_text(encoding="utf-8"):
        raise RuntimeError("DEV remove-ads instant entitlement still present")

    KEYSHOP.write_text(
        KEYSHOP.read_text(encoding="utf-8").replace(
            'export default function KeyShop({ onBack }: Props) {',
            'export default function KeyShop({ onBack }: Props) { // WBC_REAL_PLAY_PURCHASES_V1',
            1,
        ),
        encoding="utf-8",
    )
    GAME.write_text(
        GAME.read_text(encoding="utf-8").replace(
            'export default function GameScreen({ onReturnToLibrary }: Props) {',
            'export default function GameScreen({ onReturnToLibrary }: Props) { // WBC_REAL_PLAY_PURCHASES_V1',
            1,
        ),
        encoding="utf-8",
    )

except Exception as exc:
    for src in (KEYSHOP, GAME, ENT):
        b = backup / src.relative_to(ROOT)
        if b.exists():
            shutil.copy2(b, src)
    if LEDGER.exists():
        LEDGER.unlink()
    raise SystemExit("FAILED - previous files restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_REAL_PLAY_PURCHASES_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'FILES=[ROOT/"src/components/KeyShop.tsx",ROOT/"src/components/game/GameScreen.tsx",ROOT/"src/lib/entitlements.ts"]\n'
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + '    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))\n'
    + '    shutil.copy2(b,f)\n'
    + 'ledger=ROOT/"src/lib/purchaseLedger.ts"\n'
    + 'if ledger.exists(): ledger.unlink()\n'
    + 'print("OK - real Play purchase wiring rolled back")\n',
    encoding="utf-8",
)

print("OK - real Google Play purchase wiring installed")
print("OK - Key Shop DEV instant purchases removed")
print("OK - NO ADS DEV instant entitlement removed")
print("OK - Blossom/Luna/Fragments now wait for PURCHASED + finishPurchase")
print("OK - Remove Ads restores owned purchase on Android startup")
print("NOTE - Play Console products must exist before real test purchases can succeed")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_REAL_PLAY_PURCHASES_V1.py")
