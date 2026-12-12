from fastapi import FastAPI

app = FastAPI(title="Eventora API")


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "Eventora",
    }
