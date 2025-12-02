"""
FastAPI server for K8s resource optimizer
"""
import logging
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import time

from src.analyzer import ResourceAnalyzer
from src.optimizer import ResourceOptimizer, BinPackingOptimizer
from src.utils.config import load_config

# Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

app = FastAPI(
    title="K8s Resource Optimizer API",
    description="REST API for analyzing and optimizing Kubernetes resources",
    version="0.3.1"
)

# Load configuration
config = load_config()

logger = logging.getLogger(__name__)


class AnalyzeRequest(BaseModel):
    namespace: str
    days: Optional[int] = 7


class OptimizeRequest(BaseModel):
    namespace: str
    enable_bin_packing: bool = True


@app.middleware("http")
async def metrics_middleware(request, call_next):
    """Record metrics for each request"""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
    REQUEST_DURATION.observe(duration)
    
    return response


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "K8s Resource Optimizer API",
        "version": "0.3.1",
        "endpoints": {
            "analyze": "/api/v1/analyze/{namespace}",
            "recommendations": "/api/v1/recommendations/{namespace}",
            "optimize": "/api/v1/optimize",
            "metrics": "/metrics"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/api/v1/analyze/{namespace}")
async def analyze_namespace(
    namespace: str,
    days: int = Query(default=7, ge=1, le=30)
):
    """
    Analyze resource usage for pods in namespace
    
    Args:
        namespace: Kubernetes namespace
        days: Number of days to analyze (not fully implemented)
    """
    try:
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        
        results = analyzer.analyze_pod_resources(namespace=namespace, days=days)
        
        return JSONResponse(content=results)
    
    except Exception as e:
        logger.error(f"Error analyzing namespace {namespace}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/recommendations/{namespace}")
async def get_recommendations(
    namespace: str,
    safety_margin: float = Query(default=0.2, ge=0.0, le=1.0)
):
    """
    Get resource optimization recommendations for namespace
    
    Args:
        namespace: Kubernetes namespace
        safety_margin: Safety buffer for recommendations (0.2 = 20%)
    """
    try:
        # First analyze
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        analysis = analyzer.analyze_pod_resources(namespace=namespace)
        
        # Generate recommendations
        optimizer = ResourceOptimizer(safety_margin=safety_margin)
        recommendations = optimizer.generate_recommendations(analysis)
        
        return JSONResponse(content=recommendations)
    
    except Exception as e:
        logger.error(f"Error generating recommendations for {namespace}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/optimize")
async def optimize_resources(request: OptimizeRequest):
    """
    Run full optimization including bin packing
    
    Args:
        request: Optimization request parameters
    """
    try:
        # Analyze current state
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        analysis = analyzer.analyze_pod_resources(namespace=request.namespace)
        
        # Get recommendations
        optimizer = ResourceOptimizer(
            safety_margin=config.get('optimizer', {}).get('safety_margin', 0.2)
        )
        recommendations = optimizer.generate_recommendations(analysis)
        
        result = {
            'namespace': request.namespace,
            'recommendations': recommendations
        }
        
        # Bin packing optimization
        if request.enable_bin_packing:
            nodes = analyzer.get_node_capacity()
            bin_optimizer = BinPackingOptimizer(
                target_utilization=config.get('optimizer', {}).get('target_utilization', 0.8)
            )
            
            placement = bin_optimizer.optimize_placement(
                analysis['pods'],
                nodes
            )
            
            result['bin_packing'] = placement
        
        return JSONResponse(content=result)
    
    except Exception as e:
        logger.error(f"Error optimizing resources: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/api/v1/namespaces")
async def list_namespaces():
    """List all namespaces in cluster"""
    try:
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        
        namespaces = analyzer.v1.list_namespace()
        ns_list = [ns.metadata.name for ns in namespaces.items]
        
        return {"namespaces": ns_list}
    
    except Exception as e:
        logger.error(f"Error listing namespaces: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    host = config.get('api', {}).get('host', '0.0.0.0')
    port = config.get('api', {}).get('port', 8000)
    
    uvicorn.run(app, host=host, port=port)
