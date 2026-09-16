from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_BUILD_FIX_7_ERRORS_V1_BACKUP_20260915_121535')
FILES=[
  ROOT/"src/components/game/woodblock/WoodBlockGame.tsx",
  ROOT/"src/components/story/StoryGameFlow.tsx",
  ROOT/"src/vite-env.d.ts",
]
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if b.exists():
        f.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(b,f)
    elif f.name=="vite-env.d.ts" and f.exists():
        f.unlink()
old=ROOT/"src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx"
bak=ROOT/"src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx.bak"
saved=BACKUP/"src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx"
if saved.exists():
    if bak.exists(): bak.unlink()
    shutil.copy2(saved,old)
print("OK - build-fix patch rolled back")
