export const NATIVE_PILLARS = [
  { id: "hidden_truth", label: "The Hidden Truth" },
  { id: "underdog", label: "Underdog Turnaround" },
  { id: "moral_twist", label: "The Moral Twist" },
  { id: "mystery_object", label: "The Strange Object" },
  { id: "social_experiment", label: "The Social Experiment" },
] as const;

export type NativePillar = (typeof NATIVE_PILLARS)[number]["id"];
export const NATIVE_CATEGORIES = [
  { id: "indonesia_history", label: "Indonesian history & heroes" },
  { id: "indonesia_legend", label: "Indonesian legends & folklore" },
  { id: "world_mythology", label: "World mythology (Greek, Norse and more)" },
  { id: "world_history", label: "World history & ancient civilizations" },
  { id: "ancient_facts", label: "Archaeology & ancient-world facts" },
  { id: "nature_disaster", label: "Nature, disasters & survival" },
  { id: "science_facts", label: "Science & surprising facts" },
  { id: "open_topic", label: "Any topic / editorial pick" },
] as const;
export type NativeCategory = (typeof NATIVE_CATEGORIES)[number]["id"];
export type StoryMode = "fact" | "myth" | "legend" | "inspired" | "tragedy";
export type NativeVisualMode = "cinematic_3d" | "stickman_3d" | "documentary_motion_graphics" | "hybrid";

function chooseVisualMode(category: NativeCategory, mode: StoryMode, pillar: NativePillar): NativeVisualMode {
  if (mode === "tragedy" || mode === "myth" || mode === "legend") return "cinematic_3d";
  if (pillar === "social_experiment") return "stickman_3d";
  if (mode === "inspired") return "cinematic_3d";
  if (category === "nature_disaster" || category === "indonesia_history" || category === "world_history" || category === "indonesia_legend" || category === "world_mythology") return "cinematic_3d";
  if (mode === "fact" || category === "ancient_facts" || category === "science_facts") return "hybrid";
  return "cinematic_3d";
}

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
  visualMode: NativeVisualMode;
  actionSequence: string[];
  environmentPrompt: string;
};

