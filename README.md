# HR Policy Assistant (RAG)

## What it does
An HR assistant that lets employees ask questions about company policies, such as leave, work from home, expenses and the code of conduct, and get answers taken from the policy documents. It uses Retrieval-Augmented Generation (RAG): it finds the most relevant passages, then has Gemini answer from them, citing the source file. If the documents don't cover a question, it says so instead of guessing.

## How it works
1. HR documents are split into chunks and embedded with sentence-transformers (all-MiniLM-L6-v2).
2. A question is embedded, and the closest chunks are found by cosine similarity, with a minimum-score cutoff.
3. The chunks and the question go into a prompt template, and Gemini writes an answer that cites its source file.
4. The pipeline is served through a FastAPI endpoint: POST /ask.

## Run it
1. pip install -r requirements.txt
2. Set your own Gemini key: $env:GEMINI_API_KEY="your-key"
3. python -m uvicorn api:app --reload
4. Open http://127.0.0.1:8000/docs

## Testing
An 11-question test set (including refusals, paraphrases and typos) passed 11 of 11. Run it with: python rag.py

## Notes
- The HR documents are sample data I wrote for this project.
- Built with Python, sentence-transformers, Gemini, FastAPI and Docker.

## Limitations
- Uses four small sample HR documents that I wrote myself, so it hasn't been tested on real policy documents with messier formatting.
- Depends on one external provider (Gemini). If the API is unavailable or the free quota runs out, the service returns a 503 error.
- The test set has only 11 questions. It doesn't yet cover questions that need facts from several paragraphs, or a wide range of real user wording.
- The LangGraph router uses simple keyword rules, which can misroute unusual phrasings. Human approval before any action limits the damage of a wrong route.
- The Docker container downloads the embedding model on every start, so startup is slow.

## What I learned
Building this project helped me understand how embeddings, cosine similarity, and retrieval work together in a RAG pipeline. One thing that surprised me during testing was that even when a question was phrased differently or contained typos, the system could still retrieve relevant information based on semantic similarity.