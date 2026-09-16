from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
APP = ROOT / "src/App.tsx"
LIB = ROOT / "src/components/StoryLibrary.tsx"
SHOP = ROOT / "src/components/KeyShop.tsx"
CSS = ROOT / "src/App.css"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (APP, LIB, SHOP, CSS):
    if not p.exists():
        stop("missing " + str(p.relative_to(ROOT)))

app = APP.read_text(encoding="utf-8")
lib = LIB.read_text(encoding="utf-8")
shop = SHOP.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")

required_shop = [
    'const BLOSSOM_KEY = "wbc-wallet-blossom-keys";',
    'const LUNA_KEY = "wbc-wallet-luna-keys";',
    'const FRAGMENT_KEY = "wbc-wallet-fragments";',
    'if (kind === "blossom") setBlossomKeys((v) => v + 1);',
    'if (kind === "luna") setLunaKeys((v) => v + 1);',
    'if (kind === "fragments") setFragments((v) => v + 3);',
    '<div className="key-shop-count key-shop-count-progress">{fragments} / 5</div>',
]
for token in required_shop:
    if token not in shop:
        stop("KeyShop.tsx differs from verified state: " + token)

required_lib = [
    'export default function StoryLibrary({ onPick, onOpenShop }: Props)',
    'const [showLockedMessage, setShowLockedMessage] = useState(false);',
    'const handleLockedStory = () => {',
    'onClick={handleLockedStory}',
    'You need to obtain a key',
]
for token in required_lib:
    if token not in lib:
        stop("StoryLibrary.tsx differs from verified state: " + token)

required_app = [
    'if (screen === "library") {',
    'if (story !== "pipa") {',
    'startPipaBgm();',
    'setSelectedStory(story);',
    'setScreen("story");',
]
for token in required_app:
    if token not in app:
        stop("App.tsx differs from verified state: " + token)

if "WBC_KEY_ECONOMY_V2" in shop or "WBC_KEY_ECONOMY_V2" in lib or "WBC_KEY_ECONOMY_V2" in app:
    stop("Key economy V2 appears already installed")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_KEY_ECONOMY_V2_BACKUP_{stamp}"
for src in (APP, LIB, SHOP, CSS):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

new_shop = shop
new_shop = new_shop.replace(
    'if (kind === "luna") setLunaKeys((v) => v + 1);',
    'if (kind === "luna") setLunaKeys((v) => v + 3); // WBC_KEY_ECONOMY_V2: 1 Luna purchase = 3 unlock credits',
    1,
)

purchase_anchor = '''  const testPurchase = (kind: "blossom" | "luna" | "fragments") => {
    if (!import.meta.env.DEV) return;
    if (kind === "blossom") setBlossomKeys((v) => v + 1);
    if (kind === "luna") setLunaKeys((v) => v + 3); // WBC_KEY_ECONOMY_V2: 1 Luna purchase = 3 unlock credits
    if (kind === "fragments") setFragments((v) => v + 3);
  };
'''
if purchase_anchor not in new_shop:
    stop("Could not locate patched KeyShop purchase function")

new_shop = new_shop.replace(
    purchase_anchor,
    purchase_anchor + '''
  const forgeBlossomKey = () => {
    if (fragments < 5) return;
    setFragments((v) => v - 5);
    setBlossomKeys((v) => v + 1);
  };
''',
    1,
)

progress_anchor = '        <div className="key-shop-count key-shop-count-progress">{fragments} / 5</div>\n'
if progress_anchor not in new_shop:
    stop("Could not locate fragment progress display")

new_shop = new_shop.replace(
    progress_anchor,
    progress_anchor + '''
        <button
          type="button"
          className="key-shop-forge-button"
          disabled={fragments < 5}
          onClick={forgeBlossomKey}
        >
          {fragments >= 5 ? "FORGE BLOSSOM KEY" : `${5 - fragments} MORE TO FORGE`}
        </button>
''',
    1,
)

