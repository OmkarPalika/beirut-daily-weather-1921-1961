# python score_check.py ANSWERS.txt   scores answers copied from human-check.html
import json,re,sys,os
from math import comb
def low(k,n):                                  # exact one-sided 95% lower limit
    a,b=0,1
    for _ in range(60):
        p=(a+b)/2
        if sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))<.05: a=p
        else: b=p
    return a
def score(text,key):
    assert re.search(r"beirut-check (\w+)",text)[1]==key["id"],"answers belong to a different set"
    A={int(a):b for a,b in re.findall(r"(\d+)=(\S*)",text)};R=[(n,A.get(n,""),c) for n,c in enumerate(key["cells"],1)]
    read=[x for x in R if x[1] not in("","?")];return read,[x for x in read if x[1]!=x[2][3]],sum(x[1]=="?" for x in R),sum(x[1]=="" for x in R)
if __name__=="__main__":
    key=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"human-check-key.json")));read,bad,u,e=score(open(sys.argv[1],encoding="utf-8").read(),key);n=len(read);k=n-len(bad)
    print(f"{k} of {n} agree"+(f" ({100*k/n:.1f}%), 95% lower limit {100*low(k,n):.1f}%" if n else "")+f"; unreadable {u}, unanswered {e}")
    for j,a,c in bad: print(f"  number {j}: person {a}, computer {c[3]}  ({c[0]} {c[1]} day {c[2]+1}, rule {c[4]})")
