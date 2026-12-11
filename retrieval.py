import json, math, re, hashlib
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
def load():
    nodes = json.loads((BASE/'data/courses.json').read_text(encoding='utf-8'))
    new = json.loads((BASE/'data/kg_mycourse.json').read_text(encoding='utf-8'))
    nodes += [dict(n, course=new['subject']) for n in new['nodes']]
    return nodes

def tokens(text):
    text = re.sub(r'[^\w\u4e00-\u9fff]', '', text.lower())
    return [text[i:i+2] for i in range(len(text)-1)] or ([text] if text else [])

class Retriever:
    def __init__(self):
        self.nodes = load(); self.byid = {n['id']: n for n in self.nodes}
        self.docs = [tokens(n['name'] + ' ' + n['summary'] + ' ' + n['pitfall']) for n in self.nodes]
        self.df = Counter(t for doc in self.docs for t in set(doc))
        self.avg = sum(map(len,self.docs))/len(self.docs)
        self.vectors = [self.vector(d) for d in self.docs]
    def vector(self, words):
        v = defaultdict(float)
        for w,c in Counter(words).items():
            h = int.from_bytes(hashlib.md5(w.encode()).digest()[:4], 'big') % 2048
            v[h] += c * (math.log((len(self.docs)+1)/(self.df.get(w,0)+1))+1)
        norm = math.sqrt(sum(x*x for x in v.values())) or 1
        return {k:x/norm for k,x in v.items()}
    def search(self, query, mode='hybrid', top_k=3, course=''):
        if not query.strip(): return []
        q=tokens(query); qv=self.vector(q); candidates=[i for i,n in enumerate(self.nodes) if not course or n['course']==course]
        scores={}
        for i in candidates:
            counts=Counter(self.docs[i]); dl=len(self.docs[i]); bm=0
            for term in q:
                f=counts[term]
                if f: bm += math.log(1+(len(self.docs)-self.df[term]+.5)/(self.df[term]+.5))*f*2.2/(f+1.2*(.25+.75*dl/self.avg))
            bm += 0.5*sum(1 for term in q if term in tokens(self.nodes[i]['name']))
            vec=sum(x*self.vectors[i].get(k,0) for k,x in qv.items())
            scores[i]={'bm25':bm,'vector':vec,'graph':0.0}
        # Seed selection uses lexical score; graph expands one prerequisite or successor hop.
        seeds=sorted(candidates,key=lambda i:(-scores[i]['bm25'],i))[:3]
        for seed in seeds:
            if scores[seed]['bm25']<=0: continue
            sid=self.nodes[seed]['id']; scores[seed]['graph']+=scores[seed]['bm25']
            for i in candidates:
                if self.nodes[i]['id'] in self.nodes[seed]['requires'] or sid in self.nodes[i]['requires']:
                    scores[i]['graph']+=scores[seed]['bm25']*.35
        ranks={}
        for channel in ('bm25','vector','graph'):
            order=sorted((i for i in candidates if scores[i][channel]>0),key=lambda i:(-scores[i][channel],i))
            ranks[channel]={i:j+1 for j,i in enumerate(order)}
        active={'bm25':['bm25'],'vector':['vector'],'graph':['graph'],'hybrid':['bm25','vector','graph'],'no_graph':['bm25','vector'],'no_vector':['bm25','graph']}.get(mode)
        if active is None: raise ValueError('unknown mode')
        def value(i):
            return scores[i][active[0]] if len(active)==1 else sum(1/(60+ranks[c][i]) for c in active if i in ranks[c])
        ordered=sorted((i for i in candidates if value(i)>0),key=lambda i:(-value(i),i))[:top_k]
        return [dict(node_id=self.nodes[i]['id'],name=self.nodes[i]['name'],course=self.nodes[i]['course'],summary=self.nodes[i]['summary'],score=round(value(i),6),signals={c:{'score':round(scores[i][c],6),'rank':ranks[c].get(i)} for c in ('bm25','vector','graph')}) for i in ordered]
