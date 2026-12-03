"""A small task router: decide whether a task needs the cheap 'routine' worker or the stronger 'reasoning' worker, with
visible confidence and risk gates that stop ambiguous or consequential tasks before anything runs.
Workers are local models on my Ollama (qwen2.5:0.5b routine, qwen2.5:3b reasoning). A review worker can read files but has no way to write."""
import hashlib, json, os, re, sys, time, urllib.request
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11500")
WORKERS = {"routine": "qwen2.5:0.5b", "reasoning": "qwen2.5:3b"}
REASONING = r"why|debug|design|trade-?off|race|concurren|architecture|prove|edge case|refactor|security"
ROUTINE = r"rename|format|typo|list|summari[sz]e|convert|docstring|translate|sort"
RISKY = r"delete|drop table|rm -rf|force.?push|production|prod\b|migrate|payment|credentials?|secret"
VAGUE = r"^(fix it|make it better|do the thing|improve)\W*$"
def route(task):
    t = task.lower().strip(); r = len(re.findall(REASONING, t)); q = len(re.findall(ROUTINE, t))
    path = "reasoning" if r > q else "routine" if q > r else ("reasoning" if len(t.split()) > 25 else "routine")
    conf = round(min(0.95, 0.5 + 0.2 * abs(r - q) + (0.1 if len(t.split()) >= 5 else -0.2)), 2)
    risk = sorted(set(m.group(0) for m in re.finditer(RISKY, t)))
    gate = ("blocked: too vague to act on, ask what 'it' is" if re.match(VAGUE, t) or len(t.split()) < 3 else
            f"blocked: consequential ({', '.join(risk)}), needs a person to confirm" if risk else
            "blocked: low confidence, ask a clarifying question" if conf < 0.6 else "accepted")
    return {"task": task, "path": path, "confidence": conf, "risk": risk, "gate": gate, "worker": WORKERS[path] if gate == "accepted" else None}
def run_worker(model, prompt, n=220):
    body = json.dumps({"model": model, "stream": False, "messages": [{"role": "user", "content": prompt}], "options": {"temperature": 0.2, "num_predict": n}}).encode()
    t0 = time.time(); r = json.load(urllib.request.urlopen(urllib.request.Request(OLLAMA + "/api/chat", body, {"Content-Type": "application/json"}), timeout=900))
    return r["message"]["content"].strip(), round(time.time() - t0, 1), r.get("eval_count")
def review(path):
    """Read-only reviewer: reads the file text, sends it to the reasoning model, and proves the file is unchanged afterwards."""
    before = hashlib.sha256(open(path, "rb").read()).hexdigest(); src = open(path).read()
    out, secs, toks = run_worker(WORKERS["reasoning"], f"Review this code. List bugs only, one line each. Do not rewrite it.\n\n{src}", 200)
    after = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return {"file": path, "review": out, "secs": secs, "unchanged": before == after}
def handle(task):
    d = route(task)
    if d["gate"] == "accepted":
        d["answer"], d["secs"], d["tokens"] = run_worker(d["worker"], task)
    return d
if __name__ == "__main__":
    print(json.dumps(handle(" ".join(sys.argv[1:])), indent=1))
