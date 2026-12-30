"""
LENR_Sim_App FastAPI Backend
Main Application Entry Point
"""

import os
import gc
import psutil
import time
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

# Import routers - using relative imports
from .routers import physics_router, fitting_router, logging_router, diagnostics_router
from .routers.multi_physics_routes import router as multi_physics_router
from .routers.visualization_routes import router as visualization_router
from .routers import result_visualization_routes  # Add this import
from .routers.mock_simulation_router import router as mock_simulation_router  # Mock simulation router
from .routers.physics_simulation_router import router as physics_simulation_router  # Real physics calculations
from .routers.websocket_router import router as websocket_router  # WebSocket for real-time updates
from .routers.shared_simulation_router import router as shared_simulation_router  # Shared simulation storage and matching
from .routers.analytics_routes import router as analytics_router  # Analytics dashboard (v0.2.3-beta)

# Import unified simulation router
try:
    from .api.routes.unified_simulation import router as unified_simulation_router
except ImportError as e:
    print(f"Warning: Could not import unified_simulation_router: {e}")
    unified_simulation_router = None

# Import theory testbed router (v0.3.0-beta)
try:
    from .api.routes.physics import router as theory_physics_router
except ImportError as e:
    print(f"Warning: Could not import theory_physics_router: {e}")
    theory_physics_router = None

# Import docs router (serve markdown from project docs)
try:
    from .api.routes.docs_routes import router as docs_router
except ImportError as e:
    print(f"Warning: Could not import docs_router: {e}")
    docs_router = None

# Import UMLENR benchmark pack router (P1–P6 honesty-gated zip)
try:
    from .api.routes.benchmark_packs import router as benchmark_packs_router
except ImportError as e:
    print(f"Warning: Could not import benchmark_packs_router: {e}")
    benchmark_packs_router = None

# Public runtime / version manifest (Review 02 R2-12)
try:
    from .api.routes.version_routes import router as version_router
except ImportError as e:
    print(f"Warning: Could not import version_router: {e}")
    version_router = None

# Review 03 M07 consistency calculator (conditional requirements, not yields)
try:
    from .api.routes.consistency_calculator import router as consistency_calculator_router
except ImportError as e:
    print(f"Warning: Could not import consistency_calculator_router: {e}")
    consistency_calculator_router = None

# Review 03 P2 Takahashi TSC paper-benchmark panel (paper model estimates)
try:
    from .api.routes.tsc_paper_benchmark import router as tsc_paper_benchmark_router
except ImportError as e:
    print(f"Warning: Could not import tsc_paper_benchmark_router: {e}")
    tsc_paper_benchmark_router = None

# v0.4.4 Phase 4 computational comparison table (model comparison, not a posterior)
try:
    from .api.routes.computational_comparison import router as computational_comparison_router
except ImportError as e:
    print(f"Warning: Could not import computational_comparison_router: {e}")
    computational_comparison_router = None

# v0.4.4 Phase 5 laboratory experiment coverage (read-only)
try:
    from .api.routes.experiment_coverage import router as experiment_coverage_router
except ImportError as e:
    print(f"Warning: Could not import experiment_coverage_router: {e}")
    experiment_coverage_router = None

# Import database manager (v0.2.3-beta)
from .core.database import db_manager, get_database_url

# Import middleware - using relative imports
from .api.middleware.timeout import TimeoutMiddleware
from .core.middleware import setup_middlewares

# Import configuration - using relative imports
from .core.config import settings, EnvironmentType, openapi_surface

# Import logging - using relative imports
from .utils.logging import setup_logger

# Import enhanced memory monitoring - using relative imports
from .utils.memory_monitor import (
    start_memory_monitoring, 
    stop_memory_monitoring, 
    perform_gc_cleanup,
    get_memory_usage
)

# Import cache management - using relative imports
try:
    from .utils.simulation_cache import (
        clear_cache,
        remove_expired_items,
        get_cache_stats
    )
    cache_available = True
except ImportError:
    cache_available = False

