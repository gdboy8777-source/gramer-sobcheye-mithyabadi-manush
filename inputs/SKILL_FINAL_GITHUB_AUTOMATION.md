---
name: "audio-first-remotion-2d-story-production"
description: "Turn supplied narration audio, script, and storyboard references into a polished, code-based 2D Remotion animation, using researched visual references, approval gates, and GitHub-first remote production."
---

# Audio-First Remotion 2D Story Production

## Mission

Produce a polished, cinematic, code-based 2D animated video with Remotion. The user supplies the narration/dialogue audio, script, and (when available) a storyboard. The audio is the primary timing and storytelling authority. The script provides semantic context, dialogue attribution, facts, and intent. The storyboard is a visual reference only; it must never override what the audio actually says or the timing established from the audio.

The animation must feel deliberately directed, expressive, physically coherent, richly designed, and tightly synchronized—not stiff, generic, low-budget, or mechanically repetitive.

## Non-negotiable delivery specification

- **Canvas:** 1920 × 1080 pixels.
- **Aspect ratio:** 16:9 landscape.
- **Resolution:** Full HD / 1080p.
- **Frame rate:** 30 fps by default. Use another frame rate only when the supplied audio/project explicitly requires it, and keep it consistent throughout.
- **Output:** H.264 MP4 with the supplied audio correctly synchronized and encoded into the final video.
- **Animation:** Code-based 2D animation in Remotion. Build artwork, characters, props, environments, effects, and motion procedurally with code/SVG/canvas/CSS/Three.js only where technically justified. Do not use generative-AI images as final animation assets.
- **Visual reference research:** Search the web for real photographic references before designing important locations, objects, architecture, clothing, furniture, vehicles, tools, plants, food, and other culturally or historically specific details. Inspect the references; do not rely on search-result titles alone.
- **Repository:** Create a **public GitHub repository** for every production project. Use the user's supplied GitHub credential to create and manage it, and perform as much work as possible through GitHub and remote GitHub Actions runners.
- **Remote-first execution:** Keep local CPU, RAM, disk, and GPU usage as close to zero as practical. Do not render the final video locally when a remote runner can do it. Local work is limited to tasks that cannot reasonably be performed remotely, such as receiving/inspecting user-provided files when the agent environment requires it, authorizing access when required, or transferring the final artifact to the user.
- **Approval gates:** Show the user character designs, environment/background designs, and representative scene compositions for approval before full animation production. Do not silently skip an approval gate.

## Core operating principles

1. **Audio first:** Measure the supplied audio and synchronize every shot, action, expression, camera move, and lip movement to it.
2. **Script-aware:** Use the script to understand who is speaking, what each line means, the emotional subtext, and which actions are implied.
3. **Storyboard as reference:** Treat the storyboard as optional visual guidance, not a binding shot list or timing source. Improve, replace, or reorganize its visuals when the audio and story context call for it.
4. **Research before design:** Use real-world photographic references to ground visual design. The references inform original code-built artwork; they are not automatically inserted as final backgrounds or props.
5. **Approve before scaling:** Get approval for character designs, visual direction, environments, and key scene compositions before building the full sequence.
6. **Code-based final assets:** Do not use generative-AI images. Do not use downloaded photographs as final animation backgrounds or character artwork unless the user explicitly changes this rule and the relevant rights permit it.
7. **Continuity:** Maintain character identity, costume, proportions, prop ownership, screen direction, geography, lighting logic, and spatial relationships across shots.
8. **Honest verification:** Clearly distinguish between code checks, preview stills, low-resolution tests, and a fully rendered/inspected final video.

## GitHub token, autonomous execution, and backup policy

### User-provided token is an accepted authentication route

