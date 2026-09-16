from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_GAME_CENTER_SLIM_FRAMES_V1_BACKUP_20260915_114203')
FILES=[ROOT/'src/components/game/GameScreen.tsx',ROOT/'src/components/KeyShop.tsx',ROOT/'src/App.css']
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit('ROLLBACK STOP - missing backup: ' + str(b))
    shutil.copy2(b,f)
print('OK - centered slim framed buttons patch rolled back')
