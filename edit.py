"""Assemble a blank CapCut Desktop draft from local media."""
import argparse, json, os, re, shutil, struct, tempfile, uuid, wave, zlib
from pathlib import Path


def png_dimensions(path):
    with open(path, 'rb') as f:
        h = f.read(24)
    if h[:8] != b'\x89PNG\r\n\x1a\n' or h[12:16] != b'IHDR':
        raise ValueError('Expected PNG')
    return struct.unpack('>II', h[16:])


def timestamp(s):
    h, m, sec, ms = map(int, re.fullmatch(r'(\d+):([0-5]\d):([0-5]\d)[,.](\d{3})', s).groups())
    return ((h*60+m)*60+sec)*1000000+ms*1000


def compile_plan(plan, draft_content):
    config = json.loads(plan.read_text(encoding='utf-8-sig'))
    def asset(name):
        path = (plan.parent/name).resolve(strict=True)
        if not path.is_file() or not path.is_relative_to(plan.parent):
            raise ValueError('Keep assets inside the plan folder')
        return path
    image_clips, audio_clips, srt_cues = [], [], []
    total_duration_us = 0
    for scene in config['scenes']:
        start = total_duration_us
        silence = scene.get('pause_ms', 0)
        if type(silence) is not int or silence < 0:
            raise ValueError('Invalid pause')
        wav = asset(scene['wav'])
        with wave.open(str(wav)) as w:
            duration = round(w.getnframes()*1000000/w.getframerate())
            if duration <= 0 or len(w.readframes(w.getnframes())) != w.getnframes()*w.getnchannels()*w.getsampwidth():
                raise ValueError('Empty or truncated WAV')
        audio_clips.append(dict(path=wav.as_posix(), start_us=start, duration_us=duration))
        total_duration_us += duration + silence*1000
        image_clips.append(dict(path=asset(scene['png']).as_posix(), start_us=start,
                                duration_us=total_duration_us-start))
        if scene.get('srt'):
            raw = asset(scene['srt']).read_text(encoding='utf-8-sig').strip()
            last = 0
            for block in re.split(r'\n[ \t]*\n+', raw):
                index, times, text = block.split('\n', 2)
                a, b = map(timestamp, times.split(' --> '))
                if not index.isdigit() or not text.strip() or not last <= a < b <= duration:
                    raise ValueError('Invalid or overlapping local caption')
                last = b
                srt_cues.append(dict(start_us=start+a, duration_us=b-a, text=text))
    if not image_clips:
        raise ValueError('No scenes')
    ratio = config.get('ratio', '9:16')
    width, height = {'9:16': (1080,1920), '16:9': (1920,1080), '1:1': (1080,1080)}[ratio]
    canvas_config = dict(width=width, height=height, ratio=ratio)
    # 3. Build Materials & Tracks
    materials = draft_content.get("materials", {})
    materials["videos"] = []
    materials["audios"] = []
    materials["texts"] = []

    video_segments = []
    for img in image_clips:
        image_width, image_height = png_dimensions(img["path"])
        mat_id = str(uuid.uuid4()).upper()
        seg_id = str(uuid.uuid4()).upper()
        materials["videos"].append({
            "id": mat_id,
            "type": "photo",
            "path": img["path"],
            "duration": 10800000000,
            "width": image_width,
            "height": image_height,
            "has_audio": False,
            "material_name": os.path.basename(img["path"])
        })
        video_segments.append({
            "id": seg_id,
            "material_id": mat_id,
            "source_timerange": {"start": 0, "duration": img["duration_us"]},
            "target_timerange": {"start": img["start_us"], "duration": img["duration_us"]},
            "render_timerange": {"start": 0, "duration": img["duration_us"]},
            "speed": 1.0,
            "visible": True,
            "volume": 1.0,
            "clip": {
                "alpha": 1.0,
                "flip": {"horizontal": False, "vertical": False},
                "rotation": 0.0,
                "scale": {"x": 1.0, "y": 1.0},
                "transform": {"x": 0.0, "y": 0.0}
            }
        })

    audio_segments = []
    for aud in audio_clips:
        mat_id = str(uuid.uuid4()).upper()
        seg_id = str(uuid.uuid4()).upper()
        materials["audios"].append({
            "id": mat_id,
            "type": "extract_music",
            "name": os.path.basename(aud["path"]),
            "path": aud["path"],
            "duration": aud["duration_us"]
        })
        audio_segments.append({
            "id": seg_id,
            "material_id": mat_id,
            "source_timerange": {"start": 0, "duration": aud["duration_us"]},
            "target_timerange": {"start": aud["start_us"], "duration": aud["duration_us"]},
            "render_timerange": {"start": 0, "duration": aud["duration_us"]},
            "speed": 1.0,
            "visible": True,
            "volume": 1.0
        })

    text_segments = []
    for cue in srt_cues:
        mat_id = str(uuid.uuid4()).upper()
        seg_id = str(uuid.uuid4()).upper()
        content_obj = {
            "styles": [
                {
                    "fill": {
                        "alpha": 1.0,
                        "content": {
                            "render_type": "solid",
                            "solid": {"alpha": 1.0, "color": [1.0, 0.98, 0.90]}
                        }
                    },
                    "range": [0, len(cue["text"])],
                    "size": 5.0,
                    "useLetterColor": True
                }
            ],
            "text": cue["text"]
        }
        materials["texts"].append({
            "id": mat_id,
            "type": "subtitle",
            "content": json.dumps(content_obj, ensure_ascii=False),
            "border_alpha": 1.0,
            "border_color": "#2A1810",
            "border_width": 4.0,
            "has_shadow": True,
            "shadow_alpha": 0.45,
            "shadow_distance": 5.0,
            "shadow_smoothing": 20.0,
            "alignment": 1,
            "font_size": 5.0
        })
        text_segments.append({
            "id": seg_id,
            "material_id": mat_id,
            "source_timerange": {"start": 0, "duration": cue["duration_us"]},
            "target_timerange": {"start": cue["start_us"], "duration": cue["duration_us"]},
            "render_timerange": {"start": 0, "duration": cue["duration_us"]},
            "speed": 1.0,
            "visible": True,
            "volume": 1.0,
            "clip": {
                "alpha": 1.0,
                "flip": {"horizontal": False, "vertical": False},
                "rotation": 0.0,
                "scale": {"x": 1.0, "y": 1.0},
                "transform": {"x": 0.0, "y": -0.62}
            }
        })

    # Assemble tracks
    tracks = [
        {"id": str(uuid.uuid4()).upper(), "type": "video", "attribute": 0, "segments": video_segments},
        {"id": str(uuid.uuid4()).upper(), "type": "audio", "attribute": 0, "segments": audio_segments}
    ]
    if text_segments:
        tracks.append({"id": str(uuid.uuid4()).upper(), "type": "text", "attribute": 0, "segments": text_segments})

    draft_content["materials"] = materials
    draft_content["duration"] = total_duration_us
    draft_content["canvas_config"] = canvas_config
    draft_content["tracks"] = tracks


    for seg, scene in zip(video_segments, config['scenes']):
        a, b = {'hold': (1,1), 'push': (1,1.025), 'pull': (1.025,1)}[scene.get('motion','hold')]
        if a == b:
            continue
        seg['uniform_scale'] = dict(on=True, value=1.0)
        seg['clip']['scale'] = dict(x=a,y=a)
        seg['common_keyframes'] = [dict(id=str(uuid.uuid4()), material_id='',
            property_type='KFTypeScaleX', keyframe_list=[
                dict(id=str(uuid.uuid4()), curveType='Line', time_offset=t,
                     left_control=dict(x=0,y=0), right_control=dict(x=0,y=0),
                     values=[v], string_value='', graphID='')
                for t,v in [(0,a),(max(1,seg['target_timerange']['duration']-33333),b)]])]
    draft_content['fps'] = 30
    return draft_content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--draft', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    draft = dict(materials={}, tracks=[])
    if args.draft:
        folder = args.draft.resolve(strict=True)
        target = folder/'draft_content.json'
        if target.is_symlink() or not (folder/'draft_meta_info.json').is_file():
            raise ValueError('Expected an app-created draft directory')
        original = target.read_bytes()
        draft = json.loads(original.decode('utf-8-sig'))
        if (not draft.get('id') or draft.get('duration') != 0 or
                not isinstance(draft.get('tracks'), list) or
                any(t['segments'] for t in draft['tracks']) or
                any(draft['materials'].get(k) for k in ('videos','audios','texts'))):
            raise ValueError('Only empty drafts are supported')
    result = compile_plan(args.plan.resolve(strict=True), draft)
    print(result['duration']/1000000, 'seconds', result['canvas_config'],
          [(t['type'],len(t['segments'])) for t in result['tracks']])
    if not args.apply:
        return
    if not args.draft:
        parser.error('--apply requires --draft')
    backup = Path(tempfile.mkdtemp(prefix='capcut-backup-',dir=folder.parent.parent))/'original'
    shutil.copytree(folder, backup, symlinks=True)
    print('Backup:', backup)
    if (backup/target.name).read_bytes() != original:
        raise ValueError('Backup mismatch')
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
        f.write(json.dumps(result,ensure_ascii=False).encode('utf8'))
    tmp = Path(f.name)
    try:
        if target.read_bytes() != original:
            raise ValueError('Draft changed during assembly')
        os.replace(tmp,target)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
