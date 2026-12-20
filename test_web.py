import unittest, tempfile, json, hashlib, zipfile, tarfile
from pathlib import Path
from app import create_app

class WebTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.app=create_app(Path(self.temp.name)/'wishes.sqlite3');self.client=self.app.test_client()
        self.payload={'sender':'Alice','recipient':'Bob','memory':'Memory one','wish':'Wish two','letter':'Letter three'}
    def tearDown(self): self.temp.cleanup()
    def create(self, payload):
        response=self.client.post('/',data=payload);self.assertEqual(response.status_code,303);return response.location.rsplit('/',1)[-1]
    def test_form(self): self.assertEqual(self.client.get('/').status_code,200)
    def test_chain(self):
        first=self.create(self.payload); second=self.create(dict(self.payload,sender='Bob',recipient='Carol',memory='New memory'));self.assertNotEqual(first,second)
        a=self.client.get('/w/'+first).get_data(as_text=True); b=self.client.get('/w/'+second).get_data(as_text=True)
        for value in self.payload.values(): self.assertIn(value,a)
        self.assertIn('Carol',b);self.assertIn('New memory',b);self.assertNotIn('New memory',a);self.assertIn('Bob',self.client.get('/new/'+first).get_data(as_text=True))
    def test_unknown(self): self.assertEqual(self.client.get('/w/incorrect').status_code,404)
    def test_limits(self): self.assertEqual(self.client.post('/',data=dict(self.payload,letter='x'*1201)).status_code,400)
    def test_html_escape(self):
        token=self.create(dict(self.payload,letter='</script><script>alert(1)</script>'));page=self.client.get('/w/'+token).get_data(as_text=True);self.assertNotIn('</script><script>alert(1)',page)
    def test_replay_controls(self):
        token=self.create(self.payload); page=self.client.get('/w/'+token).get_data(as_text=True)
        for s in ('Replay experience','Wish someone else','Share this wish','christmasComplete'):self.assertIn(s,page)
    def test_wasm_archive(self):
        root=Path(__file__).parent
        with tarfile.open(root/'web/engine.tar.gz') as t:
            for path in (root/'engine/assets').glob('*'):
                self.assertEqual(t.extractfile('assets/assets/'+path.name).read(),path.read_bytes())
            for name in ('art.py','game.py','story.py','main.py'):
                self.assertEqual(t.extractfile('assets/'+name).read(),(root/'engine'/name).read_bytes())

if __name__=='__main__': unittest.main()
