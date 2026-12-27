from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rag import answer

app = FastAPI()


class Question(BaseModel):
    text: str


@app.get("/")
def home():
    return {"message": "HR assistant is running"}


@app.post("/ask")
@app.post("/ask")
def ask(q: Question):
    if not q.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    try:
        result = answer(q.text)
    except Exception as e:
        print("Error while answering:", e)
        raise HTTPException(
            status_code=503,
            detail="The assistant is temporarily unavailable. Please try again."
        )
    return {"answer": result}