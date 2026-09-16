import pipaChoiceImage from "../../assets/story/WBC_Story_Choice_English.png";
import pipaChapter2Image from "../../assets/story/pipastory_02.png";
import pipaChapter3Image from "../../assets/story/pipastory_03.png";
import pipaChapter4Image from "../../assets/story/pipastory_04.png";
import pipaChapter4ChoiceImage from "../../assets/story/storyoption_02.png";
import pipaChapter5Image from "../../assets/story/pipastory_05.png";
import pipaChapter5ChoiceImage from "../../assets/story/storyoption_03.png";
import pipaChapter6Image from "../../assets/story/pipastory_06.png";
import pipaChapter6ChoiceImage from "../../assets/story/storyoption_04.png";
import pipaChapter7Image from "../../assets/story/pipastory_07.png";
import pipaChapter7ChoiceImage from "../../assets/story/storyoption_05.png";
import pipaChapter8Image from "../../assets/story/pipastory_08.png";
import pipaChapter8ChoiceImage from "../../assets/story/storyoption_06.png";
import pipaChapter9Image from "../../assets/story/pipastory_09.png";
import pipaChapter10Image from "../../assets/story/pipastory_10.png";
import pipaChapter11Image from "../../assets/story/pipastory_11.png";
import pipaChapter11ChoiceImage from "../../assets/story/storyoption_08.png";
import pipaChapter12Image from "../../assets/story/pipastory_12.png";
import pipaFinalChoiceImage from "../../assets/story/storyoption_09.png";
import pipaEnding1Image from "../../assets/story/pipastory_end1.png";
import pipaEnding2Image from "../../assets/story/pipastory_end2.png";
import pipaEnding3Image from "../../assets/story/pipastory_end3.png";
import pipaChapter10ChoiceImage from "../../assets/story/storyoption_07.png";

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
  isEnding?: boolean;
  textLayout?: "default" | "top-right";
  postlude?: {
    title?: string;
    lines: string[];
    textLayout?: "old-man-quote";
  };
};

