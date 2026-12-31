"""Compare model against five synthetic labeled scenarios. Not a production benchmark."""
import argparse, json
from agent import SAMPLES, propose
EXPECTED=[("technical","high",False),("billing","normal",False),("account","normal",False),("general","normal",True),("account","normal",True)]
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--mode",choices=["local","demo"],default="demo");ap.add_argument("--model",default="qwen3:4b")
    a=ap.parse_args(); results=[]
    for s,expected in zip(SAMPLES,EXPECTED):
        try:
            t=propose(s["subject"],s["body"],a.mode,a.model)
            actual=(t["category"],t["priority"],t["needs_clarification"])
            results.append({"case":s["label"],"passed":actual==expected,"expected":expected,"actual":actual,"proposal":t})
        except (ValueError,RuntimeError) as e:
            results.append({"case":s["label"],"passed":False,"error":str(e)})
    print(json.dumps({"mode":a.mode,"model":a.model if a.mode=="local" else None,"matched":sum(x["passed"] for x in results),"total":len(results),"cases":results},ensure_ascii=False,indent=2))