# Import custom OpenAPI configuration - using relative imports
from .api.openapi import custom_openapi
from .api.routes.physics import preload_physics_components

# Set up loggers (JSON format in staging/production for log aggregation).
# Level from LENR_LOG_LEVEL; never log secrets in these streams.
app_logger = setup_logger(
    "app",
    "logs/app.log",
    level=settings.LOG_LEVEL,
    json_format=settings.LOG_JSON_FORMAT,
)
error_logger = setup_logger(
    "error",
    "logs/errors.log",
    level="ERROR",
    json_format=settings.LOG_JSON_FORMAT,
)
fitting_logger = setup_logger(
    "fitting",
    "logs/fitting.log",
    level=settings.LOG_LEVEL,
    json_format=settings.LOG_JSON_FORMAT,
)
performance_logger = setup_logger(
    "performance",
    "logs/performance.log",
    level=settings.LOG_LEVEL,
    json_format=settings.LOG_JSON_FORMAT,
)

# Performance monitoring middleware
class PerformanceMiddleware(BaseHTTPMiddleware):
    """Middleware to monitor API performance"""
    
    def __init__(self, app, minimum_time=1.0):
        super().__init__(app)
        self.minimum_time = minimum_time
        self.slow_routes = {}
    
    async def dispatch(self, request, call_next):
        # Record start time and memory
        start_time = time.time()
        start_memory = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024
        
        # Process request
        response = await call_next(request)
        
        # Calculate metrics
        process_time = time.time() - start_time
        end_memory = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024
        memory_diff = end_memory - start_memory
        
        # Add performance headers
        response.headers["X-Process-Time"] = str(process_time)
        
        # Log slow requests
        if process_time > self.minimum_time:
            path = request.url.path
            method = request.method
            route_key = f"{method}:{path}"
            
            # Update statistics for this route
            if route_key not in self.slow_routes:
                self.slow_routes[route_key] = {
                    "count": 0,
                    "total_time": 0,
                    "max_time": 0
                }
            
            self.slow_routes[route_key]["count"] += 1
            self.slow_routes[route_key]["total_time"] += process_time
            self.slow_routes[route_key]["max_time"] = max(
                self.slow_routes[route_key]["max_time"], process_time
            )
            
            # Log details
            performance_logger.warning(
                f"Slow request: {method} {path} took {process_time:.2f}s with memory change: {memory_diff:.2f}MB"
            )
        
        return response

