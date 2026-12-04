import os
import sys
from typing import Any, Dict, List

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

try:
    from api._cpm_engine import create_and_verify_single_clone, verify_and_analyze_source
except ImportError:
    from _cpm_engine import create_and_verify_single_clone, verify_and_analyze_source

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

ACCESS_PASSWORD = "themoy2014"

app = FastAPI()


class VerifyRequest(BaseModel):
    access_password: str = ""
    email: str = ""
    password: str = ""


class CloneStepRequest(BaseModel):
    access_password: str = ""
    source_uid: str = ""
    record: Dict[str, Any] = {}
    cars: List[Dict[str, Any]] = []
    fixed_password: str = ""


@app.post("/api/verify")
@app.post("/verify")
async def verify_endpoint(body: VerifyRequest):
    if body.access_password.strip() != ACCESS_PASSWORD:
        return JSONResponse(
            status_code=403,
            content={"ok": False, "message": "Contraseña de acceso incorrecta"},
        )

    email = body.email.strip()
    password = body.password
    if not email or not password:
        return JSONResponse(
            status_code=400,
            content={"ok": False, "message": "Ingresa correo y contraseña"},
        )

    res = verify_and_analyze_source(email, password)
    return JSONResponse(
        status_code=200 if res.get("ok") else 400,
        content=res,
    )


@app.post("/api/clone_step")
@app.post("/clone_step")
async def clone_step_endpoint(body: CloneStepRequest):
    if body.access_password.strip() != ACCESS_PASSWORD:
        return JSONResponse(status_code=403, content={"ok": False})

    fixed_password = body.fixed_password.strip()
    if not isinstance(body.record, dict) or len(fixed_password) < 6:
        return JSONResponse(status_code=400, content={"ok": False})

    res = create_and_verify_single_clone(
        body.record,
        body.cars or [],
        body.source_uid,
        fixed_password,
    )
    return JSONResponse(status_code=200, content=res)
