"""Local dashboard. Bound only to loopback; no arbitrary filesystem or remote uploads."""
import argparse, asyncio, base64, binascii, csv, io, json, os, re, secrets, shutil, subprocess, uuid, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from . import __version__
from .__main__ import verify, approval, analyze, write, read, probe
from .connections import connection_status

WEB=Path(__file__).with_name('web'); MAX_BODY=48*1024*1024
ID=re.compile(r'^[0-9a-f]{32}$')

def decode_file(value, target, limit=30*1024*1024):
    if not isinstance(value,str) or len(value)>limit*4//3+8: raise ValueError('File is too large')
    try: raw=base64.b64decode(value,validate=True)
    except (binascii.Error,TypeError): raise ValueError('Invalid file encoding')
    if not raw or len(raw)>limit: raise ValueError('Empty or oversized file')
    target.write_bytes(raw)

def captions(words, output):
    def stamp(t):
        ms=max(0,round(t*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000); return f'{h:02}:{m:02}:{s:02},{ms:03}'
    groups=[words[i:i+4] for i in range(0,len(words),4)]; parts=[]
    for i,g in enumerate(groups,1): parts.append(f'{i}\n{stamp(g[0][0])} --> {stamp(g[-1][1])}\n'+ ' '.join(w[2] for w in g))
    output.write_text('\n\n'.join(parts)+'\n',encoding='utf-8')

async def speak(text, audio, subtitle):
    try: import edge_tts
    except ImportError as e: raise ValueError('Optional Hindi narration requires pip install edge-tts') from e
    import ssl, edge_tts.communicate
    # Keep TLS verification enabled and include the platform's trusted certificates.
    if hasattr(edge_tts.communicate,'SSL_CTX'): edge_tts.communicate.SSL_CTX.load_default_certs()
    words=[]
    with audio.open('wb') as f:
        async for chunk in edge_tts.Communicate(text,'hi-IN-MadhurNeural',boundary='WordBoundary',connect_timeout=10,receive_timeout=25).stream():
            if chunk['type']=='audio': f.write(chunk['data'])
            elif chunk['type']=='WordBoundary':
                start=chunk['offset']/1e7; words.append((start,start+chunk['duration']/1e7,chunk['text']))
    if audio.stat().st_size<100: raise ValueError('Narration returned no usable audio')
    if words: captions(words,subtitle)

def render_job(root, payload):
    if payload.get('platform') not in ('youtube','instagram'): raise ValueError('Choose a platform')
    for key in ('account','title','caption'):
        if not isinstance(payload.get(key),str) or len(payload[key])>5000: raise ValueError(f'Invalid {key}')
    if not payload['title'].strip() or not payload['account'].strip(): raise ValueError('Account and title are required')
    if payload.get('visibility') not in ('private','unlisted','public'): raise ValueError('Invalid visibility')
    if payload.get('audience') not in ('general','made_for_kids'): raise ValueError('Select audience')
    if payload.get('platform')=='instagram' and payload.get('visibility')!='public': raise ValueError('Instagram export requires intended public visibility')
    if payload.get('rights_confirmed') is not True: raise ValueError('Confirm rights to images and narration')
    j=uuid.uuid4().hex; path=root/j; path.mkdir(parents=True); img=path/'cover.input'; audio=path/'audio.input'; sub=path/'captions.srt'
    try:
        decode_file(payload.get('image'),img)
        if payload.get('audio'): decode_file(payload['audio'],audio)
        else:
            script=payload.get('script','')
            if not isinstance(script,str) or not script.strip() or len(script)>2000: raise ValueError('Enter up to 2000 characters of narration or upload audio')
            audio=path/'audio.mp3'; asyncio.run(speak(script,audio,sub))
        duration=float(probe(audio)['format'].get('duration',0))
        if not 0 < duration <= 180: raise ValueError('Narration must be between 0 and 180 seconds')
        # The filter filenames are fixed and cwd is the isolated job folder.
        vf='scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2'
        if sub.exists(): vf+=",subtitles=captions.srt:force_style='FontName=Noto Sans Devanagari,FontSize=18,Outline=2,MarginV=40'"
        output=path/'reel.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',img.name,'-i',audio.name,'-vf',vf,'-c:v','libx264','-preset','fast','-threads','2','-pix_fmt','yuv420p','-r','30','-c:a','aac','-t','180','-shortest','-movflags','+faststart',output.name],cwd=path,timeout=180,check=True,capture_output=True)
        report=verify(output)
        if report['errors']: raise ValueError('Media verification failed: '+', '.join(report['errors']))
        report.pop('file',None)
        manifest={k:payload[k] for k in ('platform','account','title','caption','visibility','audience','rights_confirmed')};manifest['visually_reviewed']=False
        write(path/'manifest.json',manifest);write(path/'report.json',report);return {'id':j,'manifest':manifest,'report':report,'status':'rendered','captions':sub.exists()}
    except Exception:
        shutil.rmtree(path,ignore_errors=True); raise