new_lib = r'''import { useMemo, useState } from "react";
import storyLibraryImage from "../assets/Story_library.PNG";

type StoryId = "pipa" | "samurai" | "dream";
type LockedStoryId = Exclude<StoryId, "pipa">;

type Props = {
  onPick: (story: StoryId) => void;
  onOpenShop: () => void;
};

const BLOSSOM_KEY = "wbc-wallet-blossom-keys";
const LUNA_KEY = "wbc-wallet-luna-keys";
const UNLOCKED_KEY = "wbc-unlocked-stories";

function readCount(key: string) {
  const n = Number(localStorage.getItem(key));
  return Number.isFinite(n) && n >= 0 ? Math.floor(n) : 0;
}

function readUnlocked(): LockedStoryId[] {
  try {
    const raw = JSON.parse(localStorage.getItem(UNLOCKED_KEY) || "[]");
    if (!Array.isArray(raw)) return [];
    return raw.filter((v): v is LockedStoryId => v === "samurai" || v === "dream");
  } catch {
    return [];
  }
}

export default function StoryLibrary({ onPick, onOpenShop }: Props) { // WBC_KEY_ECONOMY_V2
  const [selectedLockedStory, setSelectedLockedStory] = useState<LockedStoryId | null>(null);
  const [blossomKeys, setBlossomKeys] = useState(() => readCount(BLOSSOM_KEY));
  const [lunaCredits, setLunaCredits] = useState(() => readCount(LUNA_KEY));
  const [unlockedStories, setUnlockedStories] = useState<LockedStoryId[]>(() => readUnlocked());

  const unlockedSet = useMemo(() => new Set(unlockedStories), [unlockedStories]);

  const persistWallet = (nextBlossom: number, nextLuna: number) => {
    localStorage.setItem(BLOSSOM_KEY, String(nextBlossom));
    localStorage.setItem(LUNA_KEY, String(nextLuna));
  };

  const persistUnlocked = (next: LockedStoryId[]) => {
    localStorage.setItem(UNLOCKED_KEY, JSON.stringify(next));
  };

  const openLockedStory = (story: LockedStoryId) => {
    if (unlockedSet.has(story)) {
      onPick(story);
      return;
    }
    setBlossomKeys(readCount(BLOSSOM_KEY));
    setLunaCredits(readCount(LUNA_KEY));
    setSelectedLockedStory(story);
  };

  const unlockWithBlossom = () => {
    if (!selectedLockedStory || blossomKeys < 1) return;
    const nextBlossom = blossomKeys - 1;
    const nextUnlocked = Array.from(new Set([...unlockedStories, selectedLockedStory]));
    setBlossomKeys(nextBlossom);
    setUnlockedStories(nextUnlocked);
    persistWallet(nextBlossom, lunaCredits);
    persistUnlocked(nextUnlocked);
    setSelectedLockedStory(null);
  };

  const unlockWithLuna = () => {
    if (!selectedLockedStory || lunaCredits < 1) return;
    const nextLuna = lunaCredits - 1;
    const nextUnlocked = Array.from(new Set([...unlockedStories, selectedLockedStory]));
    setLunaCredits(nextLuna);
    setUnlockedStories(nextUnlocked);
    persistWallet(blossomKeys, nextLuna);
    persistUnlocked(nextUnlocked);
    setSelectedLockedStory(null);
  };

  const selectedTitle =
    selectedLockedStory === "samurai"
      ? "The Lonely Samurai"
      : selectedLockedStory === "dream"
        ? "The Boy Who Walks in Dreams"
        : "";

  return (
    <div className="story-library-image-screen">
      <div className="story-library-image-wrap">
        <img
          src={storyLibraryImage}
          alt="Story Library"
          className="story-library-image"
          draggable={false}
        />

        <button
          type="button"
          className="story-library-shop-hotspot"
          aria-label="Open Key Shop"
          onClick={onOpenShop}
        />

        <button
          className="story-hotspot story-hotspot-pipa"
          aria-label="The Girl with the Pipa"
          onClick={() => onPick("pipa")}
        />

        <button
          className="story-hotspot story-hotspot-samurai"
          aria-label={unlockedSet.has("samurai") ? "The Lonely Samurai" : "The Lonely Samurai - locked"}
          onClick={() => openLockedStory("samurai")}
        />

        <button
          className="story-hotspot story-hotspot-dream"
          aria-label={unlockedSet.has("dream") ? "The Boy Who Walks in Dreams" : "The Boy Who Walks in Dreams - locked"}
          onClick={() => openLockedStory("dream")}
        />

        {unlockedSet.has("samurai") && (
          <div className="story-unlocked-badge story-unlocked-badge-samurai">UNLOCKED</div>
        )}
        {unlockedSet.has("dream") && (
          <div className="story-unlocked-badge story-unlocked-badge-dream">UNLOCKED</div>
        )}

        {selectedLockedStory && (
          <div className="story-unlock-overlay" role="presentation">
            <div className="story-unlock-box" role="dialog" aria-modal="true">
              <div className="story-unlock-ornament">*</div>
              <div className="story-unlock-title">{selectedTitle}</div>

              {(blossomKeys > 0 || lunaCredits > 0) ? (
                <>
                  <div className="story-unlock-message">Choose a key to unlock this story forever.</div>

                  <div className="story-unlock-actions">
                    <button
                      type="button"
                      className="story-unlock-action"
                      disabled={blossomKeys < 1}
                      onClick={unlockWithBlossom}
                    >
                      Blossom Key · {blossomKeys}
                    </button>

                    <button
                      type="button"
                      className="story-unlock-action"
                      disabled={lunaCredits < 1}
                      onClick={unlockWithLuna}
                    >
                      Luna Credits · {lunaCredits}
                    </button>
                  </div>
                </>
              ) : (
                <>
                  <div className="story-unlock-message">
                    You need to obtain a key
                    <br />
                    to unlock this story.
                  </div>
                  <button
                    type="button"
                    className="story-unlock-action story-unlock-shop"
                    onClick={() => {
                      setSelectedLockedStory(null);
                      onOpenShop();
                    }}
                  >
                    VISIT KEY SHOP
                  </button>
                </>
              )}

              <button
                type="button"
                className="story-unlock-cancel"
                onClick={() => setSelectedLockedStory(null)}
              >
                NOT YET
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
'''

