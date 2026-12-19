"""Create a local sample and smoke-test on a disposable JSON fixture."""
import json, struct, subprocess, sys, tempfile, wave, zlib
from pathlib import Path


def chunk(kind, data):
    return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))


def run(root):
    scenes = []
    for i in (1,2):
        color = bytes([40,100*i,160])
        png = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',90,160,8,2,0,0,0))
               +chunk(b'IDAT',zlib.compress((b'\0'+color*90)*160))+chunk(b'IEND',b''))
        (root/f'{i}.png').write_bytes(png)
        with wave.open(str(root/f'{i}.wav'),'wb') as w:
            w.setparams((1,2,24000,0,'NONE','NONE'))
            w.writeframes(bytes(96000))
        (root/f'{i}.srt').write_text(f'1\n00:00:00,100 --> 00:00:01,900\nScene {i}\nHello!',encoding='utf8')
        scenes.append(dict(png=f'{i}.png',wav=f'{i}.wav',srt=f'{i}.srt',pause_ms=500,motion='push'))
    plan = root/'plan.json'
    plan.write_text(json.dumps(dict(scenes=scenes),indent=2))
    cmd = [sys.executable,str(Path(__file__).with_name('edit.py')),str(plan)]
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)/'projects'/'fixture'
        folder.mkdir(parents=True)
        target = folder/'draft_content.json'
        original = json.dumps(dict(id='fixture',duration=0,tracks=[],materials={}))
        target.write_text(original)
        (folder/'draft_meta_info.json').write_text('{}')
        cmd += ['--draft',str(folder)]
        subprocess.run(cmd,check=True)
        assert target.read_text()==original
        subprocess.run(cmd+['--apply'],check=True)
        data = json.loads(target.read_bytes())
        assert data['duration']==5000000
        assert data['tracks'][2]['segments'][1]['target_timerange']['start']==2600000
        assert next(Path(temp).glob('capcut-backup-*/original/draft_content.json')).read_text()==original
        assert subprocess.run(cmd+['--apply'],capture_output=True).returncode
        assert json.loads(target.read_bytes())==data
    print('Passed. Sample plan:',plan)


if __name__ == '__main__':
    root = Path('sample')
    root.mkdir()
    run(root)
