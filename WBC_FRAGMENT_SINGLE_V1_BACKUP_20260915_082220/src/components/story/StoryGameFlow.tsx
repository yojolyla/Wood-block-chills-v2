import { ReactNode, useEffect, useMemo, useState } from "react";
import StoryChoiceScreen from "./StoryChoiceScreen";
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

export default function StoryGameFlow({ children, onEndingExplore }: Props) {
  const [storyOpen, setStoryOpen] = useState(false);
  const [gameVisible, setGameVisible] = useState(true);
  const [storyVisible, setStoryVisible] = useState(false);
  const [chapterId, setChapterId] = useState(FIRST_POST_CLEAR_CHAPTER);
  const [stage, setStage] = useState<Stage>("hidden");
  const [storyThumbnailChapterId, setStoryThumbnailChapterId] = useState(getSavedReplayChapterId);
  const [replayChapterId, setReplayChapterId] = useState<number | null>(null);

  const chapter = useMemo(
    () => STORY_CHAPTERS[chapterId] ?? STORY_CHAPTERS[FIRST_POST_CLEAR_CHAPTER],
    [chapterId],
  );

  useEffect(() => {
    if (!storyOpen) return;

    setStoryVisible(false);
    requestAnimationFrame(() => {
      requestAnimationFrame(() => setStoryVisible(true));
    });
  }, [storyOpen, stage, chapterId]);

  const onAllClear = () => {
    if (storyOpen || !gameVisible) return;

    const stored = Number(localStorage.getItem(STORAGE_KEY));
    const nextChapter =
      Number.isFinite(stored) && STORY_CHAPTERS[stored]
        ? stored
        : FIRST_POST_CLEAR_CHAPTER;

    setChapterId(nextChapter);
    setGameVisible(false);

    window.setTimeout(() => {
      setStage(STORY_CHAPTERS[nextChapter].choiceImage ? "choice" : "illustration");
      setStoryOpen(true);
    }, STORY_FADE_MS);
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

      window.setTimeout(() => {
        setStoryOpen(false);
        setStage("hidden");
        onEndingExplore();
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
