import json,sys
t=json.load(open('trie.json'))['root']
def tem(w):
    n=t
    for c in w:
        n=n['children'].get(c)
        if n is None:return False
    return bool(n.get('end'))
def pre(w):
    n=t
    for c in w:
        n=n['children'].get(c)
        if n is None:return []
    r=[]
    def d(n,s):
        if n.get('end'):r.append(s)
        for k,v in n['children'].items():d(v,s+k)
    d(n,w);return r
if __name__=='__main__':
    for w in sys.argv[1:]:
        print(w,'SIM' if tem(w) else 'nao '+str(pre(w[:max(3,len(w)-2)])[:14]))
