# CapCut AI Editor Skill

Turn a folder of illustrations, narration and captions into an editable CapCut Desktop timeline. Ask an AI coding agent to plan the shots, or run the Python command directly. The editor runs locally without an API key.

## Start with a story

> Write a 30-second story about a lighthouse afraid of the dark. Give the keeper and the lighthouse different voices. Show me the script before generating media.

The skill can take a premise or your finished dialogue. The agent writes the story and directs the shots. Python turns the script into a production checklist and an edit plan. Bring your own recordings or connect a speech provider. **Planning and assembly run locally.** Hosted generation may require an account, API key and paid usage.

```powershell
python story.py example.json lighthouse
```

Open `lighthouse/shots.md` to see who speaks, what to illustrate and where to save each file. Follow the [story and connector guide](STORY.md) for voice generation, images, subtitles and a complete developer example.

## Try it in a minute

Use Python 3.10+ on Windows. Clone this repository and open a terminal there. For Codex, copy the repository folder as `~/.codex/skills/capcut-ai-editor-skill` and start a fresh session.

```powershell
python demo.py
python edit.py sample/plan.json
```

The demo creates a new sample folder with two color cards, silent WAVs and captions. It tests a disposable JSON fixture and leaves your projects alone. Expect five seconds and two segments per track. Use a fresh folder for a second run.

Try asking your agent, “Make a vertical photo story from these narrated scenes. Match captions by filename. Push in on the discovery, then show me the timing before writing.”

## Plan your own edit

Save plan.json above your media. Paths are relative to the plan. Each scene takes one PCM WAV and a PNG. A local UTF-8 SRT starts its clock at the beginning of that WAV. Reordering scenes moves their captions during compilation. Inside CapCut the tracks are independently editable.

```json
{"ratio":"9:16","scenes":[
  {"png":"1.png","wav":"1.wav","srt":"1.srt","pause_ms":500,"motion":"push"},
  {"png":"2.png","wav":"2.wav","motion":"pull"}
]}
```

Use 9:16, 16:9 or 1:1 at 30 fps. Each picture lasts through its WAV and optional pause. Sound ends before the pause. Motion defaults to hold. Push and pull change scale by 2.5%. Use numbered SRT blocks with standard millisecond timestamps. Overlaps and cues beyond their WAV fail validation.

## Write a draft

Create a blank project in CapCut Desktop, close the editor and locate its folder in your configured projects directory. Use a disposable project for your first test. Replace the example path below.

```powershell
python edit.py sample/plan.json --draft "D:/Projects/MyBlank"
python edit.py sample/plan.json --draft "D:/Projects/MyBlank" --apply
```

Only the second command writes. It copies the project to a separate backup, checks for concurrent draft changes and replaces draft_content.json atomically. Keep media in place. Open the project and check the first and last captions, scene cuts and framing before exporting. To undo, close CapCut and copy draft_content.json from the printed backup into the same project.

## How we used it

For illustrated fables we recorded each speaking turn separately, transcribed each recording, matched artwork to the story and used small zooms on discoveries. We reviewed the editable tracks in CapCut and reserved branding and transitions for finishing. This standalone edition simplifies the input to one image per recording. Reuse a PNG across adjacent lines for a longer hold.

This independent tool targets readable JSON drafts. CapCut versions vary. Encrypted or incompatible drafts are unsupported. The project list may show stale duration until the editor saves. The demo validates data only. This standalone release has not been tested for playback in the app. The optional speech adapter delegates synthesis to your provider. Image creation and transcription use your own tools. Effects and final export stay in CapCut.

[MIT license](LICENSE) · Created by [PROMEX](https://promex.me/opensource). CapCut is a trademark of its respective owner. No affiliation or endorsement.
