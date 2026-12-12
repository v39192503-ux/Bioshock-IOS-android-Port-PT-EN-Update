#!/usr/bin/env python3
"""Translate safe, newly discovered BioShock launcher strings via an OpenAI-compatible API."""
import argparse,json,os,re,sys,time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
HERE=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(HERE))
from bioshock_patcher import translate

def request_batch(strings,endpoint,key,model):
    prompt=("Translate BioShock launcher UI strings from English to natural Brazilian Portuguese (PT-BR). "
    "Return ONLY a JSON object mapping every exact original string to its translation. Keep mobile UI concise. "
    "Preserve all placeholders (%s, %d, %f, positional formats), newlines, edge spaces, quotes, parentheses and punctuation exactly. "
    "Do not translate commands, product names, key names, identifiers, paths, URLs or technical tokens. No explanations.")
    body={"model":model,"temperature":0.1,"response_format":{"type":"json_object"},"messages":[
    {"role":"system","content":prompt},{"role":"user","content":json.dumps(strings,ensure_ascii=False)}]}
    req=Request(endpoint,data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
    try:
        with urlopen(req,timeout=90) as response: payload=json.loads(response.read().decode())
    except HTTPError as e: raise RuntimeError(f"translation API HTTP {e.code}: {e.read().decode('utf-8','replace')[:1000]}")
    except (URLError,TimeoutError) as e: raise RuntimeError(f"translation API connection failed: {e}")
    content=payload["choices"][0]["message"]["content"]
    if isinstance(content,list): content="".join(x.get("text","") for x in content if isinstance(x,dict))
    content=re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$","",content,flags=re.I)
    result=json.loads(content)
    if not isinstance(result,dict): raise RuntimeError("API response must be a JSON object")
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--candidate-files",nargs="+",required=True); ap.add_argument("--version",required=True); ap.add_argument("--config",default=str(HERE/"data/config.json")); ap.add_argument("--batch-size",type=int,default=25); a=ap.parse_args()
    cfg=translate.load_config(a.config); candidates=set(); blocked={}
    for fn in a.candidate_files:
        data=json.loads(Path(fn).read_text(encoding="utf-8"))
        for key,meta in data.items():
            risk=meta.get("risky",[]) if isinstance(meta,dict) else ["invalid candidate"]
            if risk: blocked.setdefault(key,set()).update(risk)
            else: candidates.add(key)
    for key in list(candidates):
        if key in set(cfg.get("never_translate",[])) or translate.looks_like_identifier(key):
            blocked.setdefault(key,set()).add("never_translate/identifier guard"); candidates.discard(key)
    safe=sorted(candidates)
    if not safe: print("No safe untranslated launcher strings found."); return
    key=os.environ.get("BIOSHOCK_TRANSLATION_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not key: raise SystemExit(f"{len(safe)} safe new launcher strings found. Configure GitHub Actions secret BIOSHOCK_TRANSLATION_API_KEY; no incomplete APK will be released.")
    endpoint=os.environ.get("BIOSHOCK_TRANSLATION_API_URL") or "https://api.openai.com/v1/chat/completions"; model=os.environ.get("BIOSHOCK_TRANSLATION_MODEL") or "gpt-4o-mini"
    version=re.sub(r"[^0-9A-Za-z._-]+","_",a.version); out=HERE/"data"/("translations_ptbr_auto_v"+version.replace(".","_")+".json")
    translated=json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}; failures=[]
    for start in range(0,len(safe),a.batch_size):
        batch=safe[start:start+a.batch_size]
        try:
            response=request_batch(batch,endpoint,key,model)
            if set(response)!=set(batch): raise RuntimeError("API response keys do not exactly match requested strings")
            for source in batch:
                target=response[source]
                if not isinstance(target,str) or not target.strip(): raise RuntimeError(f"empty translation for {source!r}")
                # Restore exact leading/trailing spaces if the model trimmed a concatenated UI fragment.
                leading=len(source)-len(source.lstrip(' ')); trailing=len(source)-len(source.rstrip(' '))
                target=target.strip(' ')
                target=(' '*leading)+target+(' '*trailing)
                bad=translate.validate_pair(source,target)
                if bad: raise RuntimeError(f"format validation failed for {source!r}: {bad}")
                translated[source]=target
            print(f"Translated batch {start//a.batch_size+1}: {len(batch)} strings")
        except Exception as e: failures.append(str(e)); break
        time.sleep(0.15)
    out.write_text(json.dumps(translated,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if failures: raise SystemExit("Translation stopped; partial dictionary saved for review: "+failures[0])
    rel="data/"+out.name; config_path=Path(a.config); raw=json.loads(config_path.read_text(encoding="utf-8"))
    if rel not in raw["translation_files"]: raw["translation_files"].append(rel)
    config_path.write_text(json.dumps(raw,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PASS: {len(translated)} versioned translations saved in {rel}; {len(blocked)} protected candidates were not translated.")
if __name__=="__main__": main()
