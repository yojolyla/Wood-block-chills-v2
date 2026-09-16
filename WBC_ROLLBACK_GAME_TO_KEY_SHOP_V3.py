from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_GAME_TO_KEY_SHOP_V3_BACKUP_20260915_101359.tsx')
TARGET=ROOT/"src/components/game/GameScreen.tsx"
if not BACKUP.exists(): raise SystemExit("ROLLBACK STOP - missing backup")
shutil.copy2(BACKUP,TARGET)
print("OK - GameScreen Key Shop entry rolled back")
