from fastapi import FastAPI

from App.Routes.github_routes import router

app = FastAPI(
    title="AI Change Impact Testing Agent",
    description="An AI-powered tool to analyze code changes and suggest test cases",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Change Impact Testing Agent"
    }


@app.get("/health")
def health():
    return {
        "status": "Application is running"
    }


# Register routes
app.include_router(router)
