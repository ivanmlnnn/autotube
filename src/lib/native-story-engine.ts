export const NATIVE_PILLARS = [
  { id: "hidden_truth", label: "The Hidden Truth" },
  { id: "underdog", label: "Underdog Turnaround" },
  { id: "moral_twist", label: "The Moral Twist" },
  { id: "mystery_object", label: "The Strange Object" },
  { id: "social_experiment", label: "The Social Experiment" },
] as const;

export type NativePillar = (typeof NATIVE_PILLARS)[number]["id"];

export type NativeScene = {
  number: number;
  beat: string;
  start: number;
  duration: number;
  narration: string;
  action: string;
  visualPrompt: string;
  caption: string;
  sound: string;
};

export type NativeStory = {
  id: string;
  engine: "IVTECH Native Story Engine";
  engineMode: "rule-based";
  title: string;
  topic: string;
  pillar: NativePillar;
  duration: number;
  logline: string;
  hook: string;
  narration: string;
  scenes: NativeScene[];
  plantedClues: string[];
  reveal: string;
  endingQuestion: string;
  editorialScore: number;
  qc: string[];
  createdAt: string;
};

const clean = (value: string) => value.replace(/\s+/g, " ").trim();
const cap = (value: string) => value.length > 1 ? value[0].toUpperCase() + value.slice(1) : value.toUpperCase();

