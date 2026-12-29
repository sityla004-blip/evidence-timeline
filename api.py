import os
import shutil

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

import cases

UPLOAD_DIR = "uploads"

app = FastAPI(title="Evidence Timeline API")
cases.init_db()


class NewCase(BaseModel):
    name: str
    description: str = ""


def require_case(case_id):
    case = cases.get_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
    return case


@app.get("/cases")
def list_cases():
    return cases.list_cases()


@app.post("/cases", status_code=201)
def create_case(body: NewCase):
    if not body.name.strip():
        raise HTTPException(status_code=400, detail="Case name cannot be empty")
    case_id = cases.create_case(body.name.strip(), body.description)
    return cases.get_case(case_id)


@app.get("/cases/{case_id}/timeline")
def get_timeline(case_id: int):
    case = require_case(case_id)
    events, flags = cases.get_timeline(case_id)
    return {"case": case, "events": events, "flags": flags}


@app.post("/cases/{case_id}/evidence", status_code=201)
def upload_evidence(case_id: int, file: UploadFile = File(...)):
    require_case(case_id)

    filename = os.path.basename(file.filename or "")      # strips any folder tricks like ../../
    if not filename:
        raise HTTPException(status_code=400, detail="No file name")

    folder = os.path.join(UPLOAD_DIR, f"case_{case_id}")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    with open(path, "wb") as out:
        shutil.copyfileobj(file.file, out)

    count = cases.add_evidence(case_id, path)
    if count is None:
        os.remove(path)
        raise HTTPException(status_code=400, detail="Unsupported file type. Use JPG, MP4, MOV, AVI or MKV.")

    flags = cases.analyze_case(case_id)
    return {"filename": filename, "events_added": count, "flags_in_case": len(flags)}


@app.delete("/cases/{case_id}", status_code=204)
def delete_case(case_id: int):
    require_case(case_id)
    cases.delete_case(case_id)


from fastapi.responses import FileResponse


@app.get("/", include_in_schema=False)
def home():
    return FileResponse("static/index.html")
