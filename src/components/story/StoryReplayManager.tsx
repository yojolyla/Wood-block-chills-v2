import pipaStory01 from "../../assets/pipastory_01.png";
import StoryIntro from "../StoryIntro";
import StoryIllustrationScreen from "./StoryIllustrationScreen";
import { STORY_CHAPTERS, type StoryChapter } from "./storyData";

export const STORY_REPLAY_STORAGE_KEY = "wbc-story-last-viewed-chapter";

const CHAPTER_ONE: StoryChapter = {
  id: 1,
  image: pipaStory01,
  title: "CHAPTER I · CHILD OF THE MARKET",
  lines: [
    "The war was over,",
    "but the child had no home to return to.",
    "",
    "The people shared what little they had,",
    "and she grew up a child of the market.",
    "",
    "One day,",
    "a blind old man was being pushed around.",
    "",
    "Even as he fell,",
    "he would not let go of his old pipa.",
    "",
    "As though it were dearer than life itself.",
  ],
};

export function getReplayChapter(chapterId: number): StoryChapter {
  if (chapterId === 1) return CHAPTER_ONE;
  return STORY_CHAPTERS[chapterId] ?? CHAPTER_ONE;
}

export function getSavedReplayChapterId(): number {
  const stored = Number(localStorage.getItem(STORY_REPLAY_STORAGE_KEY));
  if (stored === 1 || STORY_CHAPTERS[stored]) return stored;
  return 1;
}

export function saveReplayChapterId(chapterId: number) {
  localStorage.setItem(STORY_REPLAY_STORAGE_KEY, String(chapterId));
}

type ThumbnailProps = {
  chapterId: number;
  onClick: () => void;
};

export function StoryThumbnailReplay({ chapterId, onClick }: ThumbnailProps) {
  const chapter = getReplayChapter(chapterId);

  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={`Replay ${chapter.title}`}
      title="View current story illustration"
      style={{
        width: "100%",
        height: "100%",
        padding: 0,
        border: 0,
        background: "transparent",
        cursor: "pointer",
        display: "block",
      }}
    >
      <img
        className="wbc-story-thumb"
        src={chapter.image}
        alt={chapter.title}
        draggable={false}
      />
    </button>
  );
}

type ReplayProps = {
  chapterId: number;
  onContinue: () => void;
};

export function StoryReplayScreen({ chapterId, onContinue }: ReplayProps) {
  const chapter = getReplayChapter(chapterId);

  if (chapter.id === 1) {
    return (
      <StoryIntro
        image={chapter.image}
        title={chapter.title}
        lines={chapter.lines}
        onContinue={onContinue}
      />
    );
  }

  return (
    <StoryIllustrationScreen
      chapter={chapter}
      onContinue={onContinue}
    />
  );
}
