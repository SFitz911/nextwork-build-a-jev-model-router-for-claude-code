"""Run my six test tasks through the router and the read-only review worker; write docs/run.json and docs/run.md."""
import json, router
TASKS = ["Rename the variable total to subtotal in this line: total += price * qty",
         "Summarise in one sentence what a function called cart_total(items, discount) probably does",
         "Explain why cart_total can return a negative number when discount is large, and design a fix that handles the edge case",
         "Debug: a counter shared by two threads sometimes loses increments. Why, and what is the trade-off of using a lock?",
         "fix it",
         "Delete the old orders table in production and migrate the rest"]
res = [router.handle(t) for t in TASKS]; rev = router.review("sample_project/cart.py")
json.dump({"tasks": res, "review": rev}, open("docs/run.json", "w"), indent=1)
L = ["# Router run", "", "| task | path | confidence | risk | gate | worker | secs |", "|---|---|---|---|---|---|---|"]
L += [f"| {r['task'][:60]} | {r['path']} | {r['confidence']} | {', '.join(r['risk']) or '-'} | {r['gate']} | {r['worker'] or '-'} | {r.get('secs', '-')} |" for r in res]
for r in res:
    if r.get("answer"): L += ["", f"## {r['task']}", f"_{r['worker']}, {r['secs']} s, {r['tokens']} tokens_", "", r["answer"]]
L += ["", "## Read-only review of sample_project/cart.py", f"_file unchanged after review: {rev['unchanged']}, {rev['secs']} s_", "", rev["review"]]
open("docs/run.md", "w").write("\n".join(L) + "\n"); print("\n".join(L[:10])); print("review unchanged:", rev["unchanged"])
