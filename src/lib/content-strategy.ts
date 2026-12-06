export const CHANNEL_POSITIONING = {
  name: "IVTECH Stickman Stories",
  promise: "Fast, visual stories with a mystery worth staying for.",
  language: "en",
  format: "youtube_shorts",
  aspectRatio: "9:16",
  targetSeconds: { min: 35, max: 55 },
} as const;

export const STORY_PILLARS = [
  {
    id: "hidden_truth",
    label: "The Hidden Truth",
    share: 30,
    premise: "An ordinary situation hides one surprising fact.",
  },
  {
    id: "underdog",
    label: "Underdog Turnaround",
    share: 25,
    premise: "A dismissed character makes an unexpected comeback.",
  },
  {
    id: "moral_twist",
    label: "The Moral Twist",
    share: 20,
    premise: "A choice looks selfish or cruel until the missing context appears.",
  },
  {
    id: "mystery_object",
    label: "The Strange Object",
    share: 15,
    premise: "A simple object connects clues to a bigger reveal.",
  },
  {
    id: "social_experiment",
    label: "The Social Experiment",
    share: 10,
    premise: "A small test reveals how people react under pressure.",
  },
] as const;

export const RETENTION_BEATS = [
  { at: "0-2s", goal: "Open on the most unusual image or consequence; no greeting or logo." },
  { at: "2-7s", goal: "Establish the character, stakes, and one unanswered question." },
  { at: "7-18s", goal: "Escalate with a new clue, obstacle, or reversal." },
  { at: "18-35s", goal: "Deliver a second complication and make the audience revise its guess." },
  { at: "35-50s", goal: "Pay off the central mystery with a clear, earned reveal." },
  { at: "final 2s", goal: "Invite a specific interpretation or prediction; never beg for engagement." },
] as const;

export const STORY_QUALITY_RULES = [
  "The opening must create a concrete question the viewer wants answered.",
  "Every scene must add information, tension, or emotional change.",
  "Plant at least two fair clues before the reveal.",
  "The twist must be surprising in hindsight, not random or misleading.",
  "Use short spoken sentences and readable on-screen text.",
  "Use original characters, scripts, visuals, sound, and music or properly licensed assets.",
  "Do not imitate real people, fabricate real-world claims, or present fiction as news.",
  "Do not use fake giveaways, fake emergencies, or deceptive thumbnails.",
  "End with a specific discussion prompt connected to the story.",
] as const;

export type StoryCandidate = {
  hook: string;
  premise: string;
  stakes: string;
  twist: string;
  commentPrompt: string;
  originalityNote: string;
  rightsNote: string;
  hookStrength: number;
  curiosity: number;
  emotionalPayoff: number;
  clarity: number;
  originality: number;
  visualPotential: number;
};

export function scoreStory(candidate: StoryCandidate) {
  const scores = [
    candidate.hookStrength,
    candidate.curiosity,
    candidate.emotionalPayoff,
    candidate.clarity,
    candidate.originality,
    candidate.visualPotential,
  ];
  const valid = scores.every((score) => Number.isFinite(score) && score >= 0 && score <= 10);
  if (!valid) return { score: 0, eligible: false, reason: "Scores must be between 0 and 10." };

  const score =
    candidate.hookStrength * 0.24 +
    candidate.curiosity * 0.22 +
    candidate.emotionalPayoff * 0.18 +
    candidate.clarity * 0.14 +
    candidate.originality * 0.12 +
    candidate.visualPotential * 0.10;

  const missingRightsReview = !candidate.rightsNote.trim() || !candidate.originalityNote.trim();
  const eligible = score >= 7.5 && !missingRightsReview;
  return {
    score: Math.round(score * 100) / 100,
    eligible,
    reason: eligible
      ? "Passed the editorial score gate; production and policy checks are still required."
      : missingRightsReview
        ? "Originality and rights notes are required."
        : "Below the 7.5 editorial threshold; revise the concept.",
  };
}

export function buildStoryBrief(topic: string, pillar: string) {
  return [
    "You are the head writer for IVTECH Stickman Stories, an original YouTube Shorts channel.",
    `Topic seed: ${topic}`,
    `Story pillar: ${pillar}`,
    "Write one original 35-55 second vertical stickman story in clear, natural English.",
    "Return: title (curiosity, not deception), 0-2 second hook, scene-by-scene action, voiceover, on-screen captions, two planted clues, reveal, emotional payoff, and one story-specific comment question.",
    "Use the retention beats: immediate visual consequence; stakes; escalating clue; reversal; earned reveal; discussion prompt.",
    "Keep one central mystery. Make every scene understandable without sound and every spoken line short.",
    "Never copy an existing creator's script, characters, signature style, music, or footage. Do not use copyrighted clips.",
    "Do not make unsupported claims about real people or events. Clearly label fictional scenarios where needed.",
    "Do not force a twist if it weakens the story. Prefer clarity and payoff over shock.",
  ].join("\n");
}
