from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import RedirectResponse, Response
from swagger_ui_bundle import swagger_ui_path

from .database import Base, engine
from .routers import auth, issues


SWAGGER_ASSET_DIR = Path(swagger_ui_path)
SWAGGER_JS = (SWAGGER_ASSET_DIR / "swagger-ui-bundle.js").read_bytes()
SWAGGER_CSS = (SWAGGER_ASSET_DIR / "swagger-ui.css").read_bytes()
SWAGGER_FAVICON = (SWAGGER_ASSET_DIR / "favicon-32x32.png").read_bytes()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Team Issue Tracker API",
    description="Backend service for reporting, assigning, and resolving software issues.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
)
# The locally served Swagger UI bundle supports the OpenAPI 3.0 schema format.
app.openapi_version = "3.0.3"
app.include_router(auth.router, prefix="/api/v1")
app.include_router(issues.router, prefix="/api/v1")


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - API Documentation",
        swagger_js_url="/swagger-assets/swagger-ui-bundle.js",
        swagger_css_url="/swagger-assets/swagger-ui.css",
        swagger_favicon_url="/swagger-assets/favicon-32x32.png",
    )


@app.get("/swagger-assets/swagger-ui-bundle.js", include_in_schema=False)
async def swagger_javascript():
    return Response(content=SWAGGER_JS, media_type="application/javascript")


@app.get("/swagger-assets/swagger-ui.css", include_in_schema=False)
async def swagger_stylesheet():
    return Response(content=SWAGGER_CSS, media_type="text/css")


@app.get("/swagger-assets/favicon-32x32.png", include_in_schema=False)
async def swagger_favicon():
    return Response(content=SWAGGER_FAVICON, media_type="image/png")


@app.get("/health", tags=["operations"])
async def health_check():
    return {"status": "healthy"}
