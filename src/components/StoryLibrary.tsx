import { useMemo, useState } from "react";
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

  const totalUsableKeys = blossomKeys + lunaCredits; // WBC_STORY_LIBRARY_WALLET_COUNT_V1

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

        <div
          className="story-library-wallet-count"
          aria-label={`${totalUsableKeys} usable story keys`}
        >
          {totalUsableKeys}
        </div>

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