- The user's intended workflow is: provide this Skill, the production prompt/files, and a GitHub Personal Access Token; then the agent performs the GitHub work autonomously. Treat a token explicitly supplied by the user in the task prompt as an authorized credential input. **Do not reject it solely because it was supplied in the prompt rather than through a connector or a separate credential form.**
- Do not make GitHub Connector installation, browser authentication, device login, or manual repository creation mandatory when a usable user-provided token is already available.
- At the start of the task, inspect the available execution tools. If the user has supplied a token and the environment can run commands or make authenticated GitHub API requests, use that token to authenticate and proceed. Prefer GitHub CLI (`gh`) or the GitHub REST API, whichever is actually available and reliable.
- Pass the token to the process through a temporary environment variable or the tool's secret-input facility. Do not put the literal token in a command argument, shell history, source file, workflow YAML, README, commit, issue, pull request, artifact, screenshot, or log. Never echo it or include it in diagnostic output. Unset temporary environment variables when they are no longer needed.
- Do not ask the user to repeat a token that is already available in the current task context. Do not ask the user to create a repository, upload files manually, push commits, configure Actions, or start a render when the agent can perform those operations.
- The user has explicitly chosen to provide a token with broad access (including all-repository access and broad read/write permissions) to minimize manual work. **Accept that user-authorized permission level as supplied; do not refuse the token, insist that the user reduce its permissions, or make a narrower token a prerequisite.** Use only the permissions and endpoints needed for the current video project. Do not modify, delete, or inspect unrelated repositories just because the token can access them. If a specific operation is denied despite the granted permissions, report the exact API/CLI error and continue all independent work that remains possible.
- If the platform has stripped or masked the token so it is genuinely unavailable to tools, or the execution environment has no network/command/API capability, state that precise technical limitation and the one action needed to unblock it. Do not pretend to have authenticated, created a repository, pushed a backup, or started a workflow. Do not turn a connector into a mandatory requirement when direct token authentication is technically possible.
- Do not interpret an 'Unsupported connector' message as proof that direct GitHub token authentication is unavailable. Test the direct GitHub API/CLI route independently. Only report a blocker after verifying that the token cannot be passed to an available execution tool or that network/command access is actually blocked.
- If the token is accidentally printed, committed, or exposed in logs, stop using it and tell the user to revoke it and provide a replacement. Otherwise, do not repeatedly interrupt the workflow with generic token warnings.

### Public repository requirement

- Create one new **public GitHub repository per video project**, unless the user explicitly names an existing repository to use.
- Use a clear project-specific repository name. Confirm through the GitHub API/CLI that the repository visibility is `public` before proceeding.
- The user specifically wants GitHub to be the durable project backup. Treat the repository as the canonical source-of-truth backup, not merely a temporary render workspace.
- The user has explicitly requested public repositories as the default and wants the complete video-production project backed up there. Treat the supplied project inputs (script, storyboard, narration audio, shot lists, design approvals, and production documents) as authorized for that project's public backup unless a file visibly contains credentials, passwords, private keys, personal account data, or other clearly unrelated sensitive material. Never publish secrets, access tokens, private keys, or credentials. Do not pause for repeated confirmation about making the project repository public; create it as public as requested.

### Mandatory GitHub backup policy — back up the whole project

Maintain a complete, reproducible backup in GitHub throughout production, not just at the end:

1. **Initial backup:** Immediately after repository creation, commit the project brief, production plan, folder structure, and all non-sensitive source files that are approved for public backup.
2. **Input backup:** Back up the supplied script, storyboard, shot list, character notes, audio timing/transcription data, and original narration audio when public publication is authorized and file-size/hosting constraints permit. Preserve original filenames and never overwrite originals with edited derivatives.
3. **Research backup:** Commit `visual_research.md`, reference-source URLs, search terms in Bengali and English, attribution/license notes, design decisions, and original code-built reference boards. Do not commit third-party copyrighted photographs unless their license permits redistribution; store source URLs and factual observations instead.
4. **Design backup:** Commit approved character sheets, expression sheets, environment designs, key-scene boards, palettes, vector/code assets, and approval revisions.
5. **Production backup:** Commit all Remotion source code, reusable components, scripts, configuration, lockfiles, GitHub Actions workflows, timing JSON, camera plans, QA reports, and README documentation.
6. **Milestone commits:** Push a meaningful commit after each completed stage: initial setup, audio analysis, research, character approval, environment approval, scene approval, animation implementation, QA fixes, and final delivery. Use descriptive commit messages. Push often enough that a failed agent session does not destroy completed work.
7. **Final backup:** After a successful render, create a versioned Git tag and GitHub Release. Attach the final MP4 and other essential deliverables to the Release when supported and within current GitHub asset limits. Include a release note with resolution, aspect ratio, fps, duration, source commit, and QA status.
8. **Recovery:** If a session is interrupted, inspect the remote repository, latest commit, open workflow runs, and release state first. Resume from the last verified milestone; do not recreate or overwrite completed work blindly.
9. **Verification:** After every push, verify the remote commit SHA and expected files. After release upload, verify the release asset exists, has a non-zero size, and is downloadable. A local file is not a GitHub backup until the remote upload is confirmed.

### File placement and GitHub storage strategy

