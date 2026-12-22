import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from shake_bake.contracts import Refusal
from shake_bake.gui import Controller, DEMO, WorkbenchServer
from shake_bake.lab import dispatch, OWNER, record
from shake_bake.teaching import TeachingStore
from shake_bake.text_prepare import input_identity, build_handoff


class Lab(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "teaching"
        self.original = dict(text="Friday <b>🚀</b>", attachments=[dict(name="x",text="\ufeffx\r\n")])

    def call(self, action="read", **kw):
        return dispatch(self.path, [DEMO], dict(action=action, **kw))

    def test_private_and_explicit(self):
        with patch("socket.socket.connect", side_effect=AssertionError):
            self.assertFalse(self.call()["tables"]["attempts"])
            self.assertFalse(self.path.exists())
            with self.assertRaisesRegex(Refusal,"inside_source"):
                dispatch(self.path,[self.path.parent],{"action":"demo"})
            self.call("demo")
            self.assertEqual(self.path.stat().st_mode & 0o777,0o700)
            self.assertEqual((self.path/"teaching.sqlite3").stat().st_mode & 0o777,0o600)

    def test_reserved_graph(self):
        self.call("demo")
        pid=self.call()["tables"]["attempts"][0]["preset_id"]
        with TeachingStore(self.path) as s:
            payload=dict(input=self.original,criteria=["hidden marker"],split="reserved")
            cid=s.save_revision("case",payload,origin=OWNER)
            aid=s.record_attempt("f"*32,cid,pid,record(self.original,"secret model","test","hidden","hidden"),origin=OWNER)
            s.record_observation(aid,dict(definition="hidden.v1",kind="measurement",value=0,unit="s",
                source="hidden",notes="",artifact_sha256=None),origin=OWNER)
        for marker in (cid,aid,"secret model","hidden"):
            self.assertNotIn(marker,json.dumps(self.call()))
        for action,kw in [("measure",dict(id=aid)),("propose",dict(id=aid)),
                          ("attempt",dict(case=cid)),("revision",dict(kind="case",payload=payload)),
                          ("revision",dict(parent=cid,kind="case",payload={**payload,"split":"development"}))]:
            with self.assertRaises(Refusal): self.call(action,**kw)

    def test_snapshot(self):
        self.call("demo")
        t=self.call()["tables"]
        self.assertEqual(len(t["attempts"]),3)
        self.assertEqual(t["attempts"][0]["payload"]["timing"]["correction_seconds"],0)
        self.assertEqual(t["attempts"][2]["payload"]["outcome"],"timed_out")
        self.assertIsNone(t["attempts"][2]["payload"]["usage"]["eval_count"])
        self.assertEqual(t,self.call()["tables"])
        self.assertEqual(t["decisions"],[])

    def test_review(self):
        self.call("demo")
        t=self.call()["tables"]
        review=dict(id=t["contributions"][0]["id"],decision="accept",reason="synthetic")
        with self.assertRaises(Refusal):self.call("review",**review)
        self.call("review",confirmed=True,**review)
        with self.assertRaises(Refusal):self.call("review",confirmed=True,**review)
        new=self.call()["tables"]
        self.assertEqual(new["revisions"][-1]["parent"],t["revisions"][1]["id"])
        self.assertEqual(new["attempts"],t["attempts"])

    def test_capture(self):
        x=self.original
        result=dict(original_input=x,input_sha256=input_identity(x),model_draft="17",uncertainties=[],
                    draft=build_handoff(x,"17",[]),model="test",digest="1"*64,elapsed_ms=500,usage={"eval_count":0})
        base=dict(input=x,criterion="retain Friday",outgoing="edited",key="1"*32,result=result)
        saved=self.call("capture",**base)
        self.assertEqual(saved,self.call("capture",**base))
        self.call("capture",**{**base,"result":None,"outgoing":"","key":"2"*32},
                  failure=dict(model="other",failure="deadline",outcome="timed_out"))
        t=self.call()["tables"]
        self.assertEqual(t["revisions"][0]["payload"]["input"],x)
        first,second=t["attempts"]
        self.assertEqual(first["case_id"],second["case_id"])
        self.assertEqual(first["payload"]["outgoing"],"edited")
        self.assertEqual(first["payload"]["timing"]["wall_seconds"],.5)
        self.assertIsNone(second["payload"]["response"])
        self.assertIsNone(second["payload"]["usage"])
        with self.assertRaises(Refusal): self.call("capture",**{**base,"input":dict(text="wrong",attachments=[])})

    def test_transcript_and_measurement(self):
        cid=self.call("demo")["case"]
        pid=self.call()["tables"]["attempts"][0]["preset_id"]
        aid=self.call("attempt",case=cid,preset=pid,key="3"*32,model="test",response="partial",outgoing="",
                      outcome="failed",failure="stopped",prompt=0,completion=None,correction=None,seconds=2)["id"]
        self.call("measure",id=aid,seconds=0,notes="")
        t=self.call()["tables"]
        self.assertEqual(t["observations"][0]["payload"]["value"],0)
        self.assertEqual(t["attempts"][-1]["payload"]["response"],"partial")
        self.assertIsNone(t["attempts"][-1]["payload"]["timing"]["correction_seconds"])

    def test_http(self):
        owner=Controller({"starter-demo":DEMO},state_directory=self.path.parent/"state")
        self.addCleanup(owner.close)
        server=WorkbenchServer(("127.0.0.1",0),owner)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.shutdown)
        def request(path,body=None,**headers):
            conn=http.client.HTTPConnection(*server.server_address,timeout=10)
            conn.request("POST" if body else "GET",path,body,headers)
            r=conn.getresponse()
            raw=r.read()
            conn.close()
            return r.status,r.headers,raw
        code,headers,_=request("/lab")
        self.assertEqual(code,200)
        for path in ("/lab.js","/lab.css","/phoenix.webp","/platform","/platform.js"):
            self.assertEqual(request(path)[0],200)
        h={"Cookie":headers["Set-Cookie"].split(";")[0],"Content-Type":"application/json",
           "Origin":"http://127.0.0.1:"+str(server.server_port)}
        body='{"action":"demo"}'
        self.assertEqual(request("/api/lab",body,**h)[0],403)
        h["X-SB-CSRF"]=json.loads(request("/api/text/state",**h)[2])["csrf_token"]
        self.assertEqual(request("/api/lab",body,**{**h,"Origin":"https://example.invalid"})[0],403)
        self.assertEqual(request("/api/lab",body,**h)[0],200)
        raw=request("/api/lab",'{"action":"read"}',**h)[2]
        self.assertEqual(len(json.loads(raw)["tables"]["attempts"]),3)

    def test_conflicting_retry_rolls_back_new_case(self):
        request = dict(input=self.original, criterion="first", result=None, outgoing="unchanged", key="4"*32)
        self.call("capture", **request)
        before = self.call()
        with self.assertRaisesRegex(Refusal, "lab_attempt_conflict"):
            self.call("capture", **{**request, "criterion":"second"})
        self.assertEqual(before, self.call())

    def test_proposal_failure_rolls_back_entire_demo(self):
        before = self.call()
        with patch.object(TeachingStore, "contribute", side_effect=Refusal("interrupted")):
            with self.assertRaisesRegex(Refusal,"interrupted"):
                self.call("demo")
        self.assertEqual(before, self.call())

    def test_snapshot_limit_rolls_back_without_stranding_history(self):
        self.call("demo")
        before = self.call()
        with patch("shake_bake.teaching.MAX_EXPORT_BYTES", 1024):
            with self.assertRaises(Refusal):
                self.call("revision",kind="preset",payload=dict(design="Extra",settings={},notes="x"*2000))
        self.assertEqual(before, self.call())

    def test_process_exit_during_capture(self):
        import os, subprocess, sys
        self.call("demo")
        before = self.call()
        code = """
import os,sys
from shake_bake.lab import dispatch,TeachingStore
TeachingStore.record_attempt=lambda *a,**kw:os._exit(73)
dispatch(sys.argv[1],[],{"action":"capture","input":{"text":"interrupted","attachments":[]},
         "criterion":"keep me","outgoing":"kept","result":None,"key":"9"*32})
"""
        proc=subprocess.run([sys.executable,"-B","-c",code,str(self.path)],timeout=20,
               env={**os.environ,"PYTHONPATH":str(Path(__file__).resolve().parents[1]/"src")})
        self.assertEqual(proc.returncode,73)
        self.assertEqual(before,self.call())
