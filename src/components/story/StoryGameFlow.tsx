import { useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import StoryChoiceScreen from "./StoryChoiceScreen";
import FragmentRewardOverlay from "./FragmentRewardOverlay";
import StoryIllustrationScreen from "./StoryIllustrationScreen";
import {
  getSavedReplayChapterId,
  saveReplayChapterId,
  StoryReplayScreen,
} from "./StoryReplayManager";
import {
  FIRST_POST_CLEAR_CHAPTER,
  STORY_CHAPTERS,
  type StoryChoice,
} from "./storyData";

type Props = {
  onEndingExplore: () => void;
  children: (controls: {
    onAllClear: () => void;
    storyOpen: boolean;
    gameVisible: boolean;
    storyThumbnailChapterId: number;
    onStoryThumbnailClick: () => void;
  }) => ReactNode;
};

type Stage = "hidden" | "choice" | "illustration" | "replay";

const STORY_FADE_MS = 720;
const STORY_IN_MS = 420;
const STORAGE_KEY = "wbc-story-next-chapter";
const FRAGMENT_KEY = "wbc-wallet-fragments";
const FRAGMENT_REWARD_KEY = "wbc-fragment-rewards-single-v1"; // WBC_FRAGMENT_REWARD_SINGLE_V1

type FragmentRewardId = "chapter-4" | "chapter-8" | "first-ending";

function readFragmentRewards(): FragmentRewardId[] {
  try {
    const raw = JSON.parse(localStorage.getItem(FRAGMENT_REWARD_KEY) || "[]");
    return Array.isArray(raw)
      ? raw.filter((v): v is FragmentRewardId =>
          v === "chapter-4" || v === "chapter-8" || v === "first-ending"
        )
      : [];
  } catch {
    return [];
  }
}

function readFragments() {
  const raw = Number(localStorage.getItem(FRAGMENT_KEY));
  return Number.isFinite(raw) && raw >= 0 ? Math.floor(raw) : 0;
}

export default function StoryGameFlow({ children, onEndingExplore }: Props) {
  const [storyOpen, setStoryOpen] = useState(false);
  const [gameVisible, setGameVisible] = useState(true);
  const [storyVisible, setStoryVisible] = useState(false);
  const [chapterId, setChapterId] = useState(FIRST_POST_CLEAR_CHAPTER);
  const [stage, setStage] = useState<Stage>("hidden");
  const [storyThumbnailChapterId, setStoryThumbnailChapterId] = useState(getSavedReplayChapterId);
  const [replayChapterId, setReplayChapterId] = useState<number | null>(null);
  const [fragmentRewardCount, setFragmentRewardCount] = useState<number | null>(null);
  const [fragmentRewardAfter, setFragmentRewardAfter] = useState<(() => void) | null>(null);

  const chapter = useMemo(
    () => STORY_CHAPTERS[chapterId] ?? STORY_CHAPTERS[FIRST_POST_CLEAR_CHAPTER],
    [chapterId],
  );
  const awardFragmentOnce = (rewardId: FragmentRewardId, after: () => void) => {
    // WBC_STORY_ECONOMY_TEMP_LOCK_V1
    after();
    return;

    const claimed = readFragmentRewards();
    if (claimed.includes(rewardId)) {
      after();
      return;
    }

    const nextCount = readFragments() + 1;
    localStorage.setItem(FRAGMENT_KEY, String(nextCount));
    localStorage.setItem(FRAGMENT_REWARD_KEY, JSON.stringify([...claimed, rewardId]));
    setFragmentRewardCount(nextCount);
    setFragmentRewardAfter(() => after);
  };

  const finishFragmentReward = () => {
    const after = fragmentRewardAfter;
    setFragmentRewardCount(null);
    setFragmentRewardAfter(null);
    window.setTimeout(() => after?.(), 80);
  };

  // ===== WBC_FRAGMENT_DEV_TEST_V1 =====
  // DEV-only preview. Does not mark real story reward milestones as claimed.
  const previewFragmentReward = (targetCount: number) => {
    if (!import.meta.env.DEV || fragmentRewardCount !== null) return;

    const safeCount = Math.max(1, Math.min(5, Math.floor(targetCount)));
    localStorage.setItem(FRAGMENT_KEY, String(safeCount));
    setFragmentRewardCount(safeCount);
    setFragmentRewardAfter(() => () => {});
  };

  const previewFragmentPlusOne = () => {
    const current = readFragments();
    previewFragmentReward(Math.min(5, current + 1));
  };

  const previewFragmentFiveOfFive = () => {
    localStorage.setItem(FRAGMENT_KEY, "4");
    previewFragmentReward(5);
  };

  useEffect(() => {
    if (!storyOpen) return;

    setStoryVisible(false);
    requestAnimationFrame(() => {
      requestAnimationFrame(() => setStoryVisible(true));
    });
  }, [storyOpen, stage, chapterId]);

  const onAllClear = () => {
    if (storyOpen || !gameVisible || fragmentRewardCount !== null) return;

    const stored = Number(localStorage.getItem(STORAGE_KEY));
    const nextChapter =
      Number.isFinite(stored) && STORY_CHAPTERS[stored]
        ? stored
        : FIRST_POST_CLEAR_CHAPTER;

    setChapterId(nextChapter);
    setGameVisible(false);

    const openNextStory = () => {
      window.setTimeout(() => {
        setStage(STORY_CHAPTERS[nextChapter].choiceImage ? "choice" : "illustration");
        setStoryOpen(true);
      }, STORY_FADE_MS);
    };

    if (nextChapter === 4) {
      awardFragmentOnce("chapter-4", openNextStory);
      return;
    }

    if (nextChapter === 8) {
      awardFragmentOnce("chapter-8", openNextStory);
      return;
    }

    openNextStory();
  };

  const handleChoose = (choice: StoryChoice) => {
    setStoryVisible(false);

    window.setTimeout(() => {
      setChapterId(choice.nextChapter);
      setStage("illustration");
    }, 180);
  };

  const openStoryReplay = () => {
    if (storyOpen || !gameVisible) return;

    setReplayChapterId(storyThumbnailChapterId);
    setGameVisible(false);

    window.setTimeout(() => {
      setStage("replay");
      setStoryOpen(true);
    }, STORY_FADE_MS);
  };

  const finishReplay = () => {
    setStoryVisible(false);

    window.setTimeout(() => {
      setStoryOpen(false);
      setStage("hidden");
      setReplayChapterId(null);
      requestAnimationFrame(() => {
        requestAnimationFrame(() => setGameVisible(true));
      });
    }, 260);
  };

  const finishStory = () => {
    saveReplayChapterId(chapter.id);
    setStoryThumbnailChapterId(chapter.id);

    const next = chapter.id + 1;

    if (chapter.isEnding) {
      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));
      setStoryVisible(false);

      const leaveEnding = () => {
        window.setTimeout(() => {
          setStoryOpen(false);
          setStage("hidden");
          onEndingExplore();
        }, 260);
      };

      window.setTimeout(() => {
        setStoryOpen(false);
        setStage("hidden");
        awardFragmentOnce("first-ending", leaveEnding);
      }, 260);
      return;
    }

    if (STORY_CHAPTERS[next]) {
      localStorage.setItem(STORAGE_KEY, String(next));
    } else {
      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));
    }

    setStoryVisible(false);

    window.setTimeout(() => {
      setStoryOpen(false);
      setStage("hidden");
      requestAnimationFrame(() => {
        requestAnimationFrame(() => setGameVisible(true));
      });
    }, 260);
  };

  return (
    <>
      {children({
        onAllClear,
        storyOpen,
        gameVisible,
        storyThumbnailChapterId,
        onStoryThumbnailClick: openStoryReplay,
      })}

      {import.meta.env.DEV && (
        <div
          data-wbc-fragment-dev-test="true"
          style={{
            position: "fixed",
            left: 12,
            bottom: 12,
            zIndex: 13000,
            display: "flex",
            gap: 8,
            pointerEvents: "auto",
          }}
        >
          <button
            type="button"
            onClick={previewFragmentPlusOne}
            style={{
              border: "1px solid rgba(239, 183, 220, .75)",
              borderRadius: 999,
              padding: "8px 12px",
              background: "rgba(45, 20, 39, .9)",
              color: "#ffe5f4",
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            TEST FRAGMENT +1
          </button>

          <button
            type="button"
            onClick={previewFragmentFiveOfFive}
            style={{
              border: "1px solid rgba(239, 183, 220, .75)",
              borderRadius: 999,
              padding: "8px 12px",
              background: "rgba(45, 20, 39, .9)",
              color: "#ffe5f4",
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            TEST FRAGMENT 5/5
          </button>
        </div>
      )}

      {fragmentRewardCount !== null && (
        <FragmentRewardOverlay count={fragmentRewardCount} onDone={finishFragmentReward} />
      )}

      {storyOpen && (
        <div
          style={{
            position: "fixed",
            inset: 0,
            zIndex: 10000,
            opacity: storyVisible ? 1 : 0,
            transition: `opacity ${STORY_IN_MS}ms ease`,
            pointerEvents: storyVisible ? "auto" : "none",
          }}
        >
          {stage === "choice" && chapter.choiceImage && chapter.choices && (
            <StoryChoiceScreen
              image={chapter.choiceImage}
              choices={chapter.choices}
              zones={chapter.choiceZones}
              onChoose={handleChoose}
            />
          )}

          {stage === "illustration" && (
            <StoryIllustrationScreen
              chapter={chapter}
              onContinue={finishStory}
            />
          )}

          {stage === "replay" && replayChapterId !== null && (
            <StoryReplayScreen
              chapterId={replayChapterId}
              onContinue={finishReplay}
            />
          )}
        </div>
      )}
    </>
  );
}
