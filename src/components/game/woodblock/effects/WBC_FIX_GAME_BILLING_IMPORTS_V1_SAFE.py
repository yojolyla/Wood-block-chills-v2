from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path('/workspaces/Wood-block-chills-v2')
GAME = ROOT / 'src/components/game/GameScreen.tsx'

def stop(msg: str):
    raise SystemExit('STOP - ' + msg + '\\nNo file was changed.')

if not GAME.exists():
    stop('GameScreen.tsx is missing')

text = GAME.read_text(encoding='utf-8')

required = [
    'import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";',
    'export default function GameScreen({ onReturnToLibrary }: Props) { // WBC_REAL_PLAY_PURCHASES_V2',
    'if (!isGooglePlayBillingAvailable()) return;',
    'await queryGooglePlayProducts();',
    'restoreGooglePlayPurchases();',
    'onGooglePlayPurchaseUpdated',
    'finishGooglePlayPurchase',
    'launchGooglePlayPurchase',
    'hasProcessedPurchaseToken',
    'markPurchaseTokenProcessed',
]
for token in required:
    if token not in text:
        stop('GameScreen.tsx differs from the verified state: ' + token)

if 'from "../../lib/googlePlayBilling";' in text:
    stop('Google Play Billing import already exists')
if 'from "../../lib/purchaseLedger";' in text:
    stop('purchaseLedger import already exists')
if 'WBC_FIX_GAME_BILLING_IMPORTS_V1' in text:
    stop('Billing import fix V1 already appears installed')

old_import = 'import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";'
new_imports = 'import { hasRemoveAdsEntitlement, setRemoveAdsEntitlement, subscribeEntitlementsChanged } from "../../lib/entitlements";\nimport {\n  PLAY_PRODUCT_IDS,\n  finishGooglePlayPurchase,\n  isGooglePlayBillingAvailable,\n  launchGooglePlayPurchase,\n  onGooglePlayPurchaseUpdated,\n  queryGooglePlayProducts,\n  restoreGooglePlayPurchases,\n} from "../../lib/googlePlayBilling";\nimport {\n  hasProcessedPurchaseToken,\n  markPurchaseTokenProcessed,\n} from "../../lib/purchaseLedger"; // WBC_FIX_GAME_BILLING_IMPORTS_V1'

if text.count(old_import) != 1:
    stop('Expected exactly one entitlements import line')

stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup = ROOT / f'WBC_FIX_GAME_BILLING_IMPORTS_V1_BACKUP_{stamp}'
dst = backup / GAME.relative_to(ROOT)
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(GAME, dst)

try:
    updated = text.replace(old_import, new_imports, 1)
    GAME.write_text(updated, encoding='utf-8')

    check = GAME.read_text(encoding='utf-8')
    for token in [
        'PLAY_PRODUCT_IDS',
        'finishGooglePlayPurchase',
        'isGooglePlayBillingAvailable',
        'launchGooglePlayPurchase',
        'onGooglePlayPurchaseUpdated',
        'queryGooglePlayProducts',
        'restoreGooglePlayPurchases',
        'hasProcessedPurchaseToken',
        'markPurchaseTokenProcessed',
        'WBC_FIX_GAME_BILLING_IMPORTS_V1',
    ]:
        if token not in check:
            raise RuntimeError('Post-write verification failed: ' + token)

except Exception as exc:
    shutil.copy2(dst, GAME)
    raise SystemExit('FAILED - previous GameScreen.tsx restored: ' + str(exc))

rollback = ROOT / 'WBC_ROLLBACK_FIX_GAME_BILLING_IMPORTS_V1.py'
rollback.write_text(
    'from pathlib import Path\n'
    'import shutil\n'
    "ROOT=Path('/workspaces/Wood-block-chills-v2')\n"
    + 'BACKUP=Path(' + repr(str(backup)) + ')\n'
    + "SRC=BACKUP/'src/components/game/GameScreen.tsx'\n"
    + "DST=ROOT/'src/components/game/GameScreen.tsx'\n"
    + "if not SRC.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(SRC))\n"
    + 'shutil.copy2(SRC,DST)\n'
    + "print('OK - billing import fix rolled back')\n",
    encoding='utf-8',
)

print('OK - missing Google Play Billing imports added to GameScreen.tsx')
print('OK - purchaseLedger imports added')
print('Backup:', backup)
print('ROLLBACK COMMAND: python WBC_ROLLBACK_FIX_GAME_BILLING_IMPORTS_V1.py')
