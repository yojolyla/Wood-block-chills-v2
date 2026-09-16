import pipaChoiceImage from "../../assets/story/WBC_Story_Choice_English.png";
import pipaChapter2Image from "../../assets/story/pipastory_02.png";
import pipaChapter3Image from "../../assets/story/pipastory_03.png";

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
  epilogue?: string;
  choiceImage?: string;
  choices?: StoryChoice[];
};

export const STORY_CHAPTERS: Record<number, StoryChapter> = {
  2: {
    id: 2,
    image: pipaChapter2Image,
    title: "CHAPTER II · THE STRANGE OLD MAN",
    lines: [
      "The old man, of course, could not see.",
      "And yet, sometimes, the child felt\nas though he were quietly watching him.",
      "“Child. Won’t you come closer?”",
    ],
    epilogue: "And so, little by little, they came to rely on each other.",
    choiceImage: pipaChoiceImage,
    choices: [
      { id: "warm-heart", label: "A Warm Heart", nextChapter: 2 },
      { id: "lingering-gaze", label: "A Lingering Gaze", nextChapter: 2 },
      { id: "mysterious-sound", label: "A Mysterious Sound", nextChapter: 2 },
    ],
  },
  3: {
    id: 3,
    image: pipaChapter3Image,
    title: "CHAPTER III · THE PIPA",
    lines: [
      "One day, the old man handed the girl an ancient pipa.",
      "“I truly hope……\nthat you are the one this pipa belongs to.”",
    ],
  },
};

export const FIRST_POST_CLEAR_CHAPTER = 2;
