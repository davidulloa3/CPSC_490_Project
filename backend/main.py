from fastapi import FastAPI

app = FastAPI(
    title="Stock Signal Generator",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "message": "Stock Signal Generator API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok"
    }