export const STORY_CHAPTERS: Record<number, StoryChapter> = {
  2: {
    id: 2,
    image: pipaChapter2Image,
    title: "CHAPTER II · THE STRANGE OLD MAN",
    lines: [
      "The old man, of course, could not see.",
      "",
      "And yet, at times, the child felt",
      "as though he were quietly looking at her.",
      "",
      "“Child. Won’t you come closer?”",
      "",
      "He would play the pipa for her,",
      "and beneath its gentle notes,",
      "she would sometimes drift into a peaceful sleep.",
      "",
      "Perhaps it was the memory of a comfort",
      "she could no longer remember.",
      "",
      "And so, little by little,",
      "the two of them began to lean on one another.",
    ],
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
      "One day,",
      "the old man placed the ancient pipa in the girl’s hands.",
      "",
      "“It once belonged to someone I had sworn to protect with my life...",
      "She wished to teach it to her child as well…",
      "but sorrow came first......”",
      "",
      "The old man fell silent.",
      "",
      "Then, very softly—",
      "",
      "“I truly, truly hope……",
      "that you are the one this pipa belongs to.”",
    ],
  },
  4: {
    id: 4,
    image: pipaChapter4Image,
    title: "CHAPTER IV · THE SOUND LEFT BEHIND",
    lines: [
      "That winter,",
      "the old man closed his eyes for the last time.",
      "",
      "The girl was alone again,",
      "with only the song he had taught her.",
      "",
      "And strangely, that day,",
      "it seemed the pipa began to weep",
      "before she did.",
    ],
    choiceImage: pipaChapter4ChoiceImage,
    choices: [
      { id: "one-precious-pipa", label: "His One Precious Pipa", nextChapter: 4 },
      { id: "alone-again", label: "Alone Again", nextChapter: 4 },
      { id: "painfully-familiar", label: "Strangely, Painfully Familiar", nextChapter: 4 },
    ],
    choiceZones: [
      { left: "2.8%", top: "45.8%", width: "94.4%", height: "15.6%" },
      { left: "2.8%", top: "62.2%", width: "94.4%", height: "15.6%" },
      { left: "2.8%", top: "78.6%", width: "94.4%", height: "15.6%" },
    ],
  },
  5: {
    id: 5,
    image: pipaChapter5Image,
    title: "CHAPTER V · WHISPERS ON THE WIND",
    lines: [
      "One by one,",
      "",
      "people in the market began to stop and listen.",
      "",
      "Even passing travelers found themselves lingering.",
      "",
      "“There is a pipa player in the market",
      "",
      "whose music touches something strangely deep within the heart.”",
      "",
      "Before long,",
      "",
      "the whisper had traveled beyond the palace walls.",
      "",
      "And one day,",
      "a royal messenger came looking for her.",
    ],
    choiceImage: pipaChapter5ChoiceImage,
    choices: [
      { id: "old-mans-song", label: "Play the old man’s song exactly as he taught it.", nextChapter: 5 },
      { id: "her-own-song", label: "Let her own heart enter the lingering melody and be drawn into a song of her own.", nextChapter: 5 },
      { id: "cannot-stop", label: "Her sorrow runs too deep to keep playing, yet she cannot bring herself to stop.", nextChapter: 5 },
    ],
    choiceZones: [
      { left: "4.0%", top: "37.0%", width: "92.0%", height: "15.5%" },
      { left: "4.0%", top: "54.0%", width: "92.0%", height: "15.5%" },
      { left: "4.0%", top: "71.0%", width: "92.0%", height: "15.5%" },
    ],
  },
  6: {
    id: 6,
    image: pipaChapter6Image,
    title: "CHAPTER VI · A STRANGE LONGING",
    lines: [
      "Before the king,",
      "she raised the pipa and began to play.",
      "",
      "The hall fell into silence.",
      "",
      "When the final string ceased to weep,",
      "a tear slipped down the young king’s cheek.",
      "",
      "“How strange……”",
      "I have never heard this melody before,",
      "and yet… why does it feel so dearly missed?”",
      "",
      "The girl, too, would never forget his tear.",
      "",
      "And so, the king commanded",
      "that from that day on,",
      "she would play close by his side.",
    ],
    choiceImage: pipaChapter6ChoiceImage,
    choices: [
      { id: "dreamed-future", label: "This is the future she had always dreamed of. She is ready, and sets out for the palace.", nextChapter: 6 },
      { id: "fear-beyond-market", label: "She has never lived beyond the market, and fear alone makes her hesitate.", nextChapter: 6 },
      { id: "ask-the-pipa", label: "She asks the pipa. The instrument that leaves her with nothing but lingering ache, of course, gives no answer.", nextChapter: 6 },
    ],
    choiceZones: [
      { left: "3.0%", top: "43.2%", width: "94.0%", height: "15.8%" },
      { left: "3.0%", top: "59.8%", width: "94.0%", height: "15.8%" },
      { left: "3.0%", top: "76.8%", width: "94.0%", height: "16.0%" },
    ],
  },
  7: {
    id: 7,
    image: pipaChapter7Image,
    title: "CHAPTER VII · THE TWO CHILDREN",
    lines: [
      "Many seasons passed through the palace.",
      "",
      "The young king grew into a king,",
      "and the child of the market into a beautiful musician.",
      "",
      "Then, little by little,",
      "even on the days when no pipa was played,",
      "he found himself wanting her company.",
    ],
    choiceImage: pipaChapter7ChoiceImage,
    choices: [
      { id: "quiet-smile", label: "A Quiet Smile", nextChapter: 7 },
      { id: "same-question", label: "The Same Question", nextChapter: 7 },
      { id: "only-while-playing", label: "Only While Playing", nextChapter: 7 },
    ],
    choiceZones: [
      { left: "2.8%", top: "42.9%", width: "94.4%", height: "16.1%" },
      { left: "2.8%", top: "59.7%", width: "94.4%", height: "17.0%" },
      { left: "2.8%", top: "77.4%", width: "94.4%", height: "18.0%" },
    ],
  },
  8: {
    id: 8,
    image: pipaChapter8Image,
    title: "CHAPTER VIII · THE QUEEN",
    lines: [
      "“Now, more than your music,",
      "I wish for you to remain by my side.”",
      "",
      "And so,",
      "the child of the market became the queen.",
      "",
      "People would come to call it",
      "the most beautiful love in all the world.",
    ],
    choiceImage: pipaChapter8ChoiceImage,
    choices: [
      { id: "stay-by-his-side", label: "Stay by His Side", nextChapter: 8 },
      { id: "hide-her-heart", label: "Hide Her Heart", nextChapter: 8 },
      { id: "ask-his-heart", label: "Ask His Heart", nextChapter: 8 },
    ],
    choiceZones: [
      { left: "3.0%", top: "42.6%", width: "94.0%", height: "15.8%" },
      { left: "3.0%", top: "59.3%", width: "94.0%", height: "16.4%" },
      { left: "3.0%", top: "76.3%", width: "94.0%", height: "18.0%" },
    ],
  },
  9: {
    id: 9,
    image: pipaChapter9Image,
    title: "CHAPTER IX · THE DREAM",
    lines: [
      "One night, the queen dreamed.",
      "",
      "A palace burning in the dark.",
      "",
      "A skirt heavy with blood.",
      "",
      "A woman running, clutching her belly.",
      "",
      "And somewhere beyond the flames—",
      "",
      "the sound of a pipa,",
      "faint… but painfully familiar.",
    ],
  },
  10: {
    id: 10,
    image: pipaChapter10Image,
    title: "CHAPTER X · THE VANISHED",
    lines: [
      "In the old records,",
      "",
      "several names had been erased.",
      "",
      "A king slain in rebellion.",
      "",
      "A queen, heavy with child,",
      "killed while fleeing through the night.",
      "",
      "The loyal retainers",
      "who gave their lives to protect them.",
      "",
      "And among them,",
      "a court musician who remained at their side until the very end—",
      "",
      "and then vanished.",
      "",
      "And then……",
      "",
      "the child in the queen’s womb,",
      "whose fate was never known.",
    ],
    choiceImage: pipaChapter10ChoiceImage,
    choices: [
      { id: "follow-the-woman", label: "Follow the Woman", nextChapter: 10 },
      { id: "follow-the-pipa", label: "Follow the Pipa", nextChapter: 10 },
      { id: "wake-in-fear", label: "Wake in Fear", nextChapter: 10 },
    ],
    choiceZones: [
      { left: "2.9%", top: "42.4%", width: "94.5%", height: "15.2%" },
      { left: "2.9%", top: "58.3%", width: "94.5%", height: "17.6%" },
      { left: "2.9%", top: "76.6%", width: "94.5%", height: "17.9%" },
    ],
    textLayout: "top-right",
    postlude: {
      lines: [
        "“I truly, truly hope……”",
        "",
        "that you are the one this pipa belongs to.”",
      ],
      textLayout: "old-man-quote",
    },
  },
  11: {
    id: 11,
    image: pipaChapter11Image,
    title: "CHAPTER XI · MY NAME",
    lines: [
      "In the final dream,",
      "",
      "the woman gave birth at last.",
      "",
      "Before her final breath,",
      "",
      "she looked upon her child’s face just once.",
      "",
      "That face was—",
      "",
      "me.....",
    ],
    choiceImage: pipaChapter11ChoiceImage,
    choices: [
      { id: "oldest-court-lady", label: "The Oldest Court Lady", nextChapter: 11 },
      { id: "deeper-into-music", label: "Deeper Into the Music", nextChapter: 11 },
      { id: "turn-away-truth", label: "Turn Away from the Truth", nextChapter: 11 },
    ],
    choiceZones: [
      { left: "2.9%", top: "42.1%", width: "94.3%", height: "15.6%" },
      { left: "2.9%", top: "58.0%", width: "94.3%", height: "16.6%" },
      { left: "2.9%", top: "75.7%", width: "94.3%", height: "17.6%" },
    ],
    postlude: {
      lines: [
        "The king I loved",
        "",
        "was the son of the man who had killed my parents.",
      ],
      textLayout: "old-man-quote",
    },
  },
  12: {
    id: 12,
    image: pipaChapter12Image,
    title: "CHAPTER XII · THE GIRL WITH THE PIPA",
    lines: [
      "Until dawn,",
      "",
      "the queen held the pipa close in her arms.",
      "",
      "Her love had not been a lie.",
      "",
      "Nor had the sorrow of the dead.",
      "",
      "And now,",
      "",
      "she had to choose",
      "which grief she could live with.",
    ],
  },
  13: {
    id: 13,
    image: pipaEnding1Image,
    title: "",
    lines: [
      "She did not ask him to forgive her.",
      "",
      "Nor did she ask him to understand.",
      "",
      "“If you truly love me,",
      "then love the vengeance that lives within me as well.”",
      "",
      "Her love for him had been real.",
      "",
      "So was the blood she could not forget.",
      "",
      "And when her vengeance was complete,",
      "there was nowhere left for her to return.",
      "",
      "By dawn,",
      "the palace had lost both its king and its queen.",
      "",
      "Only the pipa remained,",
      "silent beside them.",
    ],
    choiceImage: pipaFinalChoiceImage,
    choices: [
      { id: "ending-vengeance", label: "Love Cannot Erase Vengeance", nextChapter: 13 },
      { id: "ending-bury-past", label: "Bury the Past", nextChapter: 14 },
      { id: "ending-leave-palace", label: "Leave the Palace", nextChapter: 15 },
    ],
    choiceZones: [
      { left: "2.6%", top: "41.4%", width: "94.8%", height: "15.8%" },
      { left: "2.6%", top: "57.8%", width: "94.8%", height: "16.2%" },
      { left: "2.6%", top: "74.4%", width: "94.8%", height: "17.5%" },
    ],
    isEnding: true,
  },
  14: {
    id: 14,
    image: pipaEnding2Image,
    title: "",
    lines: [
      "She chose not to pass the hatred on.",
      "",
      "The dead would remain with her,",
      "but they would ask for no more blood.",
      "",
      "Beneath the falling snow,",
      "she laid flowers where the past had been buried.",
      "",
      "The king stood beside her in silence.",
      "",
      "And when she finally touched the pipa again,",
      "it no longer sounded like grief.",
    ],
    isEnding: true,
  },
  15: {
    id: 15,
    image: pipaEnding3Image,
    title: "",
    lines: [
      "She chose neither vengeance nor forgiveness.",
      "",
      "At dawn,",
      "she laid down her crown.",
      "",
      "Taking only the pipa with her,",
      "she walked beyond the palace gates.",
      "",
      "She never looked back.",
      "",
      "Behind her was a kingdom.",
      "",
      "Before her—",
      "a name, a life, and a future that belonged only to herself.",
    ],
    isEnding: true,
  },
};

export const FIRST_POST_CLEAR_CHAPTER = 2;
