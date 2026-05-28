from __future__ import annotations

import io

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.services.batch_service import process_batch_csv

router = APIRouter(prefix="/api", tags=["batch"])


@router.post("/batch")
async def batch_chat(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="只支持 CSV 文件")

    try:
        output_bytes = process_batch_csv(await file.read())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"批量处理失败: {exc}") from exc

    return StreamingResponse(
        io.BytesIO(output_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=batch_result.csv"},
    )