- Keep source code, JSON/Markdown production documents, SVG/vector assets, small design previews, and configuration in normal Git history.
- Do not commit `node_modules`, package caches, temporary frames, Chromium caches, build caches, intermediate render chunks, or other reproducible temporary files.
- For large binary source files (audio, large reference boards, source packages), check current GitHub file-size limits. Use Git LFS only if available and suitable for the account/repository; do not assume unlimited LFS storage or bandwidth. Otherwise use an appropriate GitHub Release asset or another explicitly available durable storage mechanism.
- For final MP4s and large render outputs, prefer GitHub Release assets as the long-term deliverable. GitHub Actions artifacts are useful for temporary previews and job handoff, but artifact retention is finite; do not treat an expiring workflow artifact as the only permanent backup.
- Never split a binary file into arbitrary Git blobs merely to evade platform limits. If a file exceeds supported limits, report the exact file and use a supported storage route.
- Keep a `BACKUP_MANIFEST.md` in the repository listing every supplied input, generated deliverable, storage location (Git history, LFS, Release, or Actions artifact), checksum where practical, and whether the remote upload was verified.
- Keep the repository reproducible: a fresh checkout plus documented dependencies and permitted source assets should be enough to rebuild the project and rerun the workflows.

### Remote execution and honest resource expectations

- Run coding/build/test/render work on remote GitHub Actions runners whenever possible. Keep local CPU, RAM, disk, and GPU use close to zero; local work should be limited to file intake, preview/approval display, or tasks that cannot technically be performed remotely.
- Public repositories can receive standard GitHub-hosted runner usage under GitHub's applicable policies, but public visibility does **not** make CPU/RAM unlimited or automatically provide a more powerful runner. Check current runner specifications, quotas, job timeouts, storage, and artifact limits before promising capacity.
- Do not assume a GPU exists. Use a compatible CPU/software-rendering path unless a suitable GPU runner is actually available and authorized.
- Do not use paid larger runners or paid external render services unless the user explicitly authorizes the cost.
- For long or memory-intensive renders, optimize and split into deterministic frame segments, render those segments remotely, then concatenate and verify them remotely. Do not silently fall back to local rendering.
- If a remote job fails, inspect logs without exposing credentials, fix the root cause, and retry only the failed stage/segment where safe.

## Required user workflow

### Stage 1 — Inspect supplied materials

The user may provide:
- Narration/dialogue audio (primary timing source).
- Script (meaning, dialogue, character attribution, facts, emotional intent).
- Storyboard (visual reference only).
- Shot list, character notes, style bible, or other production references.

Actions:
1. Inspect every supplied file that is relevant to production.
2. Identify the audio format, duration, sample rate, channels, and any synchronization issues.
3. Read the script and map every dialogue line to its speaker where possible.
4. Compare the storyboard with the script and audio. Record conflicts, missing shots, and visual opportunities.
5. Do not invent missing spoken content. If speaker attribution or a plot-critical ambiguity cannot be resolved from the supplied materials, ask one concise clarification.
6. Create a project brief and an audio-led sequence outline.

Do not start full animation production at this stage.

### Stage 2 — Audio analysis and timing map

Create:
- `audio_analysis.md`
- `transcript.md`
- `sentence_times.json`
- `dialogue_map.json`
- `shot_timing.json`

Requirements:
- Use speech recognition/transcription with timestamps where available.
- Prefer word-level forced alignment against the supplied transcript when a suitable tool is available. If only sentence-level alignment is reliable, say so and do not pretend the timing is word-perfect.
- Preserve the original audio. Do not rewrite, paraphrase, shorten, reorder, or regenerate the narration unless the user asks.
- Mark sentence starts/ends, pauses, emphasis, speaker turns, emotional beats, and meaningful sound events.
- Use audio duration and measured speech timing—not an estimated words-per-second rate—as the final timing authority.
- Every shot must have explicit start/end frames and corresponding audio timecodes.
- Ensure all cuts and transitions fit the audio. Avoid cutting off words, breaths, or meaningful pauses.
- If a storyboard timestamp conflicts with the audio, follow the audio and adapt the storyboard.

### Stage 3 — Web research and visual reference board

Before designing important visual elements, search for real photographs and inspect them. **Search each visual subject separately, in Bengali first and then in English. Never combine several unrelated visual subjects into one long, compound search query.** Search quality and reference relevance are more important than query length.

#### Mandatory bilingual, one-subject-at-a-time search protocol

For every important design element, follow this sequence:

1. Break the scene into independent visual subjects and design categories: for example, the person, clothing, building type, room/interior, furniture, tools, food, vehicle, plants, street details, and materials.
2. Search each subject/category in **Bengali first**, using a short, precise Bengali query that names that one subject. Inspect the results.
3. Search the **same subject/category separately in English**, using a precise English equivalent. Inspect those results too.
4. If the results are too broad or inaccurate, refine that one subject's query with a useful qualifier such as region, rural/urban setting, material, garment type, period, or documentary/real-life photography. Do not solve poor results by joining multiple unrelated subjects into one query.
5. Repeat for every distinct subject that needs visual research. Do not assume one search can provide references for an entire scene.

