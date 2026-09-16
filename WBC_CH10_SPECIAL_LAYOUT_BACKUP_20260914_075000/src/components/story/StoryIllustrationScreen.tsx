import StoryIntro from "../StoryIntro";
import type { StoryChapter } from "./storyData";

type Props = {
  chapter: StoryChapter;
  onContinue: () => void;
};

export default function StoryIllustrationScreen({ chapter, onContinue }: Props) {
  const lines = chapter.epilogue
    ? [...chapter.lines, "", chapter.epilogue]
    : chapter.lines;

  return (
    <StoryIntro
      image={chapter.image}
      title={chapter.title}
      lines={lines}
      onContinue={onContinue}
    />
  );
}
