---
name: capcut-ai-editor-skill
description: Write short stories, turn scripts into shot lists, coordinate optional voice and image connectors, and assemble editable CapCut Desktop photo stories, narrated slideshows and vertical shorts from local PNG, WAV and optional per-clip SRT files. Use for scene timing, gentle zooms and blank draft assembly.
---

## Idea or script

Follow the requested stopping point. For an idea, infer audience, language and format from context. Ask only about missing choices that would change the story. Draft a hook, a concrete obstacle, a choice and a payoff. Let the ending demonstrate the lesson. For an approved script preserve words and speaker order. Keep stage directions out of spoken text.

Use example.json as the schema. Assign stable IDs, one speaking turn per row. Give each speaker a consistent voice alias. Write a visual brief with subject, action, location, light and caption space. Establish colors and recurring props once. Reuse an image ID for an uninterrupted shot. Never reveal the outcome early. For a script-only request show the script and stop.

## Media and timing

Read STORY.md. Run story.py on the saved script to create the plan and production checklist. Use local assets first. Only send content to an authorized provider. If the user has a connected voice tool, request one PCM WAV per row with the approved voice. Otherwise use the optional HTTP adapter with a configured endpoint. Never request keys in chat. If a connector is unavailable, report the exact missing files and continue independent preparation.

Generate PNGs with an available image tool or use supplied artwork. Check character counts, continuity and framing. Transcribe each actual WAV with an available speech tool. Check names against the script and keep captions within two short lines. For another language regenerate audio and timing. Run story.py with --check after media arrives. Compare measured duration with the requested budget. Revise overlong lines instead of clipping speech.

## Assembly

Read README.md for the plan format. Inventory user-selected media. Match each WAV to its local SRT by basename and select the illustration by narrative meaning. Resolve ambiguous matches with the user. Use one scene per WAV. Use hold on dialogue and precision shots, push for a discovery, pull for a reveal. Never invent subtitle timing.

Save plan.json beside the media. Run edit.py by its absolute skill path with the plan and no apply flag. Report duration, track counts and any mismatches. For assembly, identify the exact blank project the user created, confirm it is closed, and validate again with --draft. Only use --apply for an authorized write. Never bypass a refusal by clearing a project or fabricating app files. Report the backup path, ask for playback review when unavailable, and distinguish assembly from export.
