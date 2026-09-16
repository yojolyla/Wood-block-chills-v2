from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1_BACKUP_20260915_115530')
TARGET=ROOT/'src/App.css'
SOURCE=BACKUP/'src/App.css'
if not SOURCE.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(SOURCE))
shutil.copy2(SOURCE,TARGET)
print('OK - 70% ornate sakura button scaling rolled back')
