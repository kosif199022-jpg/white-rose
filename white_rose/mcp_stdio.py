"""Narrow local MCP tools over JSON-RPC; no shell, network, or file APIs."""
import json
import sys

from . import agent_index, core

VERSIONS=("2025-11-25","2025-06-18","2025-03-26","2024-11-05")
MAX_LINE=2_000_000
OBJECT={"type":"object"}
TEXT={"type":"string"}
TOOLS=[
 {"name":"white_rose_capabilities","description":"List implemented-but-not-production-verified White Rose operations.",
  "inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
 {"name":"white_rose_plan","description":"Select and explain relevant operations for a user goal; does not execute them.",
  "inputSchema":{"type":"object","properties":{"task":TEXT},"required":["task"],"additionalProperties":False}},
 {"name":"white_rose_describe","description":"Show one operation's purpose, input fields and notes before running it.",
  "inputSchema":{"type":"object","properties":{"capability":TEXT},"required":["capability"],"additionalProperties":False}},
 {"name":"white_rose_run","description":"Invoke one registered pure-data operation. Check its contract first. No arbitrary commands/files.",
  "inputSchema":{"type":"object","properties":{"capability":TEXT,"payload":OBJECT},"required":["capability","payload"],"additionalProperties":False}},
]
def encoded(obj): return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(",",":"))
def reply(i,result): return {"jsonrpc":"2.0","id":i,"result":result}
def error(i,code,message): return {"jsonrpc":"2.0","id":i,"error":{"code":code,"message":message}}

class Session:
    def __init__(self): self.negotiated=False;self.ready=False
    def handle(self,r):
        if not isinstance(r,dict) or r.get("jsonrpc")!="2.0" or not isinstance(r.get("method"),str):
            return error(None,-32600,"Invalid Request")
        i=r.get("id"); method=r["method"]; params=r.get("params",{})
        if "id" not in r:
            if method=="notifications/initialized" and self.negotiated:self.ready=True
            return None
        if not isinstance(i,(str,int)) or isinstance(i,bool):
            return error(None,-32600,"Invalid id")
        if not isinstance(params,dict):return error(i,-32602,"Invalid params")
        if method=="initialize":
            if self.negotiated:return error(i,-32600,"Already initialized")
            v=params.get("protocolVersion")
            if not isinstance(v,str):return error(i,-32602,"Missing protocol version")
            self.negotiated=True
            return reply(i,{"protocolVersion":v if v in VERSIONS else VERSIONS[0],
                            "capabilities":{"tools":{}},"serverInfo":{"name":"white-rose-local","version":"0.2.0"}})
        if method=="ping":return reply(i,{})
        if not self.ready:return error(i,-32002,"Session not initialized")
        if method=="tools/list":return reply(i,{"tools":TOOLS})
        if method!="tools/call":return error(i,-32601,"Method not found")
        name=params.get("name");a=params.get("arguments",{})
        if not isinstance(a,dict):return error(i,-32602,"Invalid arguments")
        try:
            if name=="white_rose_capabilities" and not a: result=core.capabilities()
            elif name=="white_rose_plan" and set(a)=={"task"}:result=core.plan(a["task"])
            elif name=="white_rose_describe" and set(a)=={"capability"}:result=agent_index.describe(a["capability"])
            elif name=="white_rose_run" and set(a)=={"capability","payload"}:result=core.execute(a["capability"],a["payload"])
            else:return error(i,-32602,"Unknown tool or arguments")
            rendered=encoded(result)
            if len(rendered)>1_500_000: raise ValueError("result too large for MCP; use the local CLI")
            return reply(i,{"content":[{"type":"text","text":rendered}]})
        except (ValueError,KeyError,TypeError,OverflowError,RecursionError) as exc:
            return reply(i,{"isError":True,"content":[{"type":"text","text":str(exc)}]})

def main():
    session=Session(); reader=sys.stdin.buffer
    while line:=reader.readline(MAX_LINE+1):
        if len(line)>MAX_LINE:
            while line and not line.endswith(b"\n"): line=reader.readline(MAX_LINE+1)
            out=error(None,-32700,"Input line too large")
        else:
            try:out=session.handle(json.loads(line))
            except (ValueError,RecursionError):out=error(None,-32700,"Parse error")
        if out is not None:
            sys.stdout.buffer.write(encoded(out).encode("utf-8")+b"\n")
            sys.stdout.buffer.flush()

if __name__=="__main__":main()
