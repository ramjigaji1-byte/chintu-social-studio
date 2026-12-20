import argparse, csv, hashlib, json, shutil, statistics, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent

def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def write(path, value):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def probe(path):
    r=subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)],check=True,capture_output=True,text=True)
    return json.loads(r.stdout)
def verify(path):
    d=probe(path); v=next((s for s in d['streams'] if s['codec_type']=='video'),{}); a=next((s for s in d['streams'] if s['codec_type']=='audio'),{}); duration=float(d['format'].get('duration',0)); errors=[]
    if (v.get('width'),v.get('height'))!=(1080,1920): errors.append('Expected 1080x1920 portrait video')
    if v.get('codec_name')!='h264': errors.append('Expected H.264 video')
    if a.get('codec_name')!='aac': errors.append('Expected AAC audio')
    if duration<=0: errors.append('Empty duration')
    return {'file':str(path),'duration':duration,'width':v.get('width'),'height':v.get('height'),'sha256':digest(path),'errors':errors,'review_required':True}
def render(image, audio, output):
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',str(image),'-i',str(audio),'-vf','scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-r','30','-c:a','aac','-shortest','-movflags','+faststart',str(out)],check=True)
    report=verify(out)
    if report['errors']: raise ValueError(report['errors'])
    return report

def approval(manifest,asset,receipt):
    m=read(manifest); a=verify(asset)
    required=['platform','account','title','caption','visibility','audience','rights_confirmed','visually_reviewed']
    if any(k not in m for k in required): raise ValueError('Manifest missing: '+', '.join(k for k in required if k not in m))
    if m['platform'] not in ('youtube','instagram'): raise ValueError('Unsupported platform')
    if not str(m['account']).strip() or not str(m['title']).strip(): raise ValueError('Account/title must not be empty')
    if m['rights_confirmed'] is not True or m['visually_reviewed'] is not True or a['errors']: raise ValueError('Rights, visual review and technical checks required')
    data={'status':'approved_local_only','manifest_sha256':digest(manifest),'video_sha256':a['sha256'],'platform':m['platform'],'account':m['account'],'notes':'No publication was performed.'}; write(receipt,data); return data

def analyze(path):
    groups={}
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            key=(row['platform'],row['format'],row['age_days']); groups.setdefault(key,[]).append(float(row['views']))
    return [{'platform':p,'format':k,'age_days':age,'count':len(x),'median_views':statistics.median(x),'mean_views':statistics.mean(x)} for (p,k,age),x in sorted(groups.items())]

def main(argv=None):
    parser=argparse.ArgumentParser(description='Chintu Social Studio; local-first, approval-gated content production')
    sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('doctor'); sub.add_parser('skills')
    r=sub.add_parser('render'); r.add_argument('image'); r.add_argument('audio'); r.add_argument('output')
    c=sub.add_parser('check'); c.add_argument('video')
    a=sub.add_parser('analytics'); a.add_argument('csv')
    p=sub.add_parser('approve'); p.add_argument('manifest'); p.add_argument('video'); p.add_argument('receipt'); p.add_argument('--yes',action='store_true',required=True,help='Explicit approval of this exact reviewed manifest and video; no upload')
    args=parser.parse_args(argv)
    if args.cmd=='doctor': result={x:shutil.which(x) is not None for x in ('ffmpeg','ffprobe','python3','bun')}
    elif args.cmd=='skills': result=sorted(x.parent.name for x in (ROOT/'skills').glob('*/SKILL.md'))
    elif args.cmd=='render': result=render(args.image,args.audio,args.output)
    elif args.cmd=='check': result=verify(args.video)
    elif args.cmd=='analytics': result=analyze(args.csv)
    else: result=approval(args.manifest,args.video,args.receipt)
    print(json.dumps(result,indent=2,ensure_ascii=False)); return 1 if isinstance(result,dict) and result.get('errors') else 0
if __name__=='__main__':
    try: sys.exit(main())
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as e: print(f'Error: {e}',file=sys.stderr); sys.exit(1)
