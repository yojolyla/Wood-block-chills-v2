from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
TARGET = ROOT / "src/components/game/GameScreen.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not TARGET.exists():
    stop("missing src/components/game/GameScreen.tsx")

text = TARGET.read_text(encoding="utf-8")

expected = '''import StoryGameFlow from "../story/StoryGameFlow";
import WoodBlockGame from "./woodblock/WoodBlockGame";

type Props = {
  onReturnToLibrary: () => void;
};

export default function GameScreen({ onReturnToLibrary }: Props){
  return (
    <StoryGameFlow onEndingExplore={onReturnToLibrary}>
      {({ onAllClear, gameVisible, storyThumbnailChapterId, onStoryThumbnailClick }) => (
        <>
          {import.meta.env.DEV && (
            <button onClick={onAllClear}>
              TEST ALL CLEAR
            </button>
          )}

        <div
          style={{
            opacity: gameVisible ? 1 : 0,
            transition: "opacity 720ms cubic-bezier(.22,.61,.36,1)",
            pointerEvents: gameVisible ? "auto" : "none",
          }}
        >
          <WoodBlockGame
            onAllClear={onAllClear}
            storyThumbnailChapterId={storyThumbnailChapterId}
            onStoryThumbnailClick={onStoryThumbnailClick}
            onResetToLibrary={onReturnToLibrary}
          />
        </div>
        </>
      )}
    </StoryGameFlow>
  );
}
'''

if text != expected:
    stop("GameScreen.tsx differs from the exact version you supplied")

new_text = '''import { useState } from "react";
import KeyShop from "../KeyShop";
import StoryGameFlow from "../story/StoryGameFlow";
import WoodBlockGame from "./woodblock/WoodBlockGame";

type Props = {
  onReturnToLibrary: () => void;
};

export default function GameScreen({ onReturnToLibrary }: Props){
  const [shopOpen, setShopOpen] = useState(false);

  return (
    <StoryGameFlow onEndingExplore={onReturnToLibrary}>
      {({ onAllClear, gameVisible, storyThumbnailChapterId, onStoryThumbnailClick }) => (
        <>
          {import.meta.env.DEV && (
            <button onClick={onAllClear}>
              TEST ALL CLEAR
            </button>
          )}

          {gameVisible && !shopOpen && (
            <button
              type="button"
              aria-label="Open Key Shop"
              onClick={() => setShopOpen(true)}
              style={{
                position: "fixed",
                right: 14,
                bottom: 14,
                zIndex: 12500,
                padding: "10px 15px",
                border: "1px solid rgba(220, 178, 111, .72)",
                borderRadius: 999,
                background: "rgba(35, 18, 12, .9)",
                color: "#f3dfb8",
                fontFamily: 'Georgia, "Times New Roman", serif',
                fontWeight: 700,
                letterSpacing: ".04em",
                boxShadow: "0 8px 24px rgba(0,0,0,.35)",
                cursor: "pointer",
              }}
            >
              KEY SHOP
            </button>
          )}

          <div
            style={{
              opacity: gameVisible ? 1 : 0,
              transition: "opacity 720ms cubic-bezier(.22,.61,.36,1)",
              pointerEvents: gameVisible && !shopOpen ? "auto" : "none",
            }}
          >
            <WoodBlockGame
              onAllClear={onAllClear}
              storyThumbnailChapterId={storyThumbnailChapterId}
              onStoryThumbnailClick={onStoryThumbnailClick}
              onResetToLibrary={onReturnToLibrary}
            />
          </div>

          {shopOpen && (
            <div style={{ position: "fixed", inset: 0, zIndex: 14000 }}>
              <KeyShop onBack={() => setShopOpen(false)} />
            </div>
          )}
        </>
      )}
    </StoryGameFlow>
  );
}
'''

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_GAME_TO_KEY_SHOP_V1_BACKUP_{stamp}.tsx"
shutil.copy2(TARGET, backup)

try:
    TARGET.write_text(new_text, encoding="utf-8")
    check = TARGET.read_text(encoding="utf-8")
    for token in [
        'import { useState } from "react";',
        'import KeyShop from "../KeyShop";',
        'const [shopOpen, setShopOpen] = useState(false);',
        'KEY SHOP',
        '<KeyShop onBack={() => setShopOpen(false)} />',
        'pointerEvents: gameVisible && !shopOpen ? "auto" : "none"',
    ]:
        if token not in check:
            raise RuntimeError("post-write verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, TARGET)
    raise SystemExit("FAILED - GameScreen.tsx restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_GAME_TO_KEY_SHOP_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'TARGET=ROOT/"src/components/game/GameScreen.tsx"\n'
    + 'if not BACKUP.exists(): raise SystemExit("ROLLBACK STOP - missing backup")\n'
    + 'shutil.copy2(BACKUP,TARGET)\n'
    + 'print("OK - GameScreen Key Shop entry rolled back")\n',
    encoding="utf-8",
)

print("OK - KEY SHOP button added to game screen")
print("OK - opening shop keeps WoodBlockGame mounted")
print("OK - game input is disabled while shop is open")
print("OK - KeyShop back button returns to the exact same game state")
print("OK - production and development both show the KEY SHOP button")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_GAME_TO_KEY_SHOP_V1.py")