# Setup lifespan context
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI
    Manages startup and shutdown events
    """
    # Startup: create necessary directories
    app_logger.info(f"Application starting up in {settings.ENVIRONMENT} mode...")
    static_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
    os.makedirs(os.path.join(static_path, "cluster_fields"), exist_ok=True)
    
    # Create logs directory if it doesn't exist
    logs_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
    os.makedirs(logs_path, exist_ok=True)
    
    # Run garbage collection before starting to ensure a clean state
    gc.collect()
    app_logger.info("Initial garbage collection performed")
    
    # Log memory stats on startup
    memory_info = psutil.virtual_memory()
    app_logger.info(f"System memory: {memory_info.total / (1024**3):.1f}GB total, {memory_info.available / (1024**3):.1f}GB available")
    
    # Start memory monitoring with settings from config
    start_memory_monitoring(
        warning_threshold=settings.MEMORY_WARNING_THRESHOLD,
        critical_threshold=settings.MEMORY_CRITICAL_THRESHOLD,
        check_interval=settings.MEMORY_CHECK_INTERVAL,
        enable_tracemalloc=settings.ENABLE_TRACEMALLOC,
        auto_gc_enabled=settings.ENABLE_AUTO_GC
    )
    app_logger.info("Memory monitoring started")

    # Setup periodic cache cleanup 
    if cache_available:
        # Initial cleanup
        expired = remove_expired_items()
        app_logger.info(f"Initial cache cleanup: {expired} expired items removed")

    # Fail fast if NumPy/SciPy is a hybrid/broken Windows install — otherwise
    # /api/unified/bubble-lattice 500s deep inside SciPy BDF with an opaque
    # "Unable to configure default ndarray.__repr__" RuntimeError.
    try:
        import sys as _sys
        from pathlib import Path as _Path

        _backend_root = _Path(__file__).resolve().parents[1]
        if str(_backend_root) not in _sys.path:
            _sys.path.insert(0, str(_backend_root))
        from check_numeric_stack import check_numeric_stack

        _stack_ok, _stack_detail = check_numeric_stack()
        if _stack_ok:
            app_logger.info("Numeric stack healthy: %s", _stack_detail)
        else:
            app_logger.error(
                "Numeric stack BROKEN (%s). Bubble-lattice will 500 until "
                "backend\\fix_scipy_venv.bat is run.",
                _stack_detail,
            )
    except Exception as e:
        app_logger.warning("Numeric stack check skipped: %s", e)

    # Preload heavy physics singletons during startup to reduce first-request latency.
    try:
        preload_physics_components()
        app_logger.info("Physics components preloaded successfully")
    except Exception as e:
        app_logger.warning(f"Physics preload skipped: {e}")
    
    # Initialize database (v0.2.3-beta) with retry for Docker Swarm
    try:
        database_url = get_database_url()
        db_manager.initialize(
            database_url=database_url,
            echo=settings.DB_ECHO_SQL,
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_timeout=settings.DB_POOL_TIMEOUT,
        )
        # Wait for DB with exponential backoff (critical in Swarm where DB may start late)
        is_postgres = not database_url.startswith("sqlite")
        if is_postgres:
            connected = await db_manager.wait_for_connection(retries=5, base_delay=2.0)
            if not connected:
                app_logger.warning("Database unreachable after retries -- running in degraded mode")
        # Create tables if they don't exist (development / test / sqlite)
        from app.models import database_models as _database_models  # noqa: F401
        env_name = getattr(settings.ENVIRONMENT, "value", str(settings.ENVIRONMENT))
        if env_name in {"development", "test"} or database_url.startswith("sqlite"):
            await db_manager.create_tables()
        app_logger.info("Database initialized successfully")
    except Exception as e:
        app_logger.warning(f"Database initialization skipped: {e}")
    
    yield
    
    # Shutdown: cleanup operations
    stop_memory_monitoring()
    app_logger.info("Memory monitoring stopped")
    
    # Clear all caches if cache management is available
    if cache_available:
        items_cleared = clear_cache()
        app_logger.info(f"Simulation cache cleared: {items_cleared} items removed")
    
    # Close database connections (v0.2.3-beta)
    try:
        await db_manager.close()
        app_logger.info("Database connections closed")
    except Exception as e:
        app_logger.warning(f"Database shutdown warning: {e}")
    
    # Final garbage collection to clean up resources
    collected = gc.collect()
    app_logger.info(f"Final garbage collection performed: {collected} objects collected")
    
    app_logger.info("Application shutting down...")

# Initialize FastAPI app
# redirect_slashes=False avoids 307 redirects that can cause 405 when POST follows redirect
_openapi = openapi_surface(settings.ENVIRONMENT)
app = FastAPI(
    title=settings.APP_NAME,
    description="API for Low Energy Nuclear Reaction simulations",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url=_openapi["docs_url"],
    redoc_url=_openapi["redoc_url"],
    openapi_url=_openapi["openapi_url"],
    redirect_slashes=False,
)

# Set custom OpenAPI schema generator
app.openapi = lambda: custom_openapi(app)

# Add performance monitoring
app.add_middleware(PerformanceMiddleware, minimum_time=1.0)

# Configure timeout middleware with improved path-specific timeouts
# Define paths with custom timeouts or excluded from timeout
timeout_config = {
    # Static and documentation - no timeout
    "/static": None,  # Exclude static files from timeout
    "/docs": None,    # Exclude docs from timeout
    "/api/docs": None,  # Exclude docs from timeout
    "/api/redoc": None,  # Exclude redoc from timeout
    "/openapi.json": None,  # Exclude OpenAPI schema from timeout
    "/api/openapi.json": None,  # Exclude OpenAPI schema from timeout
    
    # Physics endpoints with increased timeouts
    "/api/physics": 180.0,  # Default physics endpoints (180s, increased from 120s)
    "/api/physics/calculate-enhancement": 360.0,  # Enhancement calculations (360s, increased from 300s)
    "/api/physics/material-enhancement": 300.0,  # Material enhancement (300s, increased from 240s)
    "/api/physics/analyze-parameter-sensitivity": 300.0,  # Parameter sensitivity analysis (300s, increased from 240s)
    "/api/physics/tunneling-temperature-pressure": 240.0,  # Tunneling calculations (240s, increased from 180s)
    "/api/physics/quantum-tunneling": 240.0,  # Quantum tunneling (240s, increased from 180s)
    "/api/physics/phonon-nuclear-coupling": 180.0,  # Phonon calculations (180s, increased from 150s)
    
    # Multi-physics with increased timeout
    "/api/multi-physics": 300.0,  # Higher timeout for multi-physics coupling (300s, increased from 180s)
    "/api/multi-physics/simulations": 300.0,  # Higher timeout for simulation creation (300s)
    
    # Other heavy computational endpoints
    "/api/fitting": 300.0,  # Higher timeout for fitting endpoints (300s, increased from 240s)
    
    # Diagnostics endpoints
    "/api/diagnostics": 120.0, # Higher timeout for diagnostics endpoints (120s, increased from 90s)
    "/api/diagnostics/logs": 60.0, # Specific timeout for log viewing (60s, increased from 45s)
    "/api/diagnostics/memory": 60.0, # Specific timeout for memory checks (60s, increased from 30s)
    
    # WebSocket connections
    "/api/visualization/ws": None, # Exclude WebSocket connections from timeout
}

# Add timeout middleware
app.add_middleware(
    TimeoutMiddleware, 
    timeout=settings.DEFAULT_TIMEOUT,  # Default timeout from settings
    exclude_paths=timeout_config
)

# Set up all middleware including CORS, request ID, logging, and performance tracking
setup_middlewares(app)

# Prometheus metrics (optional -- gracefully skip if not installed).
# Not exposed on the public production API.
try:
    from prometheus_fastapi_instrumentator import Instrumentator
    if settings.ENVIRONMENT != EnvironmentType.PRODUCTION:
        instrumentator = Instrumentator(
            should_group_status_codes=True,
            excluded_handlers=["/metrics", "/health", "/api/health", "/docs", "/openapi.json"]
        )
        instrumentator.instrument(app).expose(app, endpoint="/metrics")
except ImportError:
    pass  # prometheus-fastapi-instrumentator optional

# Mount static files with absolute path
static_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
app.mount("/static", StaticFiles(directory=static_path), name="static")

# ── Public API Routers ──────────────────────────────────────────────
# Physics calculation endpoints (core API surface)
app.include_router(
    physics_router,
    prefix="/api/physics",
    tags=["Physics Calculations"],
)
app.include_router(
    physics_simulation_router,
    tags=["Physics Simulations"],
)
app.include_router(
    multi_physics_router,
    prefix="/api/multi-physics",
    tags=["Multi-Physics Coupling"],
)
app.include_router(
    visualization_router,
    prefix="/api/visualization",
    tags=["Visualization"],
)
app.include_router(
    result_visualization_routes.router,
    prefix="/api/results",
    tags=["Result Visualization"],
)
app.include_router(
    shared_simulation_router,
    tags=["Shared Simulations"],
)
app.include_router(
    websocket_router,
    prefix="/api",
    tags=["WebSocket"],
)
app.include_router(
    analytics_router,
    prefix="/api",
    tags=["Analytics"],
)

# Theory testbed API (v0.3.0-beta)
if theory_physics_router:
    try:
        app.include_router(
            theory_physics_router,
            prefix="/api",
            tags=["Theory Testbed"],
        )
        app_logger.info("Theory testbed router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include theory testbed router: {e}")

if consistency_calculator_router:
    try:
        app.include_router(
            consistency_calculator_router,
            prefix="/api",
            tags=["Consistency calculator"],
        )
        app_logger.info("Consistency calculator router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include consistency calculator router: {e}")

if tsc_paper_benchmark_router:
    try:
        app.include_router(
            tsc_paper_benchmark_router,
            prefix="/api",
            tags=["Takahashi TSC paper benchmark"],
        )
        app_logger.info("Takahashi TSC paper-benchmark router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include Takahashi TSC paper-benchmark router: {e}")

if computational_comparison_router:
    try:
        app.include_router(
            computational_comparison_router,
            prefix="/api",
            tags=["Computational comparison"],
        )
        app_logger.info("Computational comparison router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include computational comparison router: {e}")

if experiment_coverage_router:
    try:
        app.include_router(
            experiment_coverage_router,
            prefix="/api",
            tags=["Experiment coverage"],
        )
        app_logger.info("Experiment coverage router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include experiment coverage router: {e}")

# Docs router (markdown from project docs)
if docs_router:
    try:
        app.include_router(docs_router, prefix="/api", tags=["Docs"])
        app_logger.info("Docs router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include docs router: {e}")

# UMLENR benchmark packs (P1–P6 zip; model output ≠ lab)
if benchmark_packs_router:
    try:
        app.include_router(
            benchmark_packs_router,
            prefix="/api",
            tags=["Benchmark Packs"],
        )
        app_logger.info("Benchmark packs router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include benchmark packs router: {e}")

# Unified simulation router
if unified_simulation_router:
    try:
        app.include_router(
            unified_simulation_router,
            prefix="/api",
            tags=["Unified Simulation"],
        )
        app_logger.info("Unified simulation router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include unified simulation router: {e}")
else:
    app_logger.warning("Unified simulation router not available - router import failed")

# Public runtime manifest (R2-12) — also mounted at /version for LB probes
if version_router:
    try:
        app.include_router(version_router)
        app_logger.info("Version / runtime-manifest router included successfully")
    except Exception as e:
        app_logger.error(f"Failed to include version_router: {e}")

# ── Dev/Debug Routers (disabled in production) ─────────────────────
if settings.ENVIRONMENT != EnvironmentType.PRODUCTION:
    app.include_router(fitting_router, prefix="/api/fitting", tags=["Fitting (Dev)"])
    app.include_router(logging_router, prefix="/api/logs", tags=["Logging (Dev)"])
    app.include_router(diagnostics_router, prefix="/api/diagnostics", tags=["Diagnostics (Dev)"])
    app.include_router(mock_simulation_router, prefix="/api/simulations", tags=["Mock Simulations (Dev)"])

@app.get("/")
async def root():
    """Root endpoint that returns API information"""
    endpoints = {
        "health": "/api/health",
        "version": "/api/version",
        "physics": "/api/physics",
        "unified": "/api/unified",
        "visualization": "/api/visualization",
        "multi-physics": "/api/multi-physics",
        "analytics": "/api/analytics",
    }
    # Dev-only routers and OpenAPI are not mounted in production; do not advertise them.
    if settings.ENVIRONMENT != EnvironmentType.PRODUCTION:
        endpoints.update({
            "fitting": "/api/fitting",
            "logs": "/api/logs",
            "diagnostics": "/api/diagnostics",
            "docs": "/api/docs",
        })
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "endpoints": endpoints,
    }

@app.get("/health")
@app.get("/api/health")
async def health_check():
    """
    Comprehensive health check endpoint.
    
    Returns system status including:
    - Memory usage
    - Physics engine availability
    - API endpoints status
    - Uptime information
    """
    import json
    import time as time_module
    
    # Include memory information in health check
    memory_info = psutil.virtual_memory()
    process = psutil.Process(os.getpid())
    process_memory = process.memory_info().rss / (1024 * 1024)  # MB
    
    # Check physics engine components
    physics_status = {
        "wkb_tunneling": False,
        "bubble_lattice": False,
        "unified_enhancement": False,
    }
    
    try:
        from .physics.wkb_tunneling import WKBTunnelingCalculator
        physics_status["wkb_tunneling"] = True
    except ImportError:
        pass
    
    try:
        from .physics_engine.bubble_lattice_interaction import BubbleLatticeInteraction
        physics_status["bubble_lattice"] = True
    except ImportError:
        pass
    
    try:
        from .physics_engine.unified_enhancement import UnifiedEnhancementCalculator
        physics_status["unified_enhancement"] = True
    except ImportError:
        pass
    
    # Database connectivity check (non-blocking -- return degraded if unreachable)
    db_status = {"connected": False, "latency_ms": None, "error": None}
    try:
        db_result = await db_manager.health_check()
        db_status["connected"] = db_result.get("connected", False)
        db_status["latency_ms"] = db_result.get("latency_ms")
        if not db_status["connected"]:
            db_status["error"] = db_result.get("error", "unknown")
    except Exception as e:
        db_status["error"] = str(e)

    # Calculate overall status
    all_physics_ok = all(physics_status.values())
    overall_healthy = all_physics_ok and db_status["connected"]
    status = "healthy" if overall_healthy else "degraded"

    # Production: omit host memory / DB latency / error strings (recon for DoS).
    # Keep connected bool so Traefik/LB healthchecks still see DB state.
    if settings.ENVIRONMENT == EnvironmentType.PRODUCTION:
        public_db = {"connected": bool(db_status["connected"])}
        return {
            "status": status,
            "timestamp": time_module.time(),
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "database": public_db,
            "physics_engine": physics_status,
            "api_endpoints": {
                "physics": unified_simulation_router is not None,
                "visualization": True,
                "multi_physics": True,
            },
        }

    return {
        "status": status,
        "timestamp": time_module.time(),
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "system_memory": {
            "total_gb": round(memory_info.total / (1024**3), 2),
            "available_gb": round(memory_info.available / (1024**3), 2),
            "percent_used": memory_info.percent
        },
        "process_memory_mb": round(process_memory, 2),
        "physics_engine": physics_status,
        "api_endpoints": {
            "physics": unified_simulation_router is not None,
            "visualization": True,
            "multi_physics": True,
        }
    }

@app.get("/memory")
async def memory_status():
    """Get memory usage status (disabled in production)"""
    if settings.ENVIRONMENT == EnvironmentType.PRODUCTION:
        raise HTTPException(status_code=404, detail="Not found")
    return get_memory_usage()

@app.post("/memory/cleanup")
async def cleanup_memory():
    """Force memory cleanup operations (disabled in production)"""
    if settings.ENVIRONMENT == EnvironmentType.PRODUCTION:
        raise HTTPException(status_code=404, detail="Not found")
    gc_collected = perform_gc_cleanup()
    cache_items = 0
    expired_items = 0
    
    if cache_available:
        cache_items = clear_cache()
        expired_items = remove_expired_items()
    
    return {
        "gc_collected": gc_collected,
        "cache_items_cleared": cache_items,
        "expired_items_removed": expired_items,
        "status": "completed"
    }

@app.get("/cache/stats")
async def cache_statistics():
    """Get statistics about the cache (disabled in production)"""
    if settings.ENVIRONMENT == EnvironmentType.PRODUCTION:
        raise HTTPException(status_code=404, detail="Not found")
    if not cache_available:
        return {"status": "cache_not_available"}
    return get_cache_stats()

@app.post("/cache/clear")
async def clear_all_caches():
    """Clear all simulation caches (disabled in production)"""
    if settings.ENVIRONMENT == EnvironmentType.PRODUCTION:
        raise HTTPException(status_code=404, detail="Not found")
    if not cache_available:
        return {"status": "cache_not_available"}
    
    items_cleared = clear_cache()
    return {
        "items_cleared": items_cleared,
        "status": "completed"
    } 