from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_REAL_PLAY_PURCHASES_V2_BACKUP_20260915_131011')
FILES=[ROOT/'src/components/KeyShop.tsx',ROOT/'src/components/game/GameScreen.tsx',ROOT/'src/lib/entitlements.ts']
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(b))
    shutil.copy2(b,f)
ledger=ROOT/'src/lib/purchaseLedger.ts'
if ledger.exists(): ledger.unlink()
print('OK - real Play purchase wiring V2 rolled back')
