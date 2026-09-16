from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_FIX_GAME_BILLING_IMPORTS_V1_BACKUP_20260915_131439')
SRC=BACKUP/'src/components/game/GameScreen.tsx'
DST=ROOT/'src/components/game/GameScreen.tsx'
if not SRC.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(SRC))
shutil.copy2(SRC,DST)
print('OK - billing import fix rolled back')
