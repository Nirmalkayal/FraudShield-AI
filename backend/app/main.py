"""
FraudShield AI — Main Application Entry Point

AI-Driven Unified Cyber Fraud Prevention and
Real-Time Digital Threat Detection System.

FastAPI application with:
- Scam text classification (NLP)
- URL phishing detection (ML)
- UPI fraud analysis (Rule + Anomaly)
- Community fraud intelligence
- Risk scoring engine
"""

from contextlib import asynccontextmanager
import secrets
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import database

# Import routers
from app.routers import auth, scam_detection, url_scanner, upi_fraud, community, dashboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # --- Startup ---
    print("🛡️  FraudShield AI starting up...")

    if not settings.JWT_SECRET_KEY.strip():
        if settings.DEBUG:
            settings.JWT_SECRET_KEY = secrets.token_urlsafe(32)
            print("⚠️  DEBUG is enabled; using an ephemeral JWT secret for this run.")
        else:
            raise RuntimeError("JWT_SECRET_KEY must be set when DEBUG is false.")

    # Connect to MongoDB
    try:
        await database.connect()
    except Exception as e:
        print(f"⚠️  MongoDB connection failed: {e}")
        print("   Running in demo mode without database persistence.")

    # Verify ML models are loaded
    from app.ml.scam_text_model import scam_classifier
    from app.ml.url_phishing_model import url_detector
    from app.ml.anomaly_detector import upi_detector

    print(f"   ✅ Scam Text Classifier: {'loaded' if scam_classifier.is_loaded else 'FAILED'}")
    print(f"   ✅ URL Phishing Detector: {'loaded' if url_detector.is_loaded else 'FAILED'}")
    print(f"   ✅ UPI Fraud Detector:    {'loaded' if upi_detector.is_loaded else 'FAILED'}")

    print("🚀 FraudShield AI is ready!")
    print(f"   📖 API docs: http://localhost:8000/docs")
    print(f"   🔬 ReDoc:    http://localhost:8000/redoc")

    yield

    # --- Shutdown ---
    await database.disconnect()
    print("🛡️  FraudShield AI shut down.")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-Driven Unified Cyber Fraud Prevention and Real-Time Digital Threat Detection System. "
        "Protects against scam calls, phishing URLs, UPI fraud, and digital arrest scams."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(scam_detection.router)
app.include_router(url_scanner.router)
app.include_router(upi_fraud.router)
app.include_router(community.router)
app.include_router(dashboard.router)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "message": "🛡️ FraudShield AI is protecting you.",
        "endpoints": {
            "text_scan": "/api/scan/text",
            "url_scan": "/api/scan/url",
            "upi_scan": "/api/scan/upi",
            "number_lookup": "/api/scan/number",
            "community_report": "/api/community/report",
            "community_heatmap": "/api/community/heatmap",
            "dashboard_stats": "/api/dashboard/stats",
            "api_docs": "/docs",
        },
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check with service status."""
    from app.ml.scam_text_model import scam_classifier
    from app.ml.url_phishing_model import url_detector
    from app.ml.anomaly_detector import upi_detector

    db_status = "connected"
    try:
        if database.client:
            await database.client.admin.command("ping")
        else:
            db_status = "disconnected"
    except Exception:
        db_status = "disconnected"

    return {
        "status": "healthy",
        "services": {
            "database": db_status,
            "scam_classifier": "ready" if scam_classifier.is_loaded else "unavailable",
            "url_detector": "ready" if url_detector.is_loaded else "unavailable",
            "upi_detector": "ready" if upi_detector.is_loaded else "unavailable",
        },
    }