export type NativeStory = {
  id: string;
  engine: "IVTECH Native Story Engine";
  engineMode: "rule-based";
  title: string;
  topic: string;
  category: NativeCategory;
  mode: StoryMode;
  visualMode: NativeVisualMode;
  region: string;
  era: string;
  sourceNotes: string;
  sourceUrls: string[];
  verificationStatus: "NEEDS_RESEARCH" | "SOURCES_PROVIDED" | "MYTH_OR_LEGEND";
  editorialWarnings: string[];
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
  category: NativeCategory;
  mode: StoryMode;
  sourceNotes?: string;
  sourceUrls?: string[];
  pillar: NativePillar;
  duration: 35 | 45 | 55;
  language?: "id" | "en";
  region?: string;
  era?: string;
  visualMode?: NativeVisualMode;
}): NativeStory {
  const topic = clean(input.topic);
  const topicLabel = topic.replace(/[.!?]+$/, "");
  const lead = "Milo";
  const sourceNotes = clean(input.sourceNotes || "");
  const sourceUrls = (input.sourceUrls || []).filter((url) => url.startsWith("https://")).slice(0, 5);
  const categoryLabel = NATIVE_CATEGORIES.find((item) => item.id === input.category)?.label || "General knowledge";
  const visualMode = input.visualMode || chooseVisualMode(input.category, input.mode, input.pillar);
  const regionContext = clean(input.region || "");
  const eraContext = clean(input.era || "");
  const editorialWarnings: string[] = [];
  if (input.mode === "fact" && sourceUrls.length === 0 && !sourceNotes) editorialWarnings.push("Factual topic has no supplied sources. Research and verify every date, name, number and causal claim before publication.");
  if (input.mode === "tragedy") editorialWarnings.push("Handle victims and survivors with dignity. Avoid graphic imagery, sensational hooks, unverified casualty figures and speculation about motives.");
  if (input.mode === "myth" || input.mode === "legend") editorialWarnings.push("Clearly label this as mythology, folklore or a traditional account; versions may differ and it is not automatically historical fact.");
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

  if (input.mode === "fact" || input.mode === "tragedy") {
    logline = `A source-led explainer about “${topicLabel}” in the context of ${categoryLabel.toLowerCase()}.`;
    hook = `The story behind ${topicLabel} is more complicated than the version most people hear.`;
    clues = ["Establish the time, place and people involved using reliable sources.", "Separate confirmed evidence from disputed interpretations and unknowns."];
    reveal = "The strongest takeaway comes from what the evidence actually supports—not from an invented twist.";
    beats = [
      { beat: "HOOK", narration: hook, action: "Reconstruct the documented opening consequence at the named location: animate the relevant environment changing and show people responding from a safe, non-graphic distance. If sources do not establish a specific physical scene, open on a moving location map and timeline instead.", caption: "What really happened?", sound: "Restrained cinematic opening." },
      { beat: "CONTEXT", narration: `First, establish the setting and explain why ${topicLabel} matters. Use only details supported by the research notes and sources.`, action: "Animate a camera move across the verified region map, then transition into a period-appropriate environment using only source-supported terrain, buildings, clothing, transport and objects.", caption: "Start with the context.", sound: "Low documentary pulse." },
      { beat: "EVIDENCE", narration: "Next, present the best-supported detail and identify where the evidence comes from.", action: "Animate the verified sequence on a timeline; highlight each supported date, location and evidence item. Use a clearly labelled reconstruction only when the source supports a physical scene.", caption: "What can we verify?", sound: "Subtle information cue." },
      { beat: "COMPLICATION", narration: "Then explain what is disputed, uncertain or commonly misunderstood. Do not turn uncertainty into certainty.", action: "Stage a visual comparison: confirmed evidence appears on one side, disputed or unknown details on the other; animate the timeline markers without inventing an event or perpetrator action.", caption: "Not everything is settled.", sound: "Measured tension." },
      { beat: "TAKEAWAY", narration: `${reveal} The source trail matters as much as the story.`, action: "Show the documented community response, recovery or memorial process as an actual sequence only when supported by sources; otherwise animate the verified map and timeline to the strongest conclusion.", caption: "Follow the evidence.", sound: "Thoughtful resolution." },
      { beat: "QUESTION", narration: "What part of this story should we investigate more deeply?", action: "Pull back from the verified location or a documented memorial; use a quiet map-and-source closing if no memorial or specific aftermath is verified.", caption: "What should we explore next?", sound: "Soft clean ending." },
    ];
  } else if (input.mode === "myth" || input.mode === "legend") {
    logline = `A retelling of ${topicLabel}, presented as ${input.mode === "myth" ? "mythology" : "folklore"} rather than verified modern history.`;
    hook = `Before this became a legend, people told a story about ${topicLabel}.`;
    clues = ["Introduce the cultural setting and the source tradition.", "Show the symbolic object, figure or choice that shapes the tale."];
    reveal = "The meaning of the tale lies in the values and fears it preserved across generations.";
    beats = [
      { beat: "HOOK", narration: hook, action: "Reveal an atmospheric, original illustration inspired by the relevant tradition.", caption: "A story passed through time.", sound: "Mythic opening tone." },
      { beat: "SETTING", narration: `In this traditional account, the world of ${topicLabel} is shaped by powers, people and beliefs from its culture.`, action: "Establish the landscape and cultural setting with respectful visual motifs.", caption: "Enter the old world.", sound: "Atmospheric ambience." },
      { beat: "SIGN", narration: "A sign, prophecy or unusual event sets the central conflict in motion, as told in this version.", action: "Introduce the key symbol and protagonist.", caption: "Then came the sign.", sound: "Mystery chime." },
      { beat: "CHOICE", narration: "The central figure must make a choice, and that choice changes the fate of the tale.", action: "Show the dilemma through expressive character staging.", caption: "One choice changes all.", sound: "Rising orchestral tension." },
      { beat: "MEANING", narration: `${reveal} Different tellings may preserve different details.`, action: "Show the symbolic consequence and the tradition's cultural context.", caption: "A myth carries meaning.", sound: "Warm mythic resolution." },
      { beat: "QUESTION", narration: "Which version of this legend have you heard?", action: "End on an original symbolic tableau.", caption: "Which version do you know?", sound: "Soft ending." },
    ];
  }

  if (input.language === "id") {
    const indonesianBeats: Record<StoryMode, Array<{ beat: string; narration: string; action: string; caption: string; sound: string }>> = {
      fact: [
        { beat: "PEMBUKA", narration: "Kisah " + topicLabel + " ternyata lebih rumit daripada yang sering diceritakan.", action: "Buka dengan rekonstruksi visual yang jelas dan tidak mengklaim sebagai rekaman asli.", caption: "Apa yang sebenarnya terjadi?", sound: "Dentuman pembuka dokumenter yang tenang." },
        { beat: "KONTEKS", narration: "Pertama, kita perlu memahami waktu, tempat, dan alasan peristiwa ini penting.", action: "Tampilkan peta, garis waktu, atau ilustrasi lokasi.", caption: "Pahami konteksnya.", sound: "Denyut dokumenter lembut." },
        { beat: "BUKTI", narration: "Berikutnya, periksa detail yang paling kuat didukung sumber tepercaya.", action: "Sorot dokumen, peta, atau garis waktu dengan label yang jelas.", caption: "Apa yang bisa dibuktikan?", sound: "Nada informasi singkat." },
        { beat: "KOMPLIKASI", narration: "Namun, ada bagian yang masih diperdebatkan atau belum diketahui. Jangan menganggap dugaan sebagai kepastian.", action: "Bandingkan bukti terkonfirmasi dengan bagian yang masih diperdebatkan melalui dua panel dan penanda waktu; jangan menciptakan kejadian atau gerakan pelaku.", caption: "Tidak semuanya sudah pasti.", sound: "Ketegangan terukur." },
        { beat: "KESIMPULAN", narration: "Kesimpulan terbaik harus mengikuti bukti, bukan dramatisasi yang dibuat-buat.", action: "Kembali ke peta atau garis waktu dan tunjukkan kesimpulan yang paling kuat.", caption: "Ikuti bukti, bukan rumor.", sound: "Resolusi dokumenter." },
        { beat: "PERTANYAAN", narration: "Bagian mana dari kisah ini yang perlu kita telusuri lebih dalam?", action: "Akhiri dengan visual yang menghormati topik.", caption: "Apa yang perlu kita telusuri?", sound: "Penutup singkat." },
      ],
      tragedy: [
        { beat: "PEMBUKA", narration: "Di balik peristiwa " + topicLabel + ", ada kisah manusia yang perlu kita pahami dengan hormat.", action: "Buka dengan rekonstruksi non-grafis atas dampak yang benar-benar didukung sumber: lingkungan berubah, suasana lokasi, dan respons masyarakat dari jarak aman. Jika detail adegan tidak terverifikasi, gunakan peta lokasi bergerak dan garis waktu.", caption: "Kisah manusia di balik peristiwa.", sound: "Ambiens dokumenter yang lembut." },
        { beat: "KONTEKS", narration: "Mari pahami latar waktu, tempat, dan keadaan yang didukung sumber tepercaya.", action: "Gerakkan kamera menyusuri peta wilayah yang terverifikasi, lalu transisikan ke lingkungan sesuai zaman dengan medan, bangunan, pakaian, transportasi, dan benda yang didukung sumber.", caption: "Pahami latar peristiwanya.", sound: "Denyut rendah." },
        { beat: "FAKTA", narration: "Pisahkan fakta yang terkonfirmasi dari angka atau cerita yang belum dapat dipastikan.", action: "Animasikan urutan waktu yang terverifikasi; sorot tanggal, lokasi, dan bukti satu per satu. Rekonstruksi fisik hanya jika sumber mendukung adegannya.", caption: "Periksa fakta dengan cermat.", sound: "Nada informasi." },
        { beat: "DAMPAK", narration: "Perhatikan dampak terhadap masyarakat dan penyintas tanpa mengeksploitasi penderitaan.", action: "Tampilkan dampak sosial secara simbolis dan tidak grafis.", caption: "Dampaknya bagi manusia.", sound: "Musik reflektif." },
        { beat: "PELAJARAN", narration: "Memahami peristiwa ini berarti menjaga ingatan, belajar dari bukti, dan menghormati mereka yang terdampak.", action: "Tampilkan respons masyarakat, pemulihan, atau memorial hanya jika didukung sumber. Jika tidak, tutup dengan peta dan garis waktu yang menyorot kesimpulan paling kuat.", caption: "Ingat, pahami, dan belajar.", sound: "Resolusi reflektif." },
        { beat: "PERTANYAAN", narration: "Sumber atau sisi sejarah mana yang sebaiknya kita pelajari berikutnya?", action: "Tarik kamera perlahan dari lokasi yang terverifikasi atau memorial yang terdokumentasi; jika tidak ada, akhiri dengan peta dan sumber secara tenang.", caption: "Apa yang perlu dipelajari berikutnya?", sound: "Penutup lembut." },
      ],
      myth: [
        { beat: "PEMBUKA", narration: "Dalam mitologi tentang " + topicLabel + ", sebuah kisah lama menyimpan makna yang menarik.", action: "Tampilkan ilustrasi orisinal bernuansa mitologi, bukan artefak sejarah palsu.", caption: "Sebuah kisah dari mitologi.", sound: "Nada mitologis." },
        { beat: "DUNIA", narration: "Dalam tradisi ini, dunia dipenuhi tokoh, kekuatan, dan kepercayaan yang membentuk kisahnya.", action: "Bangun lanskap dan simbol budaya secara orisinal.", caption: "Masuki dunia mitologi.", sound: "Ambiens atmosferik." },
        { beat: "PERTANDA", narration: "Sebuah pertanda atau peristiwa aneh memulai konflik dalam versi kisah ini.", action: "Perkenalkan tokoh utama dan simbol penting.", caption: "Lalu muncul sebuah pertanda.", sound: "Dentang misterius." },
        { beat: "PILIHAN", narration: "Tokoh utama harus mengambil keputusan yang mengubah arah kisah.", action: "Perlihatkan dilema melalui ekspresi dan gerakan karakter.", caption: "Satu pilihan mengubah segalanya.", sound: "Ketegangan meningkat." },
        { beat: "MAKNA", narration: "Makna kisah ini berkaitan dengan nilai dan kepercayaan yang diwariskan lintas generasi.", action: "Tampilkan akibat simbolis dan konteks tradisinya.", caption: "Mitos membawa pesan.", sound: "Resolusi hangat." },
        { beat: "PERTANYAAN", narration: "Versi mitologi mana yang pernah kamu dengar?", action: "Akhiri dengan tableau simbolis orisinal.", caption: "Kamu tahu versi yang mana?", sound: "Penutup lembut." },
      ],
      legend: [
        { beat: "PEMBUKA", narration: "Legenda tentang " + topicLabel + " diwariskan melalui cerita dari generasi ke generasi.", action: "Buka dengan ilustrasi orisinal yang menghormati tradisi setempat.", caption: "Legenda yang diwariskan.", sound: "Nada pembuka folklor." },
        { beat: "LATAR", narration: "Kita mulai dari latar budaya dan masyarakat yang menuturkan kisah ini.", action: "Tampilkan lingkungan dan motif budaya secara hormat.", caption: "Kenali asal ceritanya.", sound: "Ambiens tradisional." },
        { beat: "PERTANDA", narration: "Dalam salah satu versi, sebuah kejadian menjadi awal dari konflik.", action: "Perkenalkan tokoh dan benda simbolis.", caption: "Semuanya bermula di sini.", sound: "Nada misteri." },
        { beat: "UJIAN", narration: "Tokoh dalam legenda menghadapi ujian yang menentukan jalan ceritanya.", action: "Tampilkan konflik tanpa mengklaim sebagai kejadian sejarah terverifikasi.", caption: "Ujian pun dimulai.", sound: "Ketegangan." },
        { beat: "PESAN", narration: "Setiap daerah bisa memiliki versi berbeda, dengan pesan budaya yang juga beragam.", action: "Tampilkan makna simbolis dan konteks tradisi.", caption: "Setiap versi punya makna.", sound: "Resolusi hangat." },
        { beat: "PERTANYAAN", narration: "Apakah kamu pernah mendengar versi legenda yang berbeda?", action: "Akhiri dengan visual simbolis.", caption: "Pernah dengar versi lain?", sound: "Penutup singkat." },
      ],
      inspired: [
        { beat: "PEMBUKA", narration: "Bayangkan sebuah kisah terinspirasi dari " + topicLabel + ", dengan satu detail yang mengubah segalanya.", action: "Perkenalkan karakter fiksi dan situasi dramatis yang jelas.", caption: "Bagaimana jika ini terjadi?", sound: "Dentuman pembuka." },
        { beat: "KONTEKS", narration: "Tokoh utama menghadapi masalah yang tampak mustahil untuk diselesaikan.", action: "Tampilkan tujuan dan risiko yang dihadapi tokoh.", caption: "Masalahnya semakin besar.", sound: "Denyut rendah." },
        { beat: "PETUNJUK", narration: "Namun, ada petunjuk kecil yang luput dari perhatian semua orang.", action: "Sorot petunjuk visual yang akan muncul lagi.", caption: "Ada petunjuk tersembunyi.", sound: "Nada petunjuk." },
        { beat: "BALIKAN", narration: "Ketika petunjuk itu dipahami, rencana yang terlihat benar justru berubah menjadi masalah.", action: "Perlihatkan perubahan situasi melalui gerakan dan sudut kamera.", caption: "Semuanya berubah.", sound: "Ketegangan meningkat." },
        { beat: "PENGUNGKAPAN", narration: "Jawabannya ternyata sudah terlihat sejak awal, tetapi maknanya baru sekarang dipahami.", action: "Ulangi petunjuk awal dengan konteks baru.", caption: "Jawabannya ada sejak awal.", sound: "Musik pengungkapan." },
        { beat: "PERTANYAAN", narration: "Kalau kamu berada di posisi tokoh utama, apa yang akan kamu lakukan?", action: "Tokoh menatap kamera dan menunggu jawaban penonton.", caption: "Apa yang akan kamu lakukan?", sound: "Penutup singkat." },
      ],
    };
    beats = indonesianBeats[input.mode];
    logline = "Cerita " + (input.mode === "fact" ? "dokumenter" : input.mode === "tragedy" ? "sejarah yang sensitif" : input.mode === "myth" ? "mitologi" : input.mode === "legend" ? "folklor" : "fiksi terinspirasi sejarah") + " tentang " + topicLabel + ".";
    hook = beats[0].narration;
    clues = ["Perkenalkan konteks dan petunjuk yang relevan.", "Bedakan bukti, tradisi lisan, dan dramatisasi sesuai jenis cerita."];
    reveal = beats[4].narration;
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
      visualMode,
      actionSequence: [`Animate the defining action from "${topicLabel}" using source-backed scene details`, item.action, "Show the physical consequence of the action", "Carry character and environment continuity into the next shot"],
      environmentPrompt: `Build a context-accurate environment for the story "${topicLabel}" in ${categoryLabel}. Region: ${regionContext || "research and infer only from verified story context"}. Era: ${eraContext || "do not invent precise period details"}. Match local geography, climate, architecture, vegetation, clothing, materials and technology. ${item.action}`,
      visualPrompt: visualMode === "stickman_3d"
        ? `Original 3D stickman character animation for a story where simplified expressive figures improve clarity. Recurring character ${lead}, consistent rig and outfit. ${item.action} Vertical 9:16, expressive body acting, clear props and background.`
        : `Context-accurate cinematic 3D story reconstruction for "${topicLabel}" in ${categoryLabel}. Region: ${regionContext || "derive from verified story context"}. Era: ${eraContext || "avoid unsupported period claims"}. Depict the actual narrated action with story-specific characters, architecture, terrain, props and environmental motion. ${item.action} Vertical 9:16, cinematic staging, consistent character identity, non-graphic when sensitive. Never present generated scenes as authentic archival footage.`,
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
    category: input.category,
    mode: input.mode,
    visualMode,
    region: regionContext,
    era: eraContext,
    sourceNotes,
    sourceUrls,
    verificationStatus: input.mode === "myth" || input.mode === "legend" ? "MYTH_OR_LEGEND" : sourceUrls.length || sourceNotes ? "SOURCES_PROVIDED" : "NEEDS_RESEARCH",
    editorialWarnings,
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
      "Verify factual claims against primary or reputable sources; supplied links are references, not automatic fact-check approval.",
      "Clearly distinguish documented history, disputed claims, folklore, mythology and fictional dramatization.",
      ...(input.mode === "tragedy" ? ["No graphic depictions or exploitative treatment of victims and survivors."] : []),
    ],
    createdAt: new Date().toISOString(),
  };
}
