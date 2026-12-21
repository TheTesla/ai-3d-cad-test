"""Run the Adversarial Critic role on our own protocol/results and save the review."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import ROOT, read_role, call

def main():
    parts = []
    for fn in ["docs/STRATEGY.md", "docs/CRITIQUE.md", "docs/RESULTS.md", "docs/FINDINGS.md"]:
        p = os.path.join(ROOT, fn)
        if os.path.exists(p):
            parts.append(f"=== {fn} ===\n" + open(p).read())
    context = "\n\n".join(parts)
    if len(context) > 60000:
        context = context[:60000]
    out = ["# Adversarial Critic Review (R6)\n",
           "Automatisch eingeholte Red-Team-Kritik (Modelle: GLM-5.3-Flash, DeepSeek-V4.1-Flash) auf Protokoll und Ergebnisse. Die Antworten sind Rohgutachten; meine Einordnung folgt in der Publikation.\n"]
    for mk in ["glm", "deepseek"]:
        resp = call(mk, [{"role": "system", "content": read_role("adversarial_critic")},
                         {"role": "user", "content": "Hier sind Protokoll und Ergebnisse:\n\n" + context}],
                    temperature=0.2, max_tokens=8192)
        out.append(f"\n## Gutachten: {mk}\n")
        out.append(resp.get("content", resp.get("error", "")))
        print("critic", mk, "ok", resp.get("ok"), "tokens", (resp.get("usage") or {}).get("total_tokens"))
    open(os.path.join(ROOT, "docs", "CRITIC_REVIEW.md"), "w").write("\n".join(out) + "\n")
    print("wrote docs/CRITIC_REVIEW.md")

if __name__ == "__main__":
    main()
