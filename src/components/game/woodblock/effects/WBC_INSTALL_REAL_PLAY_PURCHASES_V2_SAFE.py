from pathlib import Path
import re, shutil
from datetime import datetime

ROOT=Path('/workspaces/Wood-block-chills-v2')
KEYSHOP=ROOT/'src/components/KeyShop.tsx'
GAME=ROOT/'src/components/game/GameScreen.tsx'
ENT=ROOT/'src/lib/entitlements.ts'
BILL=ROOT/'src/lib/googlePlayBilling.ts'
LEDGER=ROOT/'src/lib/purchaseLedger.ts'

def stop(msg):
    raise SystemExit('STOP - '+msg+'\\nNo file was changed.')

for p in (KEYSHOP,GAME,ENT,BILL):
    if not p.exists(): stop('Missing required file: '+str(p))

keyshop=KEYSHOP.read_text(encoding='utf-8')
game=GAME.read_text(encoding='utf-8')
ent=ENT.read_text(encoding='utf-8')
bill=BILL.read_text(encoding='utf-8')

for token in [
    'const testPurchase = (kind: "blossom" | "luna" | "fragments") => {',
    'className="key-shop-hotspot key-shop-buy-blossom"',
    'className="key-shop-hotspot key-shop-buy-luna"',
    'className="key-shop-hotspot key-shop-buy-fragments"',
    'DEV purchase simulation',
]:
    if token not in keyshop: stop('KeyShop.tsx differs from verified state: '+token)

for token in ['const handleRemoveAdsPurchase = () => {','setRemoveAdsEntitlement(true);','className="wbc-game-remove-ads"']:
    if token not in game: stop('GameScreen.tsx differs from verified state: '+token)

for token in ['PLAY_PRODUCT_IDS','launchGooglePlayPurchase','finishGooglePlayPurchase','onGooglePlayPurchaseUpdated','restoreGooglePlayPurchases']:
    if token not in bill: stop('googlePlayBilling.ts foundation missing token: '+token)

if LEDGER.exists(): stop('src/lib/purchaseLedger.ts already exists')
if 'WBC_REAL_PLAY_PURCHASES_V2' in keyshop or 'WBC_REAL_PLAY_PURCHASES_V2' in game:
    stop('Real purchase wiring V2 already appears installed')

stamp=datetime.now().strftime('%Y%m%d_%H%M%S')
backup=ROOT/f'WBC_REAL_PLAY_PURCHASES_V2_BACKUP_{stamp}'
for src in (KEYSHOP,GAME,ENT):
    dst=backup/src.relative_to(ROOT); dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)

