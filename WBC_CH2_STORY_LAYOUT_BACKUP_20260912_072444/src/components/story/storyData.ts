import pipaChoiceImage from "../../assets/story/WBC_Story_Choice_English.png";
import pipaChapter2Image from "../../assets/story/pipastory_02.png";

export type StoryChoice = {
  id: string;
  label: string;
  nextChapter: number;
};

export type StoryChapter = {
  id: number;
  image: string;
  title: string;
  lines: string[];
  choiceImage?: string;
  choices?: StoryChoice[];
};

export const STORY_CHAPTERS: Record<number, StoryChapter> = {
  2: {
    id: 2,
    image: pipaChapter2Image,
    title: "CHAPTER II",
    lines: [],
    choiceImage: pipaChoiceImage,
    choices: [
      { id: "warm-heart", label: "A Warm Heart", nextChapter: 2 },
      { id: "lingering-gaze", label: "A Lingering Gaze", nextChapter: 2 },
      { id: "mysterious-sound", label: "A Mysterious Sound", nextChapter: 2 },
    ],
  },
};

export const FIRST_POST_CLEAR_CHAPTER = 2;
