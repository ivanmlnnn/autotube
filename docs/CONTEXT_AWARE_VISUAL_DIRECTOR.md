# Context-Aware Story Visual Director

Status: implementation contract for the next renderer milestone.

## Non-negotiable product behavior

AutoTube must animate the story itself. A moving camera, floating captions, generic character gestures, or a looping walk cycle do not count as story animation. Every shot must visibly portray the event described by its narration: who is present, what they do, what changes, and why the moment matters.

**Do not force stickman into every topic.** Select the visual medium from the story's subject, region, era, emotional tone, and intended audience. Stickman is one optional art direction, not the channel-wide default.

## Visual mode selection

The director returns a typed visual profile for every episode and can override it per scene:

- `stylized_3d_cinematic`: historical reconstruction, mythology, folklore, disasters, survival, creatures, landscapes, architecture, vehicles, and emotionally grounded human stories when 3D helps communicate scale and action.
- `stylized_2d_illustration`: illustrated explainers, maps, timelines, symbolic sequences, and stories whose visual language benefits from drawn staging.
- `stickman_2d` / `stickman_3d`: only for deliberately abstract, comedic, social-experiment, or minimalist stories where simplified figures improve clarity. Never use merely because a renderer only supports stickmen.
- `documentary_motion_graphics`: evidence-led facts that are best communicated through maps, timelines, diagrams, labels, and restrained reconstructions.
- `hybrid`: combine a real scene reconstruction with maps, diagrams, archival-source cards, or symbolic inserts when a single style would weaken clarity.

The profile must include a short rationale. A story about a volcanic eruption should not become two stickmen standing beside a cone; it needs a location-appropriate landscape, volcano, ash plume, weather, settlement scale, and scene actions. A story about a shipwreck needs a ship, sea state, people, and sequential events. A regional legend needs its actual cultural setting, architecture, clothing, landscape, and mythic beings—not generic fantasy scenery.

## Research-to-visual pipeline

Before generating a storyboard, extract a scene bible:

1. **Place:** named region, terrain, climate, vegetation, architecture, settlement pattern, and geography.
2. **Time:** historical period, technology level, materials, transport, clothing, tools, and lighting.
3. **Cast:** roles, approximate age range where relevant, clothing, silhouette, relationships, emotional state, and stable character IDs.
4. **Objects:** story-critical props, vehicles, structures, symbols, and their condition.
5. **Event sequence:** the physical action in chronological order, including cause and visible consequence.
6. **Evidence status:** documented detail, disputed detail, oral tradition, myth, or fictional dramatization. Do not invent historical specifics and present them as verified.
7. **Visual treatment:** selected medium, palette, lighting, camera language, and what must remain consistent.

For real tragedies, keep depictions non-graphic and dignified. Show the place, conditions, rescue/response, aftermath, memorial, or human impact where appropriate. Do not invent victims, identifiable real people, casualty figures, motives, or sensationalized scenes. Use explicit labels such as “dramatised reconstruction” when a generated scene could be mistaken for authentic footage.

## Per-shot contract

Each scene must carry structured fields, not only a vague prompt:

- `visual_mode`, `location_id`, `time_period`, `character_ids`, `prop_ids`
- `establishing_visual`: what is visible in the opening frame
- `action_sequence`: ordered, physically filmable actions with actor, verb, target, and result
- `character_performance`: pose, facial expression, gaze, gesture, and emotional change
- `environment_motion`: water, smoke, fire, rain, foliage, crowd, machinery, debris, etc. when relevant
- `camera`: shot size, angle, movement, focus target, and transition
- `continuity`: required assets and state carried from the prior shot
- `source_basis`: research claims supporting historical or geographic details
- `negative_constraints`: details that must not appear

A scene is not production-ready if its action sequence only says “stands”, “looks”, “points”, or “moves camera” when the narration describes a consequential event.

## Character and action animation

Use actual rigs and animated scene objects. Characters must perform the verbs in the script: run, carry, fall safely, climb, row, flee, rescue, build, fight only where editorially justified, embrace, search, point, react, or operate relevant objects. Use keyframed body motion, articulated limbs, facial poses, gaze targets, hand-object interaction, and clear staging. Environment and props must also react: doors open, boats pitch, trees bend, water rises, smoke travels, structures change state, lights fail, and objects move when the story requires it.

Preserve character IDs, proportions, outfits, materials, and props across shots. Reuse the same rig and asset definitions; do not randomly redesign a character between cuts.

## Hook and pacing

The first 0–3 seconds must show a striking, context-accurate action or consequence that creates a question. Do not begin with a logo, greeting, static title card, or generic character posing. The narration must add a curiosity gap without distorting facts. Match the first visual to the specific story: a collapsing bridge, an approaching storm, a creature emerging from stone, a stranded ship, a mysterious artifact, or another event actually relevant to the topic.

## Renderer requirements

- Blender should receive the structured scene bible and shot contracts, not just captions and free-form action strings.
- Build/select assets from the visual profile. A stickman rig may be instantiated only when the selected profile permits it.
- Replace the generic fixed stage/portal/house setup with scene-specific environments and props.
- Animate the described action sequence and environment motion across each shot; do not apply the same walk cycle to every scene.
- Support per-shot camera blocking and shot transitions.
- Keep documentary maps/timelines legible and sourced; do not fake archival material.
- Keep local/self-hosted rendering as the baseline. No paid video-generation API dependency.

## Automated visual QC

Reject or request regeneration of a shot when:
- the rendered subject does not match the story's place, era, or region;
- the scene contains generic stickmen when another visual mode was selected;
- the key action from the narration is absent or replaced by idle posing;
- required characters, props, or environmental changes are missing;
- character identity or costume changes unexpectedly between shots;
- a tragedy is graphic, exploitative, or falsely presented as authentic footage;
- the first three seconds contain no story-specific visual hook.

QC should compare the scene contract with the rendered shot and report the exact missing action/assets. A successful MP4 render alone is not proof of visual correctness.

## Acceptance examples

- **Mont Saint-Michel / stone island creature fiction:** depict the tidal island, abbey silhouette, stone texture, scale, and the giant stone creature physically moving the island/landmass as the story specifies. Use a cinematic 3D creature and environment, not generic stickmen. Clearly label fictional elements.
- **A regional Indonesian tragedy:** show the correct region's terrain, settlement/architecture, period-appropriate objects and clothing, and the documented sequence of events through respectful non-graphic reconstruction. Use maps/timelines for facts that cannot responsibly be staged.
- **A forest survival story:** show the actual forest type, weather, terrain, human movement, shelter/fire/water interactions, and changing environmental conditions.
- **A simple social experiment:** stickman may be appropriate if it makes the reactions clearer; animate distinct characters actually noticing, hesitating, helping, refusing, and responding.

## Definition of done

Generate at least three different sample episodes from different categories and prove that the director chooses different visual modes and that the rendered scenes visibly depict their distinct actions and environments. Include rendered preview artifacts and automated QC reports. Do not mark this feature complete based only on prompt text, dashboard UI, or a passing TypeScript build.