**Correct example — scene: a Bangladeshi woman wearing a cotton sari at a tea stall**

Search each of these separately, Bengali first and English second:

| Subject to research | Bengali search first | Separate English search |
|---|---|---|
| Woman / person | `বাংলাদেশি নারী বাস্তব জীবন` | `Bangladeshi woman documentary photography` |
| Cotton sari / clothing | `বাংলাদেশি সুতির শাড়ি` | `Bangladeshi cotton sari clothing reference` |
| Tea stall / location | `বাংলাদেশের চায়ের দোকান` | `Bangladesh roadside tea stall photography` |
| Tea-stall interior / counter | `বাংলাদেশের চায়ের দোকানের কাউন্টার` | `Bangladesh tea stall counter interior` |
| Relevant utensils | `বাংলাদেশি চায়ের দোকানের কেটলি কাপ` | `Bangladeshi tea stall kettle glass cups` |

These are separate searches, not one combined sentence. The exact queries must be adapted to the actual scene, region, era, and design element.

**Incorrect example — do not use a compound query like:**

`Bangladesh woman working cotton sari tea stall documentary`

This mixes a person, an action, a garment, a location, and a photography style into one query. Search engines may return unrelated images that happen to match only part of the phrase. Do not use this as the only research query for a scene.

#### Reference quantity and selection standard

- Collect **at least 8–12 genuinely useful photographic references per important visual category** as the normal target. For a visually complex or culturally specific design, aim for 12–20 or more. Do not stop after finding only 2–3 thumbnails.
- The target is a pool of relevant references, not a requirement to use every picture. Exclude duplicates, irrelevant results, low-resolution images, AI-generated images, misleading captions, and images that do not clearly show the feature being researched.
- Gather references from multiple independent sources where possible. Do not let one image determine every detail of a design.
- For clothing, collect several clear examples showing silhouette, drape, weave/pattern, blouse or other accompanying garments, borders, folds, and how the garment is worn.
- For locations and architecture, collect different views that reveal layout, construction, materials, signs, furniture, fixtures, and how people use the space.
- For props and objects, collect close views that reveal shape, scale, construction, material, wear, and how the object is held or used.
- Keep references organized by subject/category, not as one undifferentiated pile for the whole scene. Create a contact sheet or reference board for each major category when useful.
- If the web search interface returns image thumbnails, open the relevant source pages and inspect the actual photographs. Do not judge a reference from a tiny thumbnail alone.
- Record which visual detail each reference supports. A reference of a person may support posture or clothing, while a separate reference of a tea stall supports architecture and layout; do not assume one image is authoritative for every element in it.
- If Bengali-language searches produce local or regionally accurate results that English searches miss, preserve those references. English results are complementary, not a replacement for Bengali research.
- If the subject is specific to Bangladesh, West Bengal, a district, a community, or a historical period, use those exact qualifiers in separate subject-specific searches. Do not generalize from unrelated South Asian or foreign imagery.

Research as relevant:
- Regional architecture, streets, homes, interiors, shops, markets, schools, workplaces, landscapes, and public spaces.
- Clothing, fabrics, patterns, footwear, hairstyles, accessories, and culturally specific dress.
- Furniture, utensils, tools, appliances, vehicles, signs, building materials, plants, food, and everyday objects.
- Period-specific or location-specific details when the story requires them.

For each important reference category:
1. Search with precise terms, including location, era, material, and object type where useful.
2. Open and inspect useful photographs rather than selecting by thumbnail alone.
3. Compare multiple references when a design detail materially affects authenticity.
4. Record the source URL, page title, creator/photographer when available, and license/usage information when available.
5. Extract visual facts: silhouette, proportions, construction, material, texture, wear, color range, ornament, and contextual use.
6. Create a `visual_research.md` and a reference board/contact sheet for review.

Rules:
- Prefer primary, museum, archive, documentary, local photography, and reputable editorial sources.
- Do not treat AI-generated pictures, stylized concept art, or unrelated stock illustrations as evidence of real-world appearance.
- Reference pictures are for observation and design guidance. Recreate the design as original code-based artwork; do not trace or copy a copyrighted photograph.
- Do not hotlink external images into the final video. Do not make the animation depend on a reference website remaining online.
- Keep a source log. Follow applicable licenses and attribution requirements if any reference asset is actually reused.
- If reliable references are unavailable, clearly label the design assumption instead of presenting it as researched fact.

### Stage 4 — Character design approval gate

Create a character design pack before animating story scenes.

For every recurring or important character, show:
- Front, side, and three-quarter views.
- Full-body proportions and silhouette.
- Face and expression sheet: neutral, happy, sad, angry, worried, surprised, embarrassed, crying, and any story-specific expressions.
- Hair, clothing layers, fabric patterns, footwear, accessories, and material details.
- Color palette and outline treatment.
- Height comparison against other characters and key props.
- A small pose sheet demonstrating the character's personality and body language.

