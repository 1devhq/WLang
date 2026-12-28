import http.client
from pathlib import Path
import tempfile
import threading
import unittest
from wlang.core import WLangError
from wlang.web import create_server, render_response
from wlang.native import native_run

SOURCE=Path(__file__).resolve().parents[1]/"examples/web-hello/hello.wpy"

class WebTests(unittest.TestCase):
    def test_generated_html(self):
        body,_=native_run("WPY",SOURCE,trusted=True)
        self.assertIn(b"<h1>Hello, world!</h1>",body)
        self.assertIn(b"<!doctype html>",body)

    def test_trust_before_bind(self):
        with self.assertRaisesRegex(WLangError,"trusted-local"):
            create_server(SOURCE,0)

    def test_render_routes(self):
        self.assertEqual(render_response(SOURCE,"/elsewhere")[0],404)
        status,body,media=render_response(SOURCE,"/?preview=1")
        self.assertEqual(status,200)
        self.assertIn(b"Hello, world!",body)
        self.assertEqual(media,"text/html; charset=utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            page=Path(tmp)/"broken.wpy"; page.write_text("raise RuntimeError('private diagnostic')")
            status,body,_=render_response(page,"/")
            self.assertEqual(status,500)
            self.assertNotIn(b"private diagnostic",body)

    def test_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            page=Path(tmp)/"page.wpy"; page.write_text(SOURCE.read_text())
            try:
                server=create_server(page,0,trusted=True)
            except WLangError as exc:
                if isinstance(exc.__cause__,PermissionError):
                    self.skipTest("local socket creation prohibited by execution environment")
                raise
            with server:
                self.assertEqual(server.server_address[0],"127.0.0.1")
                thread=threading.Thread(target=server.serve_forever,daemon=True)
                thread.start()
                try:
                    for method,path,code in [("GET","/",200),("HEAD","/",200),("GET","/not-found",404),("POST","/",501)]:
                        conn=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=5)
                        try:
                            conn.request(method,path)
                            response=conn.getresponse()
                            body=response.read()
                            self.assertEqual(response.status,code)
                            if method=="HEAD": self.assertEqual(body,b"")
                            elif code==200: self.assertIn(b"Hello, world!",body)
                        finally: conn.close()
                    page.write_text("raise RuntimeError('private diagnostic')")
                    conn=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=5)
                    try:
                        conn.request("GET","/")
                        resp=conn.getresponse()
                        self.assertEqual(resp.status,500)
                        self.assertNotIn(b"private diagnostic",resp.read())
                    finally:conn.close()
                finally:server.shutdown();thread.join(timeout=5)

if __name__=="__main__":unittest.main()
