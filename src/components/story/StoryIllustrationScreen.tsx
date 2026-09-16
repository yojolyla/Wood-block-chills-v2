import { useEffect, useState } from "react";
import StoryIntro from "../StoryIntro";
import type { StoryChapter } from "./storyData";

type Props = {
  chapter: StoryChapter;
  onContinue: () => void;
};

export default function StoryIllustrationScreen({ chapter, onContinue }: Props) {
  const [showPostlude, setShowPostlude] = useState(false);

  useEffect(() => {
    setShowPostlude(false);
  }, [chapter.id]);

  const lines = chapter.epilogue
    ? [...chapter.lines, "", chapter.epilogue]
    : chapter.lines;

  if (showPostlude && chapter.postlude) {
    return (
      <StoryIntro
        key={`chapter-${chapter.id}-postlude`}
        image={chapter.image}
        title={chapter.postlude.title ?? ""}
        lines={chapter.postlude.lines}
        textLayout={chapter.postlude.textLayout ?? "old-man-quote"}
        onContinue={onContinue}
      />
    );
  }

  return (
    <StoryIntro
      key={`chapter-${chapter.id}-main`}
      image={chapter.image}
      title={chapter.title}
      lines={lines}
      textLayout={chapter.textLayout ?? "default"}
      buttonLabel={chapter.isEnding ? "EXPLORE" : "Continue ›"}
      onContinue={() => {
        if (chapter.postlude) {
          setShowPostlude(true);
          return;
        }
        onContinue();
      }}
    />
  );
}
