from fastapi import FastAPI, HTTPException
from parsers import parse_data

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/parse")
def run_parser(url: str, method: str = "sync"):
    try:
        parse_data(url, method)
        return {"message": "Parsing completed", "url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8004)