ledger='const LEDGER_KEY = "wbc-play-processed-purchase-tokens-v1";\n\nfunction readTokens(): Set<string> {\n  try {\n    const raw = localStorage.getItem(LEDGER_KEY);\n    if (!raw) return new Set();\n    const parsed = JSON.parse(raw);\n    if (!Array.isArray(parsed)) return new Set();\n    return new Set(parsed.filter((v): v is string => typeof v === "string"));\n  } catch {\n    return new Set();\n  }\n}\n\nfunction writeTokens(tokens: Set<string>) {\n  localStorage.setItem(LEDGER_KEY, JSON.stringify([...tokens]));\n}\n\nexport function hasProcessedPurchaseToken(token: string) {\n  return readTokens().has(token);\n}\n\nexport function markPurchaseTokenProcessed(token: string) {\n  const tokens = readTokens();\n  tokens.add(token);\n  writeTokens(tokens);\n}\n'
keyshop_imports='import { useEffect, useState } from "react";\nimport {\n  PLAY_PRODUCT_IDS,\n  finishGooglePlayPurchase,\n  isGooglePlayBillingAvailable,\n  launchGooglePlayPurchase,\n  onGooglePlayPurchaseUpdated,\n  queryGooglePlayProducts,\n} from "../lib/googlePlayBilling";\nimport {\n  hasProcessedPurchaseToken,\n  markPurchaseTokenProcessed,\n} from "../lib/purchaseLedger";'
keyshop_replacement='  const [purchaseMessage, setPurchaseMessage] = useState("");\n\n  useEffect(() => {\n    if (!isGooglePlayBillingAvailable()) return;\n\n    let removeListener: (() => Promise<void>) | undefined;\n    let alive = true;\n\n    void (async () => {\n      try {\n        await queryGooglePlayProducts();\n\n        const handle = await onGooglePlayPurchaseUpdated(async (event) => {\n          if (!alive) return;\n\n          if (event.status === "pending") {\n            setPurchaseMessage("PAYMENT PENDING");\n            return;\n          }\n\n          if (event.status === "cancelled") {\n            setPurchaseMessage("");\n            return;\n          }\n\n          if (event.status !== "purchased" || !event.productId || !event.purchaseToken) {\n            if (event.status === "error") setPurchaseMessage("PURCHASE ERROR");\n            return;\n          }\n\n          if (hasProcessedPurchaseToken(event.purchaseToken)) return;\n\n          try {\n            await finishGooglePlayPurchase(event.productId, event.purchaseToken);\n\n            if (event.productId === PLAY_PRODUCT_IDS.blossom) {\n              setBlossomKeys((v) => v + 1);\n            } else if (event.productId === PLAY_PRODUCT_IDS.luna) {\n              setLunaKeys((v) => v + 3);\n            } else if (event.productId === PLAY_PRODUCT_IDS.fragments) {\n              setFragments((v) => v + 3);\n            } else {\n              return;\n            }\n\n            markPurchaseTokenProcessed(event.purchaseToken);\n            setPurchaseMessage("PURCHASE COMPLETE");\n          } catch (error) {\n            console.error("[WBC Billing] finish/grant failed", error);\n            setPurchaseMessage("PURCHASE ERROR");\n          }\n        });\n\n        removeListener = handle.remove;\n      } catch (error) {\n        console.error("[WBC Billing] Key Shop init failed", error);\n        if (alive) setPurchaseMessage("STORE UNAVAILABLE");\n      }\n    })();\n\n    return () => {\n      alive = false;\n      if (removeListener) void removeListener();\n    };\n  }, []);\n\n  const buyProduct = async (\n    productId:\n      | typeof PLAY_PRODUCT_IDS.blossom\n      | typeof PLAY_PRODUCT_IDS.luna\n      | typeof PLAY_PRODUCT_IDS.fragments,\n  ) => {\n    if (!isGooglePlayBillingAvailable()) {\n      setPurchaseMessage("ANDROID PURCHASE ONLY");\n      return;\n    }\n\n    try {\n      setPurchaseMessage("OPENING GOOGLE PLAY…");\n      await launchGooglePlayPurchase(productId);\n    } catch (error) {\n      console.error("[WBC Billing] launch failed", error);\n      setPurchaseMessage("STORE UNAVAILABLE");\n    }\n  };'
game_imports='import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";\nimport {\n  PLAY_PRODUCT_IDS,\n  finishGooglePlayPurchase,\n  isGooglePlayBillingAvailable,\n  launchGooglePlayPurchase,\n  onGooglePlayPurchaseUpdated,\n  queryGooglePlayProducts,\n  restoreGooglePlayPurchases,\n} from "../../lib/googlePlayBilling";\nimport {\n  hasProcessedPurchaseToken,\n  markPurchaseTokenProcessed,\n} from "../../lib/purchaseLedger";'
game_replacement='  useEffect(() => {\n    if (!isGooglePlayBillingAvailable()) return;\n\n    let removeListener: (() => Promise<void>) | undefined;\n    let alive = true;\n\n    void (async () => {\n      try {\n        await queryGooglePlayProducts();\n\n        const restored = await restoreGooglePlayPurchases();\n        if (\n          restored.purchases.some(\n            (purchase) =>\n              purchase.productId === PLAY_PRODUCT_IDS.removeAds &&\n              purchase.status === "purchased",\n          )\n        ) {\n          setRemoveAdsEntitlement(true);\n          if (alive) setAdsRemoved(true);\n        }\n\n        const handle = await onGooglePlayPurchaseUpdated(async (event) => {\n          if (\n            !alive ||\n            event.status !== "purchased" ||\n            event.productId !== PLAY_PRODUCT_IDS.removeAds ||\n            !event.purchaseToken\n          ) {\n            return;\n          }\n\n          if (hasProcessedPurchaseToken(event.purchaseToken)) {\n            setRemoveAdsEntitlement(true);\n            setAdsRemoved(true);\n            return;\n          }\n\n          try {\n            if (!event.acknowledged) {\n              await finishGooglePlayPurchase(\n                PLAY_PRODUCT_IDS.removeAds,\n                event.purchaseToken,\n              );\n            }\n\n            setRemoveAdsEntitlement(true);\n            setAdsRemoved(true);\n            markPurchaseTokenProcessed(event.purchaseToken);\n          } catch (error) {\n            console.error("[WBC Billing] remove-ads finish failed", error);\n          }\n        });\n\n        removeListener = handle.remove;\n      } catch (error) {\n        console.error("[WBC Billing] remove-ads init failed", error);\n      }\n    })();\n\n    return () => {\n      alive = false;\n      if (removeListener) void removeListener();\n    };\n  }, []);\n\n  const handleRemoveAdsPurchase = async () => {\n    if (adsRemoved) return;\n\n    if (!isGooglePlayBillingAvailable()) {\n      console.info("[WBC Billing] Purchases are available in the Android app.");\n      return;\n    }\n\n    try {\n      await launchGooglePlayPurchase(PLAY_PRODUCT_IDS.removeAds);\n    } catch (error) {\n      console.error("[WBC Billing] remove-ads launch failed", error);\n    }\n  };'

