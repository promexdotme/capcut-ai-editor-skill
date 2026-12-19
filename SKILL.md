---
name: capcut-ai-editor-skill
description: Assemble editable CapCut Desktop photo stories, narrated slideshows and vertical shorts from local PNG, WAV and optional per-clip SRT files. Use for scene timing, gentle zooms and blank draft assembly.
---

Read README.md for the plan format. Inventory user-selected media. Match each WAV to its local SRT by basename and select the illustration by narrative meaning. Resolve ambiguous matches with the user. Use one scene per WAV. Use hold on dialogue and precision shots, push for a discovery, pull for a reveal. Never invent subtitle timing.

Save plan.json beside the media. Run edit.py by its absolute skill path with the plan and no apply flag. Report duration, track counts and any mismatches. For assembly, identify the exact blank project the user created, confirm it is closed, and validate again with --draft. Only use --apply for an authorized write. Never bypass a refusal by clearing a project or fabricating app files. Report the backup path, ask for playback review when unavailable, and distinguish assembly from export.
