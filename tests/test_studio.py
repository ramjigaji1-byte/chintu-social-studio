import tempfile, unittest
from pathlib import Path
from studio.__main__ import analyze,digest,write,read,approval
from unittest.mock import patch
class TestStudio(unittest.TestCase):
    def test_age_matched(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'metrics.csv'; p.write_text('platform,format,age_days,views\nyoutube,short,1,10\nyoutube,short,1,30\nyoutube,short,2,900\n'); result=analyze(p); self.assertEqual(result[0]['median_views'],20); self.assertEqual(len(result),2)
    def test_approval_gates(self):
        with tempfile.TemporaryDirectory() as d:
            m=Path(d)/'manifest.json'; v=Path(d)/'dummy'; r=Path(d)/'approval.json'; v.write_bytes(b'test'); data=dict(platform='youtube',account='example',title='test',caption='test',visibility='private',audience='general',rights_confirmed=False,visually_reviewed=True); write(m,data)
            with patch('studio.__main__.verify',return_value={'sha256':digest(v),'errors':[]}):
                with self.assertRaises(ValueError): approval(m,v,r)
                data['rights_confirmed']=True; write(m,data); result=approval(m,v,r); self.assertEqual(result['status'],'approved_local_only'); self.assertEqual(read(r)['video_sha256'],digest(v))
if __name__=='__main__': unittest.main()