keyshop_new=keyshop.replace('import { useEffect, useState } from "react";',keyshop_imports,1)

pat=re.compile(r'\n\s*const testPurchase = \(kind: "blossom" \| "luna" \| "fragments"\) => \{.*?\n\s*\};',re.S)
if not pat.search(keyshop_new): stop('Could not safely locate testPurchase function')
keyshop_new=pat.sub('\n'+keyshop_replacement,keyshop_new,count=1)

for p,r in [
    (r'onClick\s*=\s*\{\s*\(\)\s*=>\s*testPurchase\("blossom"\)\s*\}','onClick={() => void buyProduct(PLAY_PRODUCT_IDS.blossom)}'),
    (r'onClick\s*=\s*\{\s*\(\)\s*=>\s*testPurchase\("luna"\)\s*\}','onClick={() => void buyProduct(PLAY_PRODUCT_IDS.luna)}'),
    (r'onClick\s*=\s*\{\s*\(\)\s*=>\s*testPurchase\("fragments"\)\s*\}','onClick={() => void buyProduct(PLAY_PRODUCT_IDS.fragments)}'),
]:
    keyshop_new,n=re.subn(p,r,keyshop_new,count=1)
    if n!=1: stop('Could not safely replace one purchase button handler')

keyshop_new=keyshop_new.replace(
    '{import.meta.env.DEV && <div className="key-shop-dev-note">DEV purchase simulation</div>}',
    '{purchaseMessage && <div className="key-shop-dev-note">{purchaseMessage}</div>}',1)

game_new=game.replace(
    'import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement,subscribeEntitlementsChanged } from "../../lib/entitlements";',
    game_imports,1)

gpat=re.compile(r'\n\s*const handleRemoveAdsPurchase = \(\) => \{.*?\n\s*\};',re.S)
if not gpat.search(game_new): stop('Could not safely locate remove-ads DEV handler')
game_new=gpat.sub('\n'+game_replacement,game_new,count=1)

try:
    LEDGER.write_text(ledger,encoding='utf-8')
    KEYSHOP.write_text(keyshop_new,encoding='utf-8')
    GAME.write_text(game_new,encoding='utf-8')
    k=KEYSHOP.read_text(encoding='utf-8'); g=GAME.read_text(encoding='utf-8')
    if 'testPurchase(' in k or 'DEV purchase simulation' in k: raise RuntimeError('DEV Key Shop purchase path still present')
    if 'if (!import.meta.env.DEV || adsRemoved) return;' in g: raise RuntimeError('DEV remove-ads instant path still present')
    if 'PLAY_PRODUCT_IDS.blossom' not in k: raise RuntimeError('Blossom purchase wiring missing')
    if 'PLAY_PRODUCT_IDS.removeAds' not in g: raise RuntimeError('Remove Ads purchase wiring missing')
    KEYSHOP.write_text(k.replace('export default function KeyShop({ onBack }: Props) {','export default function KeyShop({ onBack }: Props) { // WBC_REAL_PLAY_PURCHASES_V2',1),encoding='utf-8')
    GAME.write_text(g.replace('export default function GameScreen({ onReturnToLibrary }: Props) {','export default function GameScreen({ onReturnToLibrary }: Props) { // WBC_REAL_PLAY_PURCHASES_V2',1),encoding='utf-8')
except Exception as exc:
    for src in (KEYSHOP,GAME,ENT):
        b=backup/src.relative_to(ROOT)
        if b.exists(): shutil.copy2(b,src)
    if LEDGER.exists(): LEDGER.unlink()
    raise SystemExit('FAILED - previous files restored: '+str(exc))

rollback=ROOT/'WBC_ROLLBACK_REAL_PLAY_PURCHASES_V2.py'
rollback.write_text(
    "from pathlib import Path\nimport shutil\nROOT=Path('/workspaces/Wood-block-chills-v2')\n"
    + "BACKUP=Path("+repr(str(backup))+")\n"
    + "FILES=[ROOT/'src/components/KeyShop.tsx',ROOT/'src/components/game/GameScreen.tsx',ROOT/'src/lib/entitlements.ts']\n"
    + "for f in FILES:\n    b=BACKUP/f.relative_to(ROOT)\n    if not b.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(b))\n    shutil.copy2(b,f)\n"
    + "ledger=ROOT/'src/lib/purchaseLedger.ts'\nif ledger.exists(): ledger.unlink()\nprint('OK - real Play purchase wiring V2 rolled back')\n",
    encoding='utf-8')

print('OK - real Google Play purchase wiring V2 installed')
print('OK - Key Shop DEV instant purchases removed')
print('OK - NO ADS DEV instant entitlement removed')
print('OK - purchases now wait for Google Play PURCHASED state')
print('Backup:',backup)
print('ROLLBACK COMMAND: python WBC_ROLLBACK_REAL_PLAY_PURCHASES_V2.py')
