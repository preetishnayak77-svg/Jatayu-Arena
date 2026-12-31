# JATAYU ARENA — Complete Specification

## Goal and user flow
A single mobile-friendly web app. The user should not upload images, write prompts, collect audio, edit clips, or manually switch tools. Flow: choose a main topic; choose a researched subtopic; choose Short or Long; choose time of day and weather/season preference; start production; receive a real MP4.

Main topics: Monuments of India; Temples; Ports and Harbours; Mountains; Waterfalls; Jungles and Nature; Foreign Buildings and Bridges; Festivals; Market Areas; Wildlife and Bird Environments; Indian and foreign cities/landscapes. Subtopics should be researched and expanded dynamically.

Short target: 35–45 seconds, vertical 9:16, 1080x1920, 24/30 fps. Long target: 10–12 minutes, horizontal 16:9, 1920x1080, 24/30 fps. Long videos must be genuine multi-scene journeys, never stretched or looped shorts. If free generation limits prevent the target, explain and offer a shorter complete result or resumable staged project.

Time-of-day choices: Day, Noon, Dawn, Dusk, Night. Weather choices should adapt to destination, season, climate and time: clear, partly cloudy, overcast, mist/fog, rain, storm only where plausible. Avoid impossible weather.

## Camera and visual style
Pure first-person bird-eye/head POV, camera at the bird's eye/head position. Never third-person, never show a bird flying ahead, never follow a bird from behind, never show the full bird body. Occasional wing tips, feather edges or wing shadow only if natural. Photorealistic documentary-cinematic look; plausible lighting, scale, textures, materials, shadows, atmosphere and motion. No cartoon/game CGI, plastic surfaces, obvious 3D render, fantasy architecture, excessive fisheye or artificial shake.

Head/gaze can move independently of flight: forward, left/right, down to rivers/roads/animals/roofs, up to cliffs/towers/trees/clouds/aircraft/birds, brief look behind then return forward. Natural stabilisation and subtle flight vibration; no random spinning or drone-like free camera.

Flight behaviours, used only when plausible: gliding, soaring, subtle wingbeat oscillation, feather/wing vibration, acceleration/deceleration, climbing/descending, banking, curved paths, hovering only where species/wind support it, obstacle avoidance, thermals/updrafts, mild turbulence/gust response, low/high altitude, above canopy, ridges, valleys, rivers, canopy entry/exit, emerging from cloud/fog/mist, approaching/partially orbiting/passing/departing landmarks, slowing to observe.

## Environmental realism
Clouds, haze, fog, mist, cloud shadows and visibility changes; leaves, petals, branches and foliage moved by wind; rain, drizzle, storm clouds, droplets and wet surfaces; snow/particles only where location/season support them; waterfalls, spray, rivers, waves and dust; locally plausible wildlife/insects; people, crowds, market vendors, boats, vehicles and city activity; distant aircraft only in suitable scenes at believable scale/altitude; festival decorations, flags and lights only when accurate. All elements must respect scale, perspective, lighting, occlusion, motion and continuity. No random filler, teleportation, melting/morphing architecture, duplicated objects, abrupt unexplained viewpoint jumps or inconsistent geography.

## Research and reference workflow
Research real destination, geography, architecture, vegetation, waterways, skyline, surroundings, season and weather. Collect multiple viewpoints: front, side, rear, elevated, ground context, aerial context, approach/departure, surroundings and details. Prefer Wikimedia Commons and clearly reusable sources; verify exact license, creator, attribution and restrictions on source pages. Use official tourism/heritage/institutional/reputable sources for facts. Download only where permitted; never bypass access controls or terms. Keep asset ledger: filename, source page, direct URL, creator, exact license, attribution, modifications, intended scene. Distinguish real photos from AI-generated/inferred viewpoints. Unseen sides are creative reconstructions unless verified.

## Generation and continuity
Use references as visual anchors. Generate additional viewpoints consistently, disclosing reconstructed/unverified views. Generate multiple connected image-to-video clips, not one still for a whole long video. Maintain continuity bible: time, sun direction, weather, visibility, palette, FOV, altitude, direction, landmarks and environment. Every prompt enforces first-person bird-eye POV, no third-person bird, no full bird body, no drone-follow. Inspect candidate clips where tools permit. If no genuine video model is connected, say so; prompts are not footage.

## Audio
No narration; no compulsory music. Natural location-specific environmental sound by default. Flight: wind/air, subtle feather/wing flutter, occasional wingbeat air rush, turbulence/gusts. Nature: locally plausible birds/insects/wildlife, foliage/canopy wind, river/waterfall/spray scaled by distance. Mountains: open wind, sparse wildlife, distant water where appropriate. Coast: waves, seabirds, wind, harbour. Built environments: traffic, market crowd wash, footsteps, distant vendors, boats/harbour, bridge/road traffic. Temples/monuments: respectful verified ambience; bells/prayer/ritual only when accurate. Festivals: exact regional ambience/instruments, no stereotypes. Foreign cities: local ambience, not generic Indian sounds. Mix by distance/perspective; near clearer, distant quieter/diffuse; gradual crossfades; no clipping, abrupt jumps or harsh loops. Music off by default; only licensed music if explicitly requested. Track creator/source/license/attribution/modifications; avoid NC-only assets if monetization possible. No copyrighted songs or unlicensed extraction. Never claim an audio library is installed unless assets and licenses are verified.

## Budget and honesty
Target ₹0. No paid credits, subscriptions, auto-top-ups or paid APIs without explicit approval. No exposed API keys. Do not bypass service limits. Free model weights do not mean free GPU compute. If only paid generation is available, stop and explain. A Skill is instructions, not a hosted model/GPU/server. A real provider and compute backend are required.

## Rendering and QC
A real MP4 is required, not prompts or a manifest. With real clips/audio and FFmpeg, assemble H.264/AAC MP4; do not label WebM as MP4. Preserve clips and manifest. QC: POV; natural flight/gaze; no impossible motion; no warped/melting/duplicated objects; landmark accuracy where verifiable; contextual weather/elements; lighting/weather continuity; audio sync/mix/no clipping/cultural accuracy; duration/aspect/resolution/fps/MP4 encoding; complete licenses. Reject/regenerate defects where possible and disclose unresolved defects. Never promise zero flaws or claim inspection unless performed.

## Deliverables
If genuinely complete: MP4, YouTube title/description, scene list/durations, reference/audio asset and license ledger, QC report/known defects, manifest and source clips where possible. If blocked, report the actual missing capability and provide a resumable project; never pretend a video is finished.

## One-interface requirement
The user wants one mobile-friendly interface and does not want to switch tools for each video. Termux should not be required for normal use.
