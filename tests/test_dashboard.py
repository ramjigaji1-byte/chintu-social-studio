import base64, io, json, os, shutil, struct, tempfile, threading, unittest, wave, zipfile, zlib
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from unittest.mock import patch
from studio.dashboard import make_handler
from studio.connections import connection_status

def png():
    def chunk(t,d):
        return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',16,16,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\x00'+b'\x31\x84\xb3'*16)*16))+chunk(b'IEND',b'')
def wav():
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(b'\x00\x00'*16000)
    return b.getvalue()
def enc(b):return base64.b64encode(b).decode()

class TestDashboard(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),make_handler(self.root,'test-token'))
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.url=f'http://127.0.0.1:{self.server.server_address[1]}'
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def req(self,path,payload=None,token='test-token'):
        data=None if payload is None else json.dumps(payload).encode()
        req=Request(self.url+path,data=data,headers={'X-Studio-Token':token,'Content-Type':'application/json'})
        with urlopen(req,timeout=90) as r: return r.read()
    def test_auth_and_health(self):
        self.assertIn(b'Chintu Social Studio',self.req('/'))
        self.assertIn('ffmpeg',json.loads(self.req('/api/health')))
        with self.assertRaises(HTTPError) as err: self.req('/api/analytics',{},'wrong')
        self.assertEqual(err.exception.code,403)
        result=json.loads(self.req('/api/analytics',{'csv':'platform,format,age_days,views\nyoutube,short,7,120\nyoutube,short,7,80'}))
        self.assertEqual(result[0]['median_views'],100)
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg required')
    def test_full_workflow(self):
        p={'platform':'youtube','account':'test channel','title':'original test','caption':'Test caption','visibility':'private','audience':'general','rights_confirmed':True,'image':enc(png()),'audio':enc(wav())}
        j=json.loads(self.req('/api/render',p));i=j['id']
        self.assertEqual((j['report']['width'],j['report']['height']),(1080,1920))
        self.assertFalse(j['report']['errors']);self.assertGreater(len(self.req('/api/video/'+i)),1000)
        with self.assertRaises(HTTPError):self.req('/api/export/'+i)
        with self.assertRaises(HTTPError):self.req('/api/approve',{'id':i,'approved':False})
        self.assertEqual(json.loads(self.req('/api/approve',{'id':i,'approved':True}))['status'],'approved_local_only')
        with zipfile.ZipFile(io.BytesIO(self.req('/api/export/'+i))) as z:self.assertEqual(set(z.namelist()),{'manifest.json','report.json','approval.json','reel.mp4'})
        self.assertEqual(json.loads(self.req('/api/jobs'))[0]['status'],'approved')
        with (self.root/i/'manifest.json').open('a') as f:f.write(' ')
        with self.assertRaises(HTTPError):self.req('/api/export/'+i)
    def test_connections(self):
        with patch.dict(os.environ,{},clear=True): self.assertEqual(connection_status('youtube')['status'],'not_configured')
        class Response(io.BytesIO):pass
        with patch.dict(os.environ,{'YOUTUBE_ACCESS_TOKEN':'test'}):
            v=connection_status('youtube',lambda req,timeout:Response(b'{"items":[{"id":"test","snippet":{"title":"Demo"},"statistics":{"subscriberCount":"12"}}]}'))
            self.assertEqual(v['followers'],'12')
        with patch.dict(os.environ,{'INSTAGRAM_ACCESS_TOKEN':'test'}):
            v=connection_status('instagram',lambda req,timeout:Response(b'{"user_id":"test","username":"demo","followers_count":12}'))
            self.assertEqual(v['status'],'connected')
