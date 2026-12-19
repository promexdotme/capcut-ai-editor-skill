# From a premise to an editable short

## Write for the ear

Ask your agent to draft a hook, a problem, a choice and a payoff. For example, the lighthouse fears the dark. The keeper suggests blinking hello. A fishing boat answers. The last image delivers the joke.

Already have a script? Try "Keep every spoken word. Split the script by speaker and turn stage directions into image prompts. Use the example.json schema. Save my-story.json and run the planner."

Run these commands from the repository. The first command needs only Python.

```powershell
python story.py example.json lighthouse
# Add your media as described below, then validate
python story.py example.json lighthouse --check
python edit.py lighthouse/plan.json
```

The [example](example.json) produces four WAV slots and four local SRT slots named 01 through 04. It uses shore.png, window.png twice, and sea.png. A repeated shot saves an image generation and keeps the conversation still. The script snapshot prevents accidental reuse after revisions. Use a new directory for a changed script or caption mode.

## Choose how to make the media

| Step | With an agent connector | With local files |
| --- | --- | --- |
| Voice | Ask a speech tool for one PCM WAV per line. Bind each alias to one consistent provider voice. | Record each line and save 01.wav, 02.wav and so on. |
| Illustration | Pass each unique shot prompt and an approved character reference to an image tool. | Supply your own PNG for each shot. |
| Subtitles | Send each WAV to a transcription tool with timestamps. Export one UTF-8 SRT per WAV. | Caption by ear or use a local transcriber. |

The agent needs access to each selected tool. Installing this skill does not provision accounts. Only send material you want processed. Review provider costs before running a batch. A built-in connector can save the files directly without the HTTP adapter.

## Optional speech API for developers

`--tts` is a client for a small HTTP contract. Point it at a trusted HTTPS endpoint you control or a compatible service. A provider with a different request format needs a bridge. The URL and bearer token come from the process environment, never the story. Set STORY_TTS_URL and STORY_TTS_TOKEN through your local secret manager.

```powershell
python story.py example.json lighthouse --tts
```

Each missing line makes one POST. Only the voice alias and spoken text leave the planner. The endpoint receives JSON such as

```json
{"voice":"keeper","text":"Try blinking hello."}
```

Return a successful response with raw PCM WAV file bytes including the RIFF header, up to 32 MB. The client rejects redirects. If the service fails, fix the error and rerun to skip saved WAVs. Check existing recordings before resuming. A timeout can still incur provider charges.

Here is the server-side mapping in Python pseudocode. Replace the speech client with your provider SDK, authenticate incoming requests and keep provider credentials on the server.

```python
def synthesize(body, speech_client, voice_ids):
    voice_id = voice_ids[body["voice"]]
    return speech_client.synthesize(text=body["text"], voice=voice_id, format="wav")
```

If your service returns base64, decode it inside the bridge. For raw PCM, wrap samples in a WAV using the actual sample rate, channels and bit depth. Renaming an MP3 will fail.

## Timing and handoff

Start each SRT clock at its own WAV. A 2.4 second recording with a 350 ms pause puts the next recording at 2.75 seconds. A local cue starting at 100 ms then appears at 2.85 seconds. Rebuild from the plan after reordering. Independent editor tracks do not stay linked automatically.

Use `--no-subs` on every planner invocation for a caption-free project. Run `--check` to measure total runtime and validate cue bounds. Listen for pronunciation, read captions at phone size and compare scene changes to speech. The check cannot judge those choices. For another language reuse the shot IDs and remeasure the translated recordings.

Follow [Write a draft](README.md#write-a-draft) with lighthouse/plan.json when ready. The planner never touches CapCut.
