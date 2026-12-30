from fastapi import FastAPI, HTTPException, Request
from api.routes import users as user_routes
from api.routes import posts as post_routes
from api.routes import auth as auth_routes
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI(
    title="FDE Journey API",
    version="1.0.0"
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = []

    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"][1:]),
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation failed",
            "errors": errors
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "errors": None
        },
        headers=exc.headers
    )
@app.get("/")
async def root():
    return {"message": "FDE API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(user_routes.router, prefix="/users", tags=["users"])
app.include_router(post_routes.router, prefix="/posts", tags=["posts"])
app.include_router(auth_routes.router, prefix="/auth", tags=["auth"])

