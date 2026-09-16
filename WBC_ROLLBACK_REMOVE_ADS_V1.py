from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_REMOVE_ADS_V1_BACKUP_20260915_104616')
FILES=[ROOT/"src/components/KeyShop.tsx",ROOT/"src/components/game/GameScreen.tsx",ROOT/"src/App.css"]
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))
    shutil.copy2(b,f)
(ROOT/"src/lib/entitlements.ts").unlink(missing_ok=True)
print("OK - Remove Ads V1 rolled back")
