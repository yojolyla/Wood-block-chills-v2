import pipaChoiceImage from "../../assets/story/WBC_Story_Choice_English.png";
import pipaChapter2Image from "../../assets/story/pipastory_02.png";
import pipaChapter3Image from "../../assets/story/pipastory_03.png";
import pipaChapter4Image from "../../assets/story/pipastory_04.png";
import pipaChapter4ChoiceImage from "../../assets/story/storyoption_02.png";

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
  choiceZones?: {
    left: string;
    top: string;
    width: string;
    height: string;
  }[];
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
      "",
      "“I truly hope……\nthat you are the one this pipa belongs to.”",
    ],
  },
  4: {
    id: 4,
    image: pipaChapter4Image,
    title: "CHAPTER IV · THE SOUND LEFT BEHIND",
    lines: [
      "That winter, the old man closed his eyes for the last time.",
      "",
      "The girl was left alone,\nplaying the song he had taught her.",
      "",
      "Strangely, that day,\nit felt as though the pipa began to weep before she did.",
    ],
    choiceImage: pipaChapter4ChoiceImage,
    choices: [
      { id: "one-precious-pipa", label: "His One Precious Pipa", nextChapter: 4 },
      { id: "alone-again", label: "Alone Again", nextChapter: 4 },
      { id: "painfully-familiar", label: "Strangely, Painfully Familiar", nextChapter: 4 },
    ],
    choiceZones: [
      { left: "4.0%", top: "38.3%", width: "92.0%", height: "16.4%" },
      { left: "4.0%", top: "55.4%", width: "92.0%", height: "16.3%" },
      { left: "4.0%", top: "72.4%", width: "92.0%", height: "15.8%" },
    ],
  },
};

export const FIRST_POST_CLEAR_CHAPTER = 2;
