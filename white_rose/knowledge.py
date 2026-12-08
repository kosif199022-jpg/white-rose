"""Rank explicit, user-supplied rule texts without reading files or calling a model."""
import re
import unicodedata


def tokens(s):
    s=unicodedata.normalize("NFKC",s).casefold()
    s=re.sub("[\u064b-\u065f\u0670ـ]","",s).translate(str.maketrans("أإآى","اااي"))
    raw=set(re.findall(r"[^\W_]+",s))
    terms=set(raw)
    for token in raw:
        if not re.fullmatch(r"[ء-ي]+",token): continue
        for prefix in ("وال","فال","بال","كال","ال"):
            if token.startswith(prefix) and len(token)-len(prefix)>=3:
                terms.add(token[len(prefix):])
                break
    return terms


def retrieve(payload):
    q=payload.get("query")
    rules=payload.get("rules")
    limit=payload.get("limit",5)
    if not isinstance(q,str) or not 1<=len(q)<=2000 or not isinstance(rules,list) or len(rules)>10000:
        raise ValueError("supply a query and up to 10,000 rules")
    if type(limit) is not int or not 1<=limit<=30: raise ValueError("limit must be 1–30")
    query=tokens(q)
    ranked=[]
    for r in rules:
        if not isinstance(r,dict): raise ValueError("rule must be an object")
        fields=[r.get(k) for k in ("id","title","text","source")]
        if any(not isinstance(x,str) or not 1<=len(x)<=6000 for x in fields):
            raise ValueError("rule needs bounded id, title, text and source")
        i,title,body,source=fields
        score=3*len(query&tokens(title))+len(query&tokens(body))
        if score: ranked.append({"id":i,"title":title,"source":source,"score":score,"text":body})
    ranked.sort(key=lambda a:(-a["score"],a["id"]))
    return {"type":"ranked_rules","matches":ranked[:limit],"no_match":not ranked,"method":"lexical; not verification of claim"}

HANDLERS={"think.retrieve_rules":retrieve}