new_app = app
old_pick = '''        onPick={(story) => {
          if (story !== "pipa") {
            return;
          }

          startPipaBgm();
          setSelectedStory(story);
          setScreen("story");
        }}'''
new_pick = '''        onPick={(story) => {
          // WBC_KEY_ECONOMY_V2: unlocked future stories may now enter the story route.
          if (story === "pipa") {
            startPipaBgm();
          }
          setSelectedStory(story);
          setScreen("story");
        }}'''
if old_pick not in new_app:
    stop("Could not locate App.tsx StoryLibrary onPick block")
new_app = new_app.replace(old_pick, new_pick, 1)

css_add = r'''

/* ===== WBC_KEY_ECONOMY_V2 ===== */
.key-shop-forge-button {
  position: absolute;
  right: 7.5%;
  top: 86.1%;
  z-index: 7;
  min-width: 26%;
  padding: 8px 12px;
  border: 1px solid rgba(219, 177, 108, .68);
  border-radius: 999px;
  background: rgba(35, 18, 12, .82);
  color: #f3dfb8;
  font: 700 clamp(10px, 1.8vw, 15px)/1.1 Georgia, "Times New Roman", serif;
  letter-spacing: .04em;
  cursor: pointer;
}

.key-shop-forge-button:disabled {
  opacity: .45;
  cursor: default;
}

.story-unlock-overlay {
  position: absolute;
  inset: 0;
  z-index: 40;
  display: grid;
  place-items: center;
  padding: 7%;
  background: rgba(8, 5, 3, .67);
  backdrop-filter: blur(2px);
}

.story-unlock-box {
  width: min(86%, 520px);
  padding: 26px 22px 20px;
  border: 1px solid rgba(218, 176, 105, .72);
  border-radius: 20px;
  background: linear-gradient(rgba(43,25,17,.96), rgba(24,13,10,.97)), #21130d;
  box-shadow: 0 18px 60px rgba(0,0,0,.55), inset 0 0 0 3px rgba(130,83,45,.18);
  color: #f1dfbc;
  text-align: center;
  font-family: Georgia, "Times New Roman", serif;
}

.story-unlock-ornament {
  margin-bottom: 7px;
  color: #d9ae69;
  font-size: 24px;
}

.story-unlock-title {
  margin-bottom: 13px;
  font-size: clamp(20px, 4vw, 30px);
  font-weight: 700;
}

.story-unlock-message {
  margin: 0 auto 18px;
  max-width: 360px;
  color: #d8c4a1;
  font-size: clamp(14px, 2.5vw, 18px);
  line-height: 1.45;
}

.story-unlock-actions {
  display: grid;
  gap: 10px;
}

.story-unlock-action,
.story-unlock-cancel {
  width: 100%;
  border-radius: 999px;
  font-family: Georgia, "Times New Roman", serif;
  cursor: pointer;
}

.story-unlock-action {
  padding: 12px 16px;
  border: 1px solid rgba(231,191,122,.7);
  background: linear-gradient(#744b2d, #3c2418);
  color: #fff0cd;
  font-size: 15px;
  font-weight: 700;
}

.story-unlock-action:disabled {
  opacity: .35;
  cursor: default;
}

.story-unlock-cancel {
  margin-top: 11px;
  padding: 9px 14px;
  border: 0;
  background: transparent;
  color: #bda987;
  font-size: 13px;
}

.story-unlocked-badge {
  position: absolute;
  z-index: 9;
  right: 8%;
  padding: 5px 10px;
  border: 1px solid rgba(230,194,128,.7);
  border-radius: 999px;
  background: rgba(34,18,11,.82);
  color: #f1d59f;
  font: 700 clamp(9px, 1.6vw, 13px)/1 Georgia, "Times New Roman", serif;
  letter-spacing: .08em;
  pointer-events: none;
}

.story-unlocked-badge-samurai { top: 58.0%; }
.story-unlocked-badge-dream { top: 83.5%; }
'''

