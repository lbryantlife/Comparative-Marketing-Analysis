"""CMA router."""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional
import json
import logging
from ..schemas import ParsedCMA, CMASummary, CMARecordCreate, CMARecordRead
from ..services.cma_parser import parse_cma_xlsx
from ..services.cma_engine import compute_cma_summary
from ..services.pdf_service import generate_cma_pdf
from ..services.cma_service import create_cma_record, get_cma_record, list_cma_records, cma_record_to_parsed_cma
from ..deps import get_db
import base64

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/cma", tags=["cma"])


@router.post("/parse-xlsx", response_model=ParsedCMA)
async def parse_xlsx(file: UploadFile = File(...)):
    """
    Parse CMA Excel file.
    
    Accepts .xlsx file and returns ParsedCMA structure.
    """
    # Validate file extension
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be .xlsx or .xls")
    
    try:
        # Parse the file
        parsed = parse_cma_xlsx(file.file)
        return parsed
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/summary", response_model=CMASummary)
async def get_summary(parsed: ParsedCMA):
    """
    Compute CMA summary.
    
    Accepts ParsedCMA and returns summary metrics.
    """
    try:
        summary = compute_cma_summary(parsed)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/pdf")
async def generate_pdf(parsed: ParsedCMA):
    """
    Generate CMA PDF.
    
    Accepts ParsedCMA and returns PDF bytes (base64 encoded for MVP).
    """
    try:
        logger.info("Generating PDF from ParsedCMA")
        pdf_bytes = generate_cma_pdf(parsed, None)
        
        # Validate PDF
        if not pdf_bytes or len(pdf_bytes) < 100:
            raise ValueError(f"Invalid PDF generated (size: {len(pdf_bytes) if pdf_bytes else 0} bytes)")
        
        if not pdf_bytes.startswith(b'%PDF'):
            raise ValueError("Generated file is not a valid PDF")
        
        # Return as base64 for MVP (can be changed to direct binary later)
        pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
        return {"pdf_base64": pdf_base64, "size_bytes": len(pdf_bytes)}
    except Exception as e:
        logger.error(f"PDF generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/save", response_model=CMARecordRead)
async def save_cma(cma_data: CMARecordCreate, db: Session = Depends(get_db)):
    """
    Save CMA record to database.
    
    Accepts CMA data (agent info + parsed CMA or properties) and saves to database.
    """
    try:
        db_cma = create_cma_record(db, cma_data)
        return CMARecordRead.model_validate(db_cma)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/{cma_id}", response_model=CMARecordRead)
async def get_cma(cma_id: UUID, db: Session = Depends(get_db)):
    """Get CMA record by ID."""
    cma = get_cma_record(db, cma_id)
    if not cma:
        raise HTTPException(status_code=404, detail="CMA record not found")
    return CMARecordRead.model_validate(cma)


@router.get("/", response_model=list[CMARecordRead])
async def list_cmas(agent_name: Optional[str] = None, limit: int = 100, db: Session = Depends(get_db)):
    """List CMA records, optionally filtered by agent name."""
    cmas = list_cma_records(db, agent_name, limit)
    return [CMARecordRead.model_validate(cma) for cma in cmas]


@router.get("/{cma_id}/export/json")
async def export_cma_json(cma_id: UUID, db: Session = Depends(get_db)):
    """Export CMA as JSON file."""
    cma = get_cma_record(db, cma_id)
    if not cma:
        raise HTTPException(status_code=404, detail="CMA record not found")
    
    # Convert to JSON-serializable format
    cma_data = CMARecordRead.model_validate(cma).model_dump()
    
    # Create JSON string
    json_str = json.dumps(cma_data, indent=2, default=str)
    
    # Return as downloadable file
    return Response(
        content=json_str,
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="cma_{cma_id}.json"'
        }
    )


@router.get("/{cma_id}/export/pdf")
async def export_cma_pdf(cma_id: UUID, db: Session = Depends(get_db)):
    """Export CMA as PDF file."""
    cma = get_cma_record(db, cma_id)
    if not cma:
        raise HTTPException(status_code=404, detail="CMA record not found")
    
    try:
        logger.info(f"Starting PDF generation for CMA {cma_id}")
        
        # Convert CMARecord to ParsedCMA format
        parsed_cma = cma_record_to_parsed_cma(cma)
        logger.info(f"Converted CMA to ParsedCMA format. Subject: {parsed_cma.subject.label}, Comparables: {len(parsed_cma.comparables)}")
        
        # Generate PDF with CMA record metadata
        logger.info("Calling generate_cma_pdf...")
        pdf_bytes = generate_cma_pdf(parsed_cma, cma)
        logger.info(f"PDF generated. Size: {len(pdf_bytes) if pdf_bytes else 0} bytes")
        
        # Validate PDF bytes
        if not pdf_bytes:
            raise ValueError("Generated PDF is None")
        
        if len(pdf_bytes) < 100:
            raise ValueError(f"Generated PDF is too small ({len(pdf_bytes)} bytes) - likely invalid")
        
        # Verify PDF header
        if not pdf_bytes.startswith(b'%PDF'):
            first_bytes = pdf_bytes[:20] if len(pdf_bytes) >= 20 else pdf_bytes
            raise ValueError(f"Generated file does not have valid PDF header. First bytes: {first_bytes}")
        
        logger.info(f"PDF validation passed. Returning PDF with {len(pdf_bytes)} bytes")
        
        # Return as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="cma_{cma_id}.pdf"',
                "Content-Length": str(len(pdf_bytes))
            }
        )
    except ValueError as e:
        logger.error(f"PDF validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PDF validation failed: {str(e)}")
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"PDF generation exception: {str(e)}\n{error_details}")
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