export function generateNativeStory(input: {
  topic: string;
  pillar: NativePillar;
  duration: 35 | 45 | 55;
}): NativeStory {
  const topic = clean(input.topic);
  const topicLabel = topic.replace(/[.!?]+$/, "");
  const lead = "Milo";
  let logline = "";
  let hook = "";
  let beats: Array<{ beat: string; narration: string; action: string; caption: string; sound: string }>;
  let clues: string[] = [];
  let reveal = "";

  switch (input.pillar) {
    case "underdog":
      logline = `A small overlooked stickman turns “${topicLabel}” into the one advantage nobody expected.`;
      hook = `They all laughed at Milo because of ${topicLabel.toLowerCase()}. Then he did the one thing nobody else could.`;
      clues = ["Milo quietly studies a detail everyone else ignores.", "The supposed weakness gives him a different point of view."];
      reveal = "The trait everyone mocked was exactly what made Milo ready.";
      beats = [
        { beat: "HOOK", narration: hook, action: "A crowd points and laughs while Milo calmly steps forward.", caption: "They laughed at him…", sound: "Sharp impact, then a brief silence." },
        { beat: "STAKES", narration: `The challenge was built around ${topicLabel.toLowerCase()}. Everyone chose the loudest and strongest stickman.`, action: "Confident rivals rush toward the challenge; Milo is left behind.", caption: "Nobody picked Milo.", sound: "Low ticking pulse." },
        { beat: "CLUE 1", narration: "But Milo noticed a tiny pattern in the setup. He watched instead of rushing.", action: "Close-up of Milo tracking a repeating mark and making a small note.", caption: "He noticed something.", sound: "Soft clue chime." },
        { beat: "REVERSAL", narration: "The favourites made the same mistake. Milo used the overlooked detail to take a different route.", action: "The crowd's confident plan stalls; Milo moves through the opening.", caption: "Their strength became the trap.", sound: "Rising percussion." },
        { beat: "REVEAL", narration: `${reveal} The crowd went quiet when Milo finished.`, action: "Milo completes the challenge; the rivals look back at the clue they missed.", caption: "The weakness was his edge.", sound: "Warm cinematic release." },
        { beat: "COMMENT", narration: "Would you have given Milo a chance?", action: "Milo looks toward the viewer as the crowd changes its expression.", caption: "Would you choose him?", sound: "Clean short tail." },
      ];
      break;
    case "moral_twist":
      logline = `A choice connected to “${topicLabel}” looks selfish until the missing context is revealed.`;
      hook = `Everyone called Milo heartless after what he did about ${topicLabel.toLowerCase()}. They were missing one important detail.`;
      clues = ["Milo checks on someone when nobody is watching.", "He gives up something valuable before making the controversial choice."];
      reveal = "Milo was protecting someone quietly, not helping himself.";
      beats = [
        { beat: "HOOK", narration: hook, action: "A crowd turns away from Milo after a tense decision.", caption: "They judged him instantly.", sound: "Low hit, room tone." },
        { beat: "STAKES", narration: "The decision affected someone who could not explain what was really happening.", action: "Show the affected character alone while the crowd argues.", caption: "One choice. Two sides.", sound: "Restrained tension." },
        { beat: "CLUE 1", narration: "Earlier, Milo had left his own reward behind. Nobody noticed.", action: "Flash back to Milo sliding a valuable item toward the other character.", caption: "But he had given something up.", sound: "Soft reverse swell." },
        { beat: "REVERSAL", narration: "Then the missing detail appeared. The choice everyone hated had stopped a much worse outcome.", action: "Reveal the hidden danger or consequence through a clear visual clue.", caption: "The missing detail changed everything.", sound: "Rising pulse." },
        { beat: "REVEAL", narration: `${reveal} Milo never asked anyone to understand.`, action: "The protected character steps beside Milo; the crowd lowers its heads.", caption: "Not every good deed is loud.", sound: "Emotional release." },
        { beat: "COMMENT", narration: "Was the crowd wrong to judge him so quickly?", action: "Hold on the crowd reconsidering its decision.", caption: "Judge the choice or the reason?", sound: "Short clean tail." },
      ];
      break;
    case "mystery_object":
      logline = `A strange object tied to “${topicLabel}” leads Milo toward a hidden truth.`;
      hook = `Milo found one strange object beside ${topicLabel.toLowerCase()}. Every time he touched it, one thing in town changed.`;
      clues = ["A repeated symbol appears on the object and somewhere nearby.", "The object reacts only when Milo approaches one specific place."];
      reveal = "The object was a message left to guide Milo to the person who needed help.";
      beats = [
        { beat: "HOOK", narration: hook, action: "Milo picks up an unusual object; a nearby light flickers in response.", caption: "It reacted to him.", sound: "Mystery impact." },
        { beat: "STAKES", narration: "He tried to return it, but the same symbol appeared in three different places.", action: "Show the symbol repeating on a wall, a sign, and the object.", caption: "The symbol was everywhere.", sound: "Quiet ticking." },
        { beat: "CLUE 1", narration: "One mark was scratched underneath. It pointed toward a place everyone had forgotten.", action: "Macro shot of a hidden mark; Milo follows its direction.", caption: "A clue was hidden underneath.", sound: "Tiny metallic chime." },
        { beat: "REVERSAL", narration: "The object did not lead to treasure. It led to a locked door and a voice asking for help.", action: "Milo reaches an old door; the object glows as a hand appears.", caption: "It was never about treasure.", sound: "Tension rise, door creak." },
        { beat: "REVEAL", narration: `${reveal} The smallest clue had led to the biggest answer.`, action: "Milo opens the door and reunites the waiting character with someone.", caption: "The real treasure was someone.", sound: "Warm reveal." },
        { beat: "COMMENT", narration: "Would you have followed the object?", action: "Milo holds the object toward the viewer.", caption: "Would you follow it?", sound: "Short tail." },
      ];
      break;
    case "social_experiment":
      logline = `A simple test around “${topicLabel}” reveals how quickly people judge a stranger.`;
      hook = `Milo set up one tiny test about ${topicLabel.toLowerCase()}. The result exposed the whole crowd.`;
      clues = ["The first person helps only after checking whether anyone is watching.", "A quiet character notices the test is not about the object but the reaction."];
      reveal = "The test measured kindness when there was no reward or audience.";
      beats = [
        { beat: "HOOK", narration: hook, action: "Milo places a small problem in a busy public space and steps away.", caption: "Nobody knew it was a test.", sound: "Quick impact, street ambience." },
        { beat: "STAKES", narration: "People passed it, complained about it, or waited for someone else to act.", action: "Three quick reactions from different stickmen.", caption: "Everyone had an excuse.", sound: "Fast rhythmic cuts." },
        { beat: "CLUE 1", narration: "One person looked around first to see if anyone was watching.", action: "Close-up of eyes checking the crowd before helping.", caption: "Was it kindness or attention?", sound: "Subtle tick." },
        { beat: "REVERSAL", narration: "Then a quiet child fixed the problem without asking for a reward.", action: "Small character helps while the crowd is distracted.", caption: "No audience. No reward.", sound: "Music drops, then rises." },
        { beat: "REVEAL", narration: `${reveal} Milo showed the footage, and the loudest critics went silent.`, action: "Reveal a simple split-screen of reactions; focus on the quiet helper.", caption: "The quietest person passed.", sound: "Emotional reveal." },
        { beat: "COMMENT", narration: "Would you have stopped to help?", action: "Hold on the original problem, now solved.", caption: "Be honest. Would you stop?", sound: "Clean tail." },
      ];
      break;
    default:
      logline = `A familiar situation around “${topicLabel}” hides a detail that changes everything.`;
      hook = `Everyone thought they understood ${topicLabel.toLowerCase()}. Milo noticed one detail that changed the whole story.`;
      clues = ["A background detail appears before anyone mentions it.", "Milo reacts to the detail while everyone else focuses on the obvious event."];
      reveal = "The event everyone blamed was only a symptom; the real cause was hiding in plain sight.";
      beats = [
        { beat: "HOOK", narration: hook, action: "Open on the consequence: a crowd freezes as Milo points at an unexpected detail.", caption: "Everyone missed this.", sound: "Immediate impact." },
        { beat: "STAKES", narration: `The town blamed ${topicLabel.toLowerCase()}, and Milo was the only one who questioned the explanation.`, action: "Show the crowd repeating the same assumption while Milo studies the scene.", caption: "One explanation. No proof.", sound: "Low pulse." },
        { beat: "CLUE 1", narration: "A small mark appeared in the background. It had been there from the beginning.", action: "Push in on a recurring visual clue in the environment.", caption: "Look closely at the background.", sound: "Clue chime." },
        { beat: "REVERSAL", narration: "Milo compared the mark with what happened next. The timeline did not match the crowd's story.", action: "Use two quick match cuts to show the contradiction.", caption: "The timeline made no sense.", sound: "Rising tension." },
        { beat: "REVEAL", narration: `${reveal} Suddenly, the first scene meant something completely different.`, action: "Replay the opening image with the hidden clue clearly visible.", caption: "The answer was there all along.", sound: "Cinematic reveal." },
        { beat: "COMMENT", narration: "Did you notice the clue before Milo did?", action: "Freeze on the clue for a brief viewer challenge.", caption: "Did you catch it?", sound: "Short clean tail." },
      ];
  }

  const durationWeights = [0.08, 0.14, 0.19, 0.22, 0.25, 0.12];
  let cursor = 0;
  const scenes = beats.map((item, index) => {
    const start = Math.round(cursor);
    const segment = index === beats.length - 1 ? input.duration - cursor : Math.round(input.duration * durationWeights[index]);
    cursor += segment;
    return {
      number: index + 1,
      beat: item.beat,
      start,
      duration: segment,
      narration: item.narration,
      action: item.action,
      visualPrompt: `Original minimal 2D stickman animation, recurring character ${lead} with consistent round white head, thin black limbs and a distinctive green scarf; ${item.action} Vertical 9:16, high contrast, simple readable background, clear silhouette, smooth limited animation, centered safe composition, no text, no logo, no watermark.`,
      caption: item.caption,
      sound: item.sound,
    };
  });

  const narration = scenes.map((scene) => scene.narration).join("\n\n");
  const score = Math.min(9.2, Math.round((7.2 + (topic.length > 18 ? 0.3 : 0) + (input.duration === 45 ? 0.2 : 0)) * 10) / 10);

  return {
    id: `iv-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 7)}`,
    engine: "IVTECH Native Story Engine",
    engineMode: "rule-based",
    title: cap(topicLabel),
    topic,
    pillar: input.pillar,
    duration: input.duration,
    logline,
    hook,
    narration,
    scenes,
    plantedClues: clues,
    reveal,
    endingQuestion: scenes[5].narration,
    editorialScore: score,
    qc: [
      "Hook begins immediately; no greeting or channel intro.",
      "Two clues are planted before the reveal.",
      "Character design and props remain consistent in every shot.",
      "Captions are short, readable and inside mobile safe margins.",
      "Narration duration must be checked against the actual recorded voice.",
      "Use original or properly licensed visuals, voices, music and sound effects.",
      "Human review required before rendering or publishing.",
    ],
    createdAt: new Date().toISOString(),
  };
}
