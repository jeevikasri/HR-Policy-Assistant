import os
chunks=[]

for name in os.listdir("docs"):
    if name.endswith(".txt"):
        with open("docs/"+name, "r", encoding="utf-8")as file:
            text=file.read()
        print(f"{name}:{len(text)} character")    
        lines=text.splitlines()
        for line in lines:
            line=line.strip()
            if len(line)>=50:
                chunks.append({
                    "source": name,
                    "text": line
                })       
print("total chunk:" ,len(chunks))

from sentence_transformers import util
from sentence_transformers import SentenceTransformer
model=SentenceTransformer("all-MiniLM-L6-v2")
texts=[chunk["text"] for chunk in chunks]
embeddings=model.encode(texts)
print(embeddings.shape)

def search(question, min_score=0.15):
    q_vec=model.encode(question)
    scores=util.cos_sim(q_vec,embeddings)[0]
    top=scores.argsort(descending=True)[:3]

    results=[]

    for i in top:
        if scores[i]>=min_score:
            results.append({
            "source": chunks[i]["source"],
            "text": chunks[i]["text"],
            "score":float(scores[i])
        })
    return results

def build_prompt(question, results):
    context = ""
    for r in results:
        context += f"[{r['source']}]\n{r['text']}\n\n"

    with open("prompt_template.txt", "r", encoding="utf-8") as f:
        template = f.read()
    return template.format(context=context, question=question)

from google import genai
client=genai.Client()

def answer(question):
    results = search(question)
    print("\nRetrieved documents:")
    for r in results:
        print("Source:", r["source"])
        print("Text:", r["text"])
        print("Score:", round(r["score"], 3))
        print("-------------------")

    if len(results) == 0:
        return "I couldn't find this in the HR documents."
    prompt = build_prompt(question, results)
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt
    )
    return response.text

if __name__ == "__main__":
    tests = [
        {"q": "How many sick leaves do I get per year?", "expect": "10"},
        {"q": "How many casual leaves do I get?", "expect": "12"},
        {"q": "What is the daily meal allowance for business travel?", "expect": "800"},
        {"q": "What are the core online hours for remote work?", "expect": "4:00"},
        {"q": "How soon must I report suspected data loss?", "expect": "1 hour"},
        {"q": "How many days do I have to submit an expense claim?", "expect": "30"},
        {"q": "How many days of maternity leave do I get?", "expect": "find this in the HR documents"},
        {"q": "What is the hotel reimbursement limit?", "expect": "find this in the HR documents"},
        {"q": "How much time off can I take each year if I am ill?", "expect": "10"},
        {"q": "How many casul leavs do I get?", "expect": "12"},
        {"q": "Can I work from another country?", "expect": "10 working days"},
    ]

    passed = 0
    for t in tests:
        reply = answer(t["q"])
        ok = t["expect"].lower() in reply.lower()
        if ok:
            passed += 1
        else:
            print("   REPLY WAS:", reply)
        print("PASS" if ok else "FAIL", "-", t["q"])

    print(passed, "of", len(tests), "passed")

#test condition
"""passed = 0
for t in tests:
    reply = answer(t["q"])
    ok =  t["expect"].lower() in reply.lower()
    print("Reply was:",reply)
    if ok:
        passed += 1
    print("PASS" if ok else "FAIL", "-", t["q"])

print(passed, "of", len(tests), "passed")"""