from fastapi import FastAPI

app = FastAPI(title="NoteDeck API", version="0.1.0")


@app.get("/health")
def health() -> dict:
    """Liveness check used by Docker, Kubernetes and monitoring."""
    return {"status": "ok"}