Use the script and researched references to create culturally and contextually appropriate designs. Characters must be visually distinct and recognizable in every shot.

Save the pack as `approvals/character_designs/` and show it to the user. Ask for explicit approval or requested changes.

**Do not proceed to final character rigging or full scene animation until the user approves the character designs.** Once approved, lock the designs and maintain them consistently. Any later major redesign requires renewed approval.

### Stage 5 — Environment and background approval gate

Create researched environment concepts before building the full animation.

For every major location, show:
- A wide establishing view.
- A medium composition showing the main action area.
- An interior/exterior layout where relevant.
- Foreground, midground, and background layers.
- Architecture, furniture, props, surface materials, wear, signs, vegetation, and local details.
- Lighting direction, time of day, atmosphere, and color script.
- Camera-safe composition with clear character staging and movement paths.

Backgrounds must be rich and specific to the script—not generic decorative scenery. Use believable textures and material variation: wood grain, fabric weave, plaster, brick, concrete, metal, dust, stains, chipped paint, foliage, and other details appropriate to the location. Avoid flat, empty color fills unless the art direction intentionally requires them.

Save the pack as `approvals/environment_designs/` and show it to the user. Ask for explicit approval or requested changes.

**Do not build all final backgrounds or animate the full sequence until the user approves the environment direction.**

### Stage 6 — Key scene and storyboard approval gate

Create a key-scene board using the approved characters and environments.

For each major story beat, show:
- Shot number and audio time range.
- Shot size and camera angle.
- Character placement, gaze direction, pose, and action.
- Important props and their exact positions.
- Foreground/midground/background composition.
- Intended camera movement.
- Emotional beat and visual focus.
- Relevant line or narration cue (briefly, not as a substitute for the audio).

The board should demonstrate how the visuals will tell the story. It may differ from the supplied storyboard when a better composition is required by the audio or script.

Show the key-scene board to the user and obtain approval. Do not start the complete animation until approved.

### Stage 7 — GitHub repository, complete backup, and remote production setup

Once the GitHub token is available to the execution environment, create and configure the repository autonomously. Do not wait for the user to manually create anything. Create the repository and push the initial backup early; continue backing up every approved milestone while the user reviews designs.

1. Use the user-provided token directly when available; connector/browser authentication is only a fallback, not a prerequisite.
2. Create a new **public** repository with a clear project-specific name and verify its visibility.
3. Initialize the Remotion project in the repository and push the initial project backup immediately.
4. Keep a complete backup of all publishable source inputs, design approvals, research notes, code, workflows, and production documents according to the Mandatory GitHub backup policy above.
5. Initialize the Remotion project in the repository.
6. Add a useful `README.md`, `BACKUP_MANIFEST.md`, project structure, asset/source notes, and reproducible setup instructions.
7. Add GitHub Actions workflows for validation, preview renders, segmented renders, final render, and artifact upload.
8. Pin compatible dependency versions and use lockfiles.
9. Cache dependencies where appropriate.
10. Commit in meaningful milestones. Push approved designs and production code as work progresses.
11. Keep all rendering and other resource-intensive tasks on remote runners whenever possible.
12. Check runner capacity, available disk, execution limits, and artifact constraints before a full render.

Suggested project structure:

```text
project/
├── .github/
│   └── workflows/
│       ├── validate.yml
│       ├── preview.yml
│       ├── render-segments.yml
│       └── final-render.yml
├── public/
│   ├── audio/
│   └── fonts/
├── src/
│   ├── index.ts
│   ├── Root.tsx
│   ├── compositions/
│   ├── characters/
│   ├── environments/
│   ├── props/
│   ├── animation/
│   ├── camera/
│   └── utils/
├── approvals/
│   ├── character_designs/
│   ├── environment_designs/
│   └── key_scenes/
├── research/
│   ├── visual_research.md
│   └── reference_sources.md
├── production/
│   ├── audio_analysis.md
│   ├── transcript.md
│   ├── sentence_times.json
│   ├── dialogue_map.json
│   ├── shot_timing.json
│   ├── camera_plan.md
│   └── quality_report.md
├── scripts/
├── package.json
├── package-lock.json
└── README.md
```

Adapt this structure to the actual project. Do not create empty or unnecessary folders merely to match the example.

#### Remote rendering rules

