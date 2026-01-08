"""
FastAPI server
"""
from fastapi import FastAPI

app = FastAPI(title="K8s Resource Optimizer")

@app.get("/")
def read_root():
    return {"message": "K8s Resource Optimizer API"}

@app.get("/api/v1/analyze/{namespace}")
def analyze_namespace(namespace: str):
    return {"namespace": namespace, "status": "analyzing"}
