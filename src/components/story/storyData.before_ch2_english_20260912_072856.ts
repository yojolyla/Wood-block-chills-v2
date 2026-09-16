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
  epilogue?: string;
  choiceImage?: string;
  choices?: StoryChoice[];
};

export const STORY_CHAPTERS: Record<number, StoryChapter> = {
  2: {
    id: 2,
    image: pipaChapter2Image,
    title: "第二章 · 이상한 노인",
    lines: [
      "노인은 당연히 앞을 보지 못한다.",
      "그런데도 가끔, 아이는 그도\n자신을 지긋이 바라보고 있다는 생각이 들었다.",
      "“아이야. 가까이 와 보겠느냐.”",
    ],
    epilogue: "그렇게 둘은 서로를 점점 의지해가게 된다.",
    choiceImage: pipaChoiceImage,
    choices: [
      { id: "warm-heart", label: "A Warm Heart", nextChapter: 2 },
      { id: "lingering-gaze", label: "A Lingering Gaze", nextChapter: 2 },
      { id: "mysterious-sound", label: "A Mysterious Sound", nextChapter: 2 },
    ],
  },
};

export const FIRST_POST_CLEAR_CHAPTER = 2;