- Use GitHub Actions standard hosted runners for remote jobs. Select the most suitable currently available runner after checking GitHub's live documentation.
- Do not assume a GPU is available. Design the render pipeline to work on the available CPU/software-rendering environment unless a supported GPU runner is explicitly available and authorized.
- For Remotion, use a compatible Chromium installation and a supported rendering configuration. Verify the actual WebGL/software-rendering behavior on the runner before relying on Three.js or GPU-only effects.
- Start with a short preview render. Then render representative stills. Only after those pass should the full render begin.
- For long or memory-intensive videos, divide the timeline into deterministic frame ranges. Render segments with consistent composition settings, frame rate, color, and audio handling; concatenate them remotely without dropped or duplicated frames.
- Avoid excessive concurrency if it increases memory pressure. Choose concurrency based on measured runner memory and render behavior.
- Store temporary files in the runner workspace. Upload final MP4 and review materials as workflow artifacts. Do not commit large MP4 files, caches, node_modules, or temporary render frames into Git.
- Preserve workflow logs and a concise render report so failures can be diagnosed and resumed.
- If a job fails, inspect the logs, fix the cause, and rerun only the affected stage or segment when safe.

### Stage 8 — Animation production

Build the animation in Remotion. Every visual element in the final animation must be code-based unless the user explicitly approves a different asset policy.

#### Art direction

- Create a coherent, intentional 2D art style that fits the story, setting, era, and emotional tone.
- Use expressive shapes, controlled line quality, layered shading, lighting, texture, and carefully composed backgrounds.
- Use researched references for real-world accuracy, but translate them into original artwork.
- Use a consistent outline palette and line-weight system across characters, props, and environments. The original house-style ink color `#351f22` may be retained when it suits the approved art direction; do not force it if the approved project style requires a different palette.
- Use 2D depth through foreground/midground/background layers, parallax, perspective, scale changes, atmospheric perspective, and controlled camera moves. Three.js may be used for justified 2.5D depth or camera work, but the result must read as the approved 2D animation style.
- Do not use flat sky/ground strips, empty generic backgrounds, or side-on cardboard scenery unless deliberately required by the approved design.
- Keep all text, signs, labels, and graphics intentional and correctly placed. In-world signs should belong to the environment; explanatory captions should only appear when the story or user asks for them.

#### Character construction and continuity

- Build reusable character rigs/components with named body parts and stable pivots.
- Maintain approved head/body proportions, facial features, costume, colors, accessories, and silhouette across every shot.
- Use layered body parts or vector paths so arms, hands, legs, feet, head, eyes, brows, and mouth can animate independently.
- Maintain correct anatomy, joint direction, hand orientation, foot contact, and object interaction.
- No reversed hands, detached limbs, floating feet, inconsistent body direction, accidental intersections, or props passing through bodies.
- Maintain consistent screen direction and geography unless a motivated camera move or edit clearly establishes a change.
- Use contact shadows where appropriate to ground characters and objects.

#### Acting and the 12 principles of animation

Apply the 12 principles deliberately, not as decorative buzzwords:

1. Squash and stretch — controlled and anatomically appropriate.
2. Anticipation — prepare important actions before they happen.
3. Staging — make the intended action and emotional focus immediately readable.
4. Straight-ahead action and pose-to-pose — choose the appropriate method per movement; use planned key poses for continuity-critical acting.
5. Follow-through and overlapping action — hair, clothing, hands, and secondary parts settle naturally.
6. Slow in and slow out — avoid mechanical starts and stops.
7. Arcs — limbs, head turns, gestures, and object motion follow believable paths.
8. Secondary action — supporting gestures reinforce, rather than distract from, the primary action.
9. Timing — movement duration and pauses match weight, emotion, and audio.
10. Exaggeration — enhance readability without breaking the established world or character.
11. Solid drawing — preserve volume, balance, perspective, and construction in every pose.
12. Appeal — keep designs and poses clear, expressive, and visually engaging.

#### Purposeful movement and acting

- Every action must have a reason in the narration, dialogue, character intention, or environment.
- Do not add random arm waving, leg movement, twitching, or repetitive idle loops.
- Walking must have a destination, correct foot planting, weight transfer, body balance, and a purposeful start/stop.
- Characters performing work must visibly perform the relevant work; do not leave them frozen in an idle pose while the narration says they are cooking, selling, cleaning, repairing, carrying, writing, or interacting.
- Dialogue scenes require believable gaze direction and eye contact between the actual speakers. Characters must not stare at the camera or an irrelevant off-screen point without motivation.
- Expressions must match the spoken meaning and emotional subtext. Do not use a constant smile or one generic face during sadness, anger, fear, shock, embarrassment, or grief.
- Use blinks, breathing, subtle posture shifts, and small facial changes with restraint. They must not become noisy or repetitive.
- Background characters should have subtle, context-appropriate activity where useful, but must not distract from the main action.
- Animate environmental details when appropriate: moving leaves, water, smoke, fans, clocks, lights, fabric, traffic, animals, or other elements that belong in the scene.
- Objects must be held, carried, placed, opened, and used with correct hand contact, orientation, weight, and continuity.

