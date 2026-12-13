import base64
import http.client
import json
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import unittest

from living_pen.studio import StdioServer, create_server, render, sample

SCENE = dict(version=1,width=48,height=48,fps=12,frames=12,layers=[
    dict(id="paper",strokes=[dict(id="rose",points=[[4,12],[24,32],[43,14]],color=[160,38,70])])
])


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.server=create_server(0)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method, path, body=None, token=True, headers=None):
        h={'Content-Type':'application/json'}
        if token:
            h['X-Living-Pen-Session']=self.server.token
            h['Origin']=self.server.origin
        h.update(headers or {})
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=8)
        try:
            c.request(method,path,body=None if body is None else json.dumps(body),headers=h)
            r=c.getresponse()
            return r.status,dict(r.getheaders()),r.read()
        finally:
            c.close()

    def test_launch_ui_and_real_png(self):
        status, h, ui=self.request('GET','/',token=False)
        self.assertEqual(status,200)
        self.assertIn(self.server.token.encode(),ui)
        self.assertIn('Content-Security-Policy',h)
        status,h,png=self.request('POST','/api/render',dict(scene=SCENE,frame=0,format='png'))
        self.assertEqual(status,200)
        self.assertEqual(h['Content-Type'],'image/png')
        self.assertTrue(png.startswith(b'\x89PNG\r\n\x1a\n'))
        self.assertEqual(png,render(SCENE,0,'png'))

    def test_browser_boundary(self):
        args=dict(scene=SCENE,frame=0,format='png')
        self.assertEqual(self.request('POST','/api/render',args,False)[0],403)
        self.assertEqual(self.request('POST','/api/render',args,headers={'Origin':'https://other.example'})[0],403)
        self.assertEqual(self.request('GET','/',False,False,{'Host':'outside.example'})[0],403)
        self.assertEqual(self.request('GET','/engine/living_pen/studio.py')[0],404)
        self.assertEqual(self.request('POST','/api/render',dict(args,format='pdf'))[0],400)

    def test_export_geometry_and_mcp(self):
        svg=render(SCENE,0,'svg')
        self.assertIn(b'<polyline',svg)
        session=StdioServer()
        r=session.dispatch(dict(jsonrpc='2.0',id=1,method='initialize',
                                params=dict(protocolVersion='2025-06-18')))
        self.assertIn('tools',r['result']['capabilities'])
        r=session.dispatch(dict(jsonrpc='2.0',id=2,method='tools/call',
               params=dict(name='living_pen_render_frame',arguments=dict(scene=SCENE,frame=0,format='png'))))
        self.assertEqual(r['result']['content'][0]['type'],'image')
        self.assertEqual(base64.b64decode(r['result']['content'][0]['data']),render(SCENE,0,'png'))

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'optional video runtime unavailable')
    def test_real_mp4(self):
        self.assertEqual(render(SCENE,0,'mp4')[4:8],b'ftyp')


if __name__=='__main__':
    unittest.main()
