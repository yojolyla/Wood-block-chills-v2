from pathlib import Path
import shutil
import subprocess
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")

APP = ROOT / "src/App.tsx"
KEYSHOP = ROOT / "src/components/KeyShop.tsx"
LIBRARY = ROOT / "src/components/StoryLibrary.tsx"
OLD_GAME = ROOT / "src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx"
WOOD = ROOT / "src/components/game/woodblock/WoodBlockGame.tsx"
FLOW = ROOT / "src/components/story/StoryGameFlow.tsx"
VITE_ENV = ROOT / "src/vite-env.d.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (APP, KEYSHOP, LIBRARY, WOOD, FLOW):
    if not p.exists():
        stop("Missing required file: " + str(p))

wood = WOOD.read_text(encoding="utf-8")
flow = FLOW.read_text(encoding="utf-8")

# Verify the exact error-causing structures from the user's build output.
if "const [bursts, setBursts] = useState<Burst[]>([]);" not in wood:
    stop("WoodBlockGame.tsx no longer matches the verified 'bursts' error state")

if 'import { ReactNode, useEffect, useMemo, useState } from "react";' not in flow:
    stop("StoryGameFlow.tsx no longer matches the verified ReactNode import state")

# Verify the asset imports that triggered TS2307.
for p, token in [
    (APP, './assets/Loggin_clip.MOV'),
    (KEYSHOP, '../assets/Key_shop.PNG'),
    (LIBRARY, '../assets/Story_library.PNG'),
]:
    if token not in p.read_text(encoding="utf-8"):
        stop("Expected asset import not found in " + str(p.relative_to(ROOT)) + ": " + token)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_BUILD_FIX_7_ERRORS_V1_BACKUP_{stamp}"

targets = [WOOD, FLOW]
if VITE_ENV.exists():
    targets.append(VITE_ENV)
if OLD_GAME.exists():
    targets.append(OLD_GAME)

for src in targets:
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

old_game_moved_to = None

try:
    # 1) Prevent the old timestamped backup TSX from being compiled,
    # while preserving it beside the original with a non-TS extension.
    if OLD_GAME.exists():
        old_game_moved_to = OLD_GAME.with_suffix(OLD_GAME.suffix + ".bak")
        if old_game_moved_to.exists():
            stop("Backup destination already exists: " + str(old_game_moved_to))
        OLD_GAME.rename(old_game_moved_to)

    # 2) Keep the setter, remove the unused state value.
    wood_new = wood.replace(
        "const [bursts, setBursts] = useState<Burst[]>([]);",
        "const [, setBursts] = useState<Burst[]>([]);",
        1,
    )
    WOOD.write_text(wood_new, encoding="utf-8")

    # 3) Make ReactNode a type-only import.
    flow_new = flow.replace(
        'import { ReactNode, useEffect, useMemo, useState } from "react";',
        'import { useEffect, useMemo, useState } from "react";\nimport type { ReactNode } from "react";',
        1,
    )
    FLOW.write_text(flow_new, encoding="utf-8")

    # 4) Ensure Vite asset typing exists, including the uppercase extensions used by this project.
    existing = VITE_ENV.read_text(encoding="utf-8") if VITE_ENV.exists() else ""
    additions = []
    if '/// <reference types="vite/client" />' not in existing:
        additions.append('/// <reference types="vite/client" />')
    if 'declare module "*.PNG"' not in existing:
        additions.append('declare module "*.PNG" {\n  const src: string;\n  export default src;\n}')
    if 'declare module "*.MOV"' not in existing:
        additions.append('declare module "*.MOV" {\n  const src: string;\n  export default src;\n}')

    if additions:
        content = existing.rstrip()
        if content:
            content += "\n\n"
        content += "\n\n".join(additions) + "\n"
        VITE_ENV.write_text(content, encoding="utf-8")

    # 5) Verify the actual project build. Roll back automatically on failure.
    proc = subprocess.run(
        ["npm", "run", "build"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "npm run build still failed.\n\nSTDOUT:\n"
            + proc.stdout[-5000:]
            + "\n\nSTDERR:\n"
            + proc.stderr[-5000:]
        )

except Exception as exc:
    # Restore edited files.
    for src in [WOOD, FLOW, VITE_ENV]:
        b = backup / src.relative_to(ROOT)
        if b.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(b, src)
        elif src == VITE_ENV and src.exists():
            src.unlink()

    # Restore old GameScreen backup filename if it was moved.
    if old_game_moved_to and old_game_moved_to.exists():
        if OLD_GAME.exists():
            OLD_GAME.unlink()
        old_game_moved_to.rename(OLD_GAME)

    raise SystemExit("FAILED - previous project state restored.\n" + str(exc))

rollback = ROOT / "WBC_ROLLBACK_BUILD_FIX_7_ERRORS_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'FILES=[\n'
    + '  ROOT/"src/components/game/woodblock/WoodBlockGame.tsx",\n'
    + '  ROOT/"src/components/story/StoryGameFlow.tsx",\n'
    + '  ROOT/"src/vite-env.d.ts",\n'
    + ']\n'
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + '    if b.exists():\n'
    + '        f.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(b,f)\n'
    + '    elif f.name=="vite-env.d.ts" and f.exists():\n'
    + '        f.unlink()\n'
    + 'old=ROOT/"src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx"\n'
    + 'bak=ROOT/"src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx.bak"\n'
    + 'saved=BACKUP/"src/components/game/GameScreen.before_test_all_clear_20260911_123629.tsx"\n'
    + 'if saved.exists():\n'
    + '    if bak.exists(): bak.unlink()\n'
    + '    shutil.copy2(saved,old)\n'
    + 'print("OK - build-fix patch rolled back")\n',
    encoding="utf-8",
)

print("OK - all 7 reported TypeScript build errors fixed")
print("OK - npm run build passed")
print("OK - old GameScreen backup preserved as .tsx.bak so TypeScript ignores it")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_BUILD_FIX_7_ERRORS_V1.py")
