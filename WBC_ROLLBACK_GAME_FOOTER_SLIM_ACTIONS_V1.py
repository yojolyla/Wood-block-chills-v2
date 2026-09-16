from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_GAME_FOOTER_SLIM_ACTIONS_V1_BACKUP_20260915_112644')
FILES=[ROOT/"src/components/game/GameScreen.tsx",ROOT/"src/App.css"]
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))
    shutil.copy2(b,f)
print("OK - slim game footer buttons rolled back")
