import json, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from unittest.mock import patch, MagicMock
from agent import SAMPLES, propose, validate, llm, TicketStore
from app import make_server

class AgentTests(unittest.TestCase):
    def test_fixture_cases(self):
        for sample, cat, priority, review in zip(SAMPLES,
                ["technical","billing","account","general","account"],
                ["high","normal","normal","normal","normal"],[False,False,False,True,True]):
            with self.subTest(label=sample["label"]):
                got=propose(sample["subject"],sample["body"])
                self.assertEqual((got["category"],got["priority"],got["needs_clarification"]),(cat,priority,review))
                self.assertIn(got["evidence"],sample["body"])
    def test_fabricated_evidence_rejected(self):
        s=SAMPLES[0]; p=propose(s["subject"],s["body"]); p["evidence"]="invented"
        with self.assertRaises(ValueError): validate(p,s["body"])
    def test_unexpected_fields_rejected(self):
        s=SAMPLES[0]; p=propose(s["subject"],s["body"]); p["delete_all"]=True
        with self.assertRaises(ValueError): validate(p,s["body"])
    def test_local_provider_contract_mocked(self):
        s=SAMPLES[0]; expected=propose(s["subject"],s["body"])
        response=MagicMock(); response.__enter__.return_value.read.return_value=json.dumps({"message":{"content":json.dumps(expected)}})
        with patch("agent.urllib.request.urlopen",return_value=response) as call:
            self.assertEqual(propose(s["subject"],s["body"],"local","qwen3:4b"),expected)
            req=call.call_args.args[0]
            self.assertEqual(req.full_url,"http://127.0.0.1:11434/api/chat")
            payload=json.loads(req.data)
            self.assertEqual(payload["format"]["type"],"object")
            self.assertEqual(payload["model"],"qwen3:4b")
    def test_invalid_model_output_blocks(self):
        with patch("agent.llm",return_value={"title":"bad"}), self.assertRaises(ValueError):
            propose("Subject","Message","local","qwen3:4b")
    def test_no_silent_fallback(self):
        with patch("agent.urllib.request.urlopen",side_effect=OSError("offline")), self.assertRaises(RuntimeError):
            propose("Subject","Message","local","qwen3:4b")
    def test_cloud_tag_rejected(self):
        with self.assertRaises(ValueError): propose("Subject","Message","local","model:cloud")
    def test_invalid_input(self):
        with self.assertRaises(ValueError): propose("","body")
    def test_review_block_and_deduplication(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=TicketStore(Path(tmp)/"db.sqlite")
            s=SAMPLES[3]
            with self.assertRaises(ValueError): store.create(s["subject"],s["body"],propose(s["subject"],s["body"]),"demo")
            s=SAMPLES[1]; p=propose(s["subject"],s["body"])
            self.assertFalse(store.create(s["subject"],s["body"],p,"demo")["duplicate"])
            self.assertTrue(store.create(s["subject"],s["body"],p,"demo")["duplicate"])
            self.assertEqual(len(store.list()),1)
class APITests(unittest.TestCase):
    def test_real_http_approval_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=make_server(0,Path(tmp)/"db.sqlite")
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base=f"http://127.0.0.1:{server.server_port}"
            def api(path,data=None):
                req=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req) as res: return json.load(res)
            try:
                self.assertEqual(api("/api/tickets"),[])
                s=SAMPLES[0]; data={"subject":s["subject"],"body":s["body"],"mode":"demo"}
                p=api("/api/triage",data);self.assertEqual(api("/api/tickets"),[])
                result=api("/api/approve",{"token":p["token"]})
                self.assertFalse(result["duplicate"]);self.assertEqual(len(api("/api/tickets")),1)
                with self.assertRaises(urllib.error.HTTPError): api("/api/approve",{"token":p["token"]})
                p2=api("/api/triage",data);self.assertTrue(api("/api/approve",{"token":p2["token"]})["duplicate"])
                self.assertEqual(len(api("/api/tickets")),1)
                s=SAMPLES[4];p=api("/api/triage",{"subject":s["subject"],"body":s["body"]})
                with self.assertRaises(urllib.error.HTTPError): api("/api/approve",{"token":p["token"]})
                self.assertEqual(len(api("/api/tickets")),1)
            finally: server.shutdown();thread.join();server.server_close()
if __name__=="__main__":unittest.main()
