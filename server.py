from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
from pathlib import Path
from retrieval import Retriever
from evaluate import run

BASE=Path(__file__).resolve().parent
R=Retriever()
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(BASE),**kwargs)
    def send_json(self,obj):
        body=json.dumps(obj,ensure_ascii=False).encode('utf-8'); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        u=urlparse(self.path); q=parse_qs(u.query)
        if u.path=='/api/stats': return self.send_json({'blocks':len(R.nodes),'courses':sorted(set(n['course'] for n in R.nodes))})
        if u.path=='/api/search': return self.send_json(R.search(q.get('q',[''])[0],q.get('mode',['hybrid'])[0],3,q.get('course',[''])[0]))
        if u.path=='/api/evaluate': return self.send_json(run())
        if u.path=='/api/learn':
            n=R.byid.get(q.get('id',[''])[0]);
            if not n: return self.send_json({'error':'知识点不存在'})
            refs=R.search(n['name'],'hybrid',3,n['course']); item=(n.get('items') or [{'q':'这个知识点需要进一步练习。','options':[],'explain':'当前知识点未配置题目。'}])[0]
            return self.send_json({'planner':'先了解前置知识，再学习'+n['name'],'curator':refs,'tutor':n['summary']+' 易错点：'+n['pitfall'],'tester':item,'analyst':'练习尚未作答，学习状态未更新。'})
        return super().do_GET()
if __name__=='__main__':
    print('实验网页：http://127.0.0.1:8765',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