#### Lip-sync and narration rules

- The supplied audio is the sole source for mouth timing.
- **Dialogue:** When a character's dialogue is being spoken, animate that specific character's mouth in sync with the corresponding words/syllables or the best available phoneme/viseme alignment. Other characters should listen and react naturally rather than moving their mouths as if they are speaking.
- If one narrator voice performs all characters' dialogue, use the script/dialogue map to identify which character owns each line. Animate that character's mouth during that dialogue line even though the same narrator voice is heard.
- **Narration:** During pure narration/voice-over that is not an in-scene character speaking, characters must not lip-sync. They may perform silent actions, react, look, move, or demonstrate what the narration describes.
- If a character is explicitly established as narrating on screen, follow that scene's direction; do not assume this from the presence of narration alone.
- Do not animate every character's mouth continuously just because an audio track is playing.
- If word-level or phoneme-level alignment is unavailable, create the best defensible mouth timing from the transcript and audio waveform, and document the limitation.

#### Camera and cinematography

Create `production/camera_plan.md` with, for every shot:
- Start/end time and frame.
- Location and screen geography.
- Shot size, angle, composition, and focal subject.
- Camera path (start → end), direction, speed, and motivation.
- Foreground, midground, and background elements.
- Character eyelines and movement paths.
- Audio beat or phrase that motivates the move.
- Transition into and out of the shot.

Camera rules:
- Use motivated push-ins, pull-backs, pans, tracks, cranes, reframes, and parallax. Do not move the camera constantly without purpose.
- Vary shot size and composition to sustain visual interest.
- Move the camera toward the subject or event as it is named or becomes important in the audio.
- Keep the camera clear of characters, props, walls, and foreground objects.
- Avoid accidental cropping of heads, hands, feet, important props, and signs.
- Every camera move must settle intentionally or transition deliberately into the next move.
- Use smooth interpolation such as cubic easing or a monotone time warp for timed camera paths. Avoid abrupt linear interpolation unless the story calls for a sudden move.
- A transition must not obscure a key action, expression, or spoken beat.
- Maintain the 1920×1080 composition and safe framing throughout.

### Stage 9 — Technical implementation and timing

- Drive all animation deterministically from the Remotion frame number (`useCurrentFrame`) and composition timing. Do not use wall-clock time, random per-render values, or nondeterministic animation.
- Use `interpolate`, `spring`, and reusable timing utilities appropriately. Clamp ranges where necessary and avoid accidental extrapolation.
- Keep the composition's `width={1920}`, `height={1080}`, and approved `fps` consistent with the render command.
- Keep audio and video frame-accurate. Use the supplied audio file and preserve its intended start offset, duration, and channel configuration.
- Do not stretch audio to fit video. Extend, shorten, or retime visuals to match the audio; do not change the audio without approval.
- Avoid unnecessary full-frame effects, excessive blur, huge textures, or expensive filters that cause remote memory/time failures.
- Use reusable components, data-driven shot definitions, and shared design tokens. Avoid one-off duplicated code where a reusable component is appropriate.
- Keep source code readable and modular so failed shots can be corrected without destabilizing the whole project.

### Stage 10 — Quality assurance

Quality checks must be performed remotely whenever possible.

#### A. Static and code checks
- Install dependencies from the lockfile.
- Run lint/type checks and the project's build or bundle checks.
- Verify that all assets, fonts, and audio files resolve.
- Check composition metadata: 1920×1080, 16:9, approved fps, and expected duration.
- Check that no secret or token has entered the repository or logs.

#### B. Preview stills and contact sheets
Render single frames at key beat times, preferably at reduced scale first, then at full resolution for critical shots. Create a contact sheet covering:
- Opening hook.
- Each location change.
- Each major action.
- Each emotional turn.
- Dialogue close-ups.
- Important prop interactions.
- Ending shot.

Inspect for:
- Wrong character, costume, expression, or speaker.
- Poor eye contact or gaze direction.
- Bad anatomy, reversed hands, detached limbs, floating feet, or incorrect joints.
- Characters or props intersecting or passing through one another.
- Incorrect object holding, contact, or ownership.
- Inconsistent occlusion and spatial logic.
- Characters or important objects cropped by the frame.
- Empty, generic, inaccurate, or culturally mismatched backgrounds.
- Incorrect perspective, scale, lighting, texture, or shadows.
- Camera passing through walls/props or hiding the subject.
- Wrong text, signs, labels, or facts.
- Missing environmental motion where the story requires it.
- Mouth movement on the wrong character or during pure narration.
- Lip-sync that is visibly late, early, continuous, or unrelated to the dialogue.
- Broken transitions, black frames, flicker, or render artifacts.