try:
    SHOP.write_text(new_shop, encoding="utf-8")
    LIB.write_text(new_lib, encoding="utf-8")
    APP.write_text(new_app, encoding="utf-8")
    CSS.write_text(css + css_add, encoding="utf-8")

    if "forgeBlossomKey" not in SHOP.read_text(encoding="utf-8"):
        raise RuntimeError("KeyShop forge verification failed")
    if 'setLunaKeys((v) => v + 3)' not in SHOP.read_text(encoding="utf-8"):
        raise RuntimeError("Luna +3 verification failed")
    if "wbc-unlocked-stories" not in LIB.read_text(encoding="utf-8"):
        raise RuntimeError("Story unlock persistence verification failed")
    if 'if (story === "pipa")' not in APP.read_text(encoding="utf-8"):
        raise RuntimeError("App story routing verification failed")
    if "WBC_KEY_ECONOMY_V2" not in CSS.read_text(encoding="utf-8"):
        raise RuntimeError("CSS verification failed")
except Exception as exc:
    for src in (APP, LIB, SHOP, CSS):
        b = backup / src.relative_to(ROOT)
        if b.exists():
            shutil.copy2(b, src)
    raise SystemExit("FAILED - previous project restored: " + str(exc))

print("OK - Key Economy V2 installed")
print("OK - Fragment bundle remains +3")
print("OK - 5 fragments can Forge 1 Blossom Key")
print("OK - 1 Luna purchase now grants 3 story-unlock credits")
print("OK - Samurai / Dream can be permanently unlocked")
print("OK - Unlock consumes 1 Blossom or 1 Luna credit")
print("OK - No-key state offers Visit Key Shop")
print("NOTE - Samurai/Dream story content is not implemented yet; after unlocking they enter the existing placeholder route.")
print("Backup:", backup)
