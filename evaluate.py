import csv, json, time
from pathlib import Path
from retrieval import Retriever

BASE=Path(__file__).resolve().parent
def run():
    queries=json.loads((BASE/'data/queries.json').read_text(encoding='utf-8')); retriever=Retriever(); rows=[]; summary=[]
    for mode in ('bm25','vector','graph','hybrid','no_graph','no_vector'):
        times=[]; top1=top3=0; failures=[]
        for q in queries:
            start=time.perf_counter(); found=retriever.search(q['query'],mode,3); ms=(time.perf_counter()-start)*1000
            ids=[x['node_id'] for x in found]; h1=q['expect'] in ids[:1]; h3=q['expect'] in ids[:3]; top1+=h1; top3+=h3; times.append(ms)
            if not h3: failures.append(q['query'])
            rows.append({'mode':mode,**q,'top3_ids':'|'.join(ids),'top1':int(h1),'top3':int(h3),'elapsed_ms':round(ms,4)})
        summary.append({'mode':mode,'top1':top1,'top3':top3,'total':len(queries),'mean_ms':round(sum(times)/len(times),4),'failures':'；'.join(failures)})
    target=BASE/'results'; target.mkdir(exist_ok=True)
    for name,data in [('details.csv',rows),('summary.csv',summary)]:
        with (target/name).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=data[0].keys()); writer.writeheader(); writer.writerows(data)
    return summary
if __name__=='__main__':
    for row in run(): print(row)