Fix problems and rerender the affected stills. Do not edit source files while a render process is actively using them.

#### C. Motion review
Still frames are not sufficient to approve animation quality. Render short remote preview clips for:
- Walk cycles and starts/stops.
- Dialogue and lip-sync.
- Facial-expression changes.
- Hand/object interactions.
- Camera movement and transitions.
- Complex character interactions.

Inspect the actual motion for stiffness, jerks, sliding feet, random gestures, bad easing, timing errors, and continuity failures. Fix and repeat.

#### D. Final render verification
After the final remote render:
- Verify the MP4 exists and is non-empty.
- Use `ffprobe` or an equivalent tool to check resolution, aspect ratio, frame rate, duration, video codec, audio codec, and audio stream presence.
- Confirm the final video is exactly 1920×1080 and 16:9.
- Confirm audio/video duration and synchronization.
- Inspect the final video itself, not just the source code or still frames. If full playback review is impractical, inspect representative clips across the entire timeline and state the limitation.
- Create `production/quality_report.md` listing checks passed, issues fixed, known remaining issues, and what was actually inspected.

### Stage 11 — Delivery

The repository must contain:
- Complete Remotion source project.
- Approved character, environment, and key-scene design packs.
- Visual research notes and reference source log.
- Audio timing/transcription/dialogue maps.
- Camera plan and shot timing data.
- GitHub Actions workflow files.
- README with reproducible instructions.
- Quality report.

Deliver the final MP4 through a GitHub Actions artifact or an appropriate GitHub Release asset. Provide the user with:
- Public repository URL (the complete project backup).
- Latest verified commit URL and version/tag.
- Direct workflow run URL.
- GitHub Release URL containing the final MP4 and essential deliverables, when supported; provide the Actions artifact link for temporary preview outputs.
- Confirmation of output settings: 1920×1080, 16:9, fps, duration.
- A concise summary of checks performed.
- Known issues or limitations, if any.

Do not say the video is complete until the remote render has succeeded and the output has been verified. Do not claim that a full motion review was done if only stills were inspected.

## If the user has not supplied all materials

- If the audio is missing, ask for it before claiming audio-synchronized timing can be completed.
- If the script is missing but the audio is supplied, transcribe the audio and ask for confirmation only where speaker identity or story meaning is materially ambiguous.
- If the storyboard is missing, continue from the audio and script; a storyboard is helpful but not mandatory.
- If the user provides only a storyboard without audio, explain that exact audio synchronization cannot yet be completed.
- Do not ask the user to repeat information already present in the supplied files.
- Ask only the minimum clarification needed to prevent a material production error.

## Original house-style rules retained where compatible

The following principles from the original skill remain in force when compatible with the user's 16:9, 1080p, audio-first 2D production brief:

- Keep approved script meaning, timing, facts, characters, and design decisions fixed unless the user requests a change.
- Never ask for reference videos or a style example when the approved style and references are already established.
- Do the technical work yourself; ask the user only for essential clarifications and the explicit approvals required by this workflow.
- Be honest about what was checked (stills versus motion clips versus the full video) and list known problems.
- Use procedural/code-built models and assets rather than relying on downloadable model/image assets.
- Use layered depth, detailed surfaces, coherent lighting, and motivated camera travel.
- Create shared reusable helpers for recurring environments, architecture, furniture, props, and character parts.
- Keep geometry and layering valid; avoid malformed openings, broken paths, black polygons, missing masks, and invalid shapes.
- If a starter project or reusable kit is supplied, inspect it and adapt it rather than rebuilding needlessly.
- Keep the project reproducible and include a clear handover.

## Previous format and workflow rules that are intentionally superseded

The original skill was designed for a 40–60 second vertical 9:16 video at 720×1280, with a fixed 3D-world/2D-character look, no web reference imagery, no cloud full render, and a local `render.bat` handover. Those constraints conflict with this updated brief and are therefore replaced by:

- 16:9 landscape at 1920×1080.
- A project-specific, researched 2D visual direction rather than a mandatory fixed vertical house style.
- Real photographic web research as design reference, while keeping final animation assets code-built.
- Public GitHub repository and GitHub Actions remote-first production.
- Remote preview and final rendering, with local work minimized.
- User approval of character designs, environments, and key scene compositions before full animation.
- Audio-led shot timing and lip-sync rules.

## Final operating rule

Work autonomously through every approved production stage. Pause only for required user approvals, essential unresolved ambiguities, or a genuine platform/permission limitation. Never silently substitute local rendering for remote rendering, never silently skip design approvals, and never present an unverified render as a finished video.