def load_job(root,j):
    if not ID.fullmatch(j): raise ValueError('Invalid job ID')
    p=root/j
    if not (p/'manifest.json').is_file(): raise FileNotFoundError('Job not found')
    return p

def make_handler(root,token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def send_bytes(self, data, mime, code=200, name=None):
            self.send_response(code);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; frame-ancestors 'none'")
            if name:self.send_header('Content-Disposition',f'attachment; filename="{name}"')
            self.end_headers();self.wfile.write(data)
        def reply(self,data,code=200):self.send_bytes(json.dumps(data,ensure_ascii=False).encode(),'application/json; charset=utf-8',code)
        def allowed_host(self):
            return self.headers.get('Host','').split(':')[0] in ('localhost','127.0.0.1')
        def do_GET(self):
            if not self.allowed_host():return self.reply({'error':'Local access only'},403)
            p=urlparse(self.path).path
            try:
                if p=='/':self.send_bytes((WEB/'index.html').read_text().replace('%%TOKEN%%',token).encode(),'text/html; charset=utf-8')
                elif p in ('/app.js','/style.css'):self.send_bytes((WEB/p[1:]).read_bytes(),'text/javascript; charset=utf-8' if p.endswith('.js') else 'text/css; charset=utf-8')
                elif p=='/api/health':self.reply({'version':__version__,'ffmpeg':bool(shutil.which('ffmpeg')),'ffprobe':bool(shutil.which('ffprobe'))})
                elif p=='/api/jobs':
                    jobs=[]
                    for d in sorted(root.iterdir(),key=lambda d:d.stat().st_mtime,reverse=True):
                        if ID.fullmatch(d.name) and (d/'manifest.json').is_file():jobs.append({'id':d.name,'manifest':read(d/'manifest.json'),'report':read(d/'report.json'),'status':'approved' if (d/'approval.json').exists() else 'rendered'})
                    self.reply(jobs)
                elif p.startswith('/api/video/'):
                    d=load_job(root,p.split('/')[-1]);self.send_bytes((d/'reel.mp4').read_bytes(),'video/mp4')
                elif p.startswith('/api/export/'):
                    d=load_job(root,p.split('/')[-1]); receipt=read(d/'approval.json');from .__main__ import digest
                    if receipt['manifest_sha256']!=digest(d/'manifest.json') or receipt['video_sha256']!=digest(d/'reel.mp4'):raise ValueError('Approval is stale')
                    buf=io.BytesIO()
                    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
                        for n in ('manifest.json','report.json','approval.json','reel.mp4','captions.srt'):
                            if (d/n).exists():z.write(d/n,n)
                    self.send_bytes(buf.getvalue(),'application/zip',name='social-publishing-package.zip')
                else:self.reply({'error':'Not found'},404)
            except (ValueError,FileNotFoundError):self.reply({'error':'Invalid or unavailable job'},400)
        def do_POST(self):
            if not self.allowed_host() or self.headers.get('X-Studio-Token')!=token:return self.reply({'error':'Invalid session'},403)
            try:
                size=int(self.headers.get('Content-Length','0'))
                if size<=0 or size>MAX_BODY:raise ValueError('Payload limit exceeded')
                payload=json.loads(self.rfile.read(size)); url=urlparse(self.path).path
                if url=='/api/render':self.reply(render_job(root,payload))
                elif url=='/api/approve':
                    d=load_job(root,payload['id']);m=read(d/'manifest.json');
                    if payload.get('approved') is not True:raise ValueError('Explicit review confirmation required')
                    m['visually_reviewed']=True;write(d/'manifest.json',m);self.reply(approval(d/'manifest.json',d/'reel.mp4',d/'approval.json'))
                elif url=='/api/connect':self.reply(connection_status(payload['platform']))
                elif url=='/api/analytics':
                    f=root/'analysis.csv'; f.write_text(payload.get('csv',''),encoding='utf-8');self.reply(analyze(f))
                else:self.reply({'error':'Not found'},404)
            except (ValueError,KeyError,TypeError,FileNotFoundError,csv.Error,subprocess.TimeoutExpired) as exc:self.reply({'error':str(exc)},400)
            except Exception:self.reply({'error':'Production failed. Verify inputs, FFmpeg and optional voice service.'},500)
    return Handler

def main():
    import webbrowser
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--data',type=Path,default=Path('data/jobs'));p.add_argument('--open-browser',action='store_true');a=p.parse_args();a.data.mkdir(parents=True,exist_ok=True);server=ThreadingHTTPServer(('127.0.0.1',a.port),make_handler(a.data.resolve(),secrets.token_urlsafe(32)));print(f'Open http://127.0.0.1:{a.port}',flush=True)
    if a.open_browser: webbrowser.open(f'http://127.0.0.1:{a.port}')
    server.serve_forever()
if __name__=='__main__':main()
