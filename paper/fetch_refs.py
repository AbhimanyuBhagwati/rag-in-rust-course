"""Build refs.bib from arXiv's own metadata, so no citation is typed from memory."""
import urllib.request, re, xml.etree.ElementTree as E
I = dict(yepes2024="2402.05131",gunther2024late="2409.04701",islam2023financebench="2311.11944",chen2021finqa="2109.00122",zhu2021tatqa="2105.07624",lewis2020rag="2005.11401",liu2023lost="2307.03172",kwon2023vllm="2309.06180",
 gao2022hyde="2212.10496",thakur2021beir="2104.08663",xiao2023bge="2309.07597",reimers2019sbert="1908.10084",bonifacio2022inpars="2202.05144",kusupati2022mrl="2205.13147",wang2020minilm="2002.10957",
 malkov2016hnsw="1603.09320",patel2024acorn="2403.04871",douze2024faiss="2401.08281",nogueira2019bert="1901.04085",sun2023rankgpt="2304.09542",wilson2024resume="2407.20371",kapoor2022leakage="2207.07048",
 miller2024errorbars="2411.00640",waudbysmith2020betting="2010.09686",johari2015always="1512.04922",zheng2023judge="2306.05685",siliconbench="2609.19169",yang2025qwen3="2505.09388",honeybee2025="2505.01538",policyaware2026="2606.19803",pathfinder2025="2511.00995",pdfchunk2026="2604.12047",confit2026="2605.09760",promptworse2023="2311.11123",retain2024="2409.03928",wang2023query2doc="2303.07678",nondet2025="2506.09501")
u="https://export.arxiv.org/api/query?max_results=60&id_list="+",".join(I.values()); r=E.fromstring(urllib.request.urlopen(u,timeout=60).read()); N={'a':'http://www.w3.org/2005/Atom'}; G={}
for e in r.findall('a:entry',N): G[re.search(r'abs/(.+?)(v\d+)?$',e.find('a:id',N).text)[1]]=e
o=open('paper/refs.bib','w')
for k,i in I.items():
    e=G.get(i)
    if e is None: print('MISSING',k,i); continue
    t=' '.join(e.find('a:title',N).text.split()); a=[x.find('a:name',N).text for x in e.findall('a:author',N)]; y=e.find('a:published',N).text[:4]; print(k,'|',t,'|',a[0],y)
    o.write("@misc{%s,\n title={{%s}},\n author={%s},\n year={%s},\n eprint={%s},\n archivePrefix={arXiv}\n}\n"%(k,t.replace('&','\\&'),' and '.join(a[:12]+(['others'] if len(a)>12 else [])),y,i))
