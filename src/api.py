"""
FastAPI REST API for the Prompt Database system
"""

from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uvicorn

from .prompt_database import PromptDatabase
from .config import config
from loguru import logger


# Pydantic models for request/response
class AddTemplateRequest(BaseModel):
    template_id: str = Field(..., description="Unique template identifier")
    template_name: str = Field(..., description="Human-readable template name")
    document_type: str = Field(..., description="Document category")
    sample_documents: List[str] = Field(..., min_items=1, description="Sample documents for embedding")
    prompt_text: str = Field(..., description="Extraction prompt")
    extraction_schema: Dict[str, Any] = Field(..., description="Expected output schema")
    system_message: Optional[str] = Field(None, description="Optional system message for LLM")
    version: str = Field("1.0", description="Prompt version")
    description: Optional[str] = Field(None, description="Template description")


class IdentifyTemplateRequest(BaseModel):
    document_text: str = Field(..., description="Document content to identify")
    document_type: Optional[str] = Field(None, description="Optional document type filter")
    top_k: Optional[int] = Field(None, ge=1, le=10, description="Number of candidates to return")
    min_confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Minimum confidence threshold")


class ExtractRequest(BaseModel):
    document_text: str = Field(..., description="Document content to extract from")
    document_type: Optional[str] = Field(None, description="Optional document type filter")


class TemplateResponse(BaseModel):
    template_id: str
    template_name: str
    document_type: str
    num_samples: int
    created_at: str


class PromptResponse(BaseModel):
    prompt_text: str
    system_message: Optional[str]
    extraction_schema: Dict[str, Any]
    version: str
    created_at: str


class IdentifyResponse(BaseModel):
    template_id: str
    confidence: float
    template_name: str
    document_type: str
    candidates: List[Dict[str, Any]]


class ExtractionResponse(BaseModel):
    template_id: str
    confidence: float
    candidates: List[Dict[str, Any]]
    prompt: str
    system_message: Optional[str]
    extraction_schema: Dict[str, Any]
    version: str
    processing_time_ms: float


class StatsResponse(BaseModel):
    template_id: str
    template_name: str
    document_type: str
    num_samples: int
    created_at: str
    usage_stats: Dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    total_templates: int


# Initialize FastAPI app
app = FastAPI(
    title=config.get('api.title', 'Prompt Database API'),
    version=config.get('api.version', '1.0.0'),
    description=config.get('api.description', 'Template-based document extraction prompt management'),
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
db = None


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    global db
    logger.info("Starting Prompt Database API...")
    db = PromptDatabase()
    logger.success("API started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Close database connections on shutdown"""
    global db
    if db:
        db.close()
    logger.info("API shutdown complete")


@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    templates = db.list_templates()
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": config.get('api.version', '1.0.0'),
        "total_templates": len(templates)
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    templates = db.list_templates()
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": config.get('api.version', '1.0.0'),
        "total_templates": len(templates)
    }


@app.post("/templates", status_code=201)
async def add_template(request: AddTemplateRequest):
    """
    Add a new template to the database
    """
    try:
        success = db.add_template(
            template_id=request.template_id,
            template_name=request.template_name,
            document_type=request.document_type,
            sample_documents=request.sample_documents,
            prompt_text=request.prompt_text,
            extraction_schema=request.extraction_schema,
            system_message=request.system_message,
            version=request.version,
            description=request.description
        )
        
        if success:
            return {
                "message": f"Template '{request.template_id}' added successfully",
                "template_id": request.template_id
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to add template")
    
    except Exception as e:
        logger.error(f"Error adding template: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/templates", response_model=List[TemplateResponse])
async def list_templates(
    document_type: Optional[str] = Query(None, description="Filter by document type")
):
    """
    List all templates in the database
    """
    try:
        templates = db.list_templates()
        
        # Filter by document type if provided
        if document_type:
            templates = [t for t in templates if t['document_type'] == document_type]
        
        return templates
    
    except Exception as e:
        logger.error(f"Error listing templates: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/templates/{template_id}/prompt", response_model=PromptResponse)
async def get_template_prompt(
    template_id: str,
    version: Optional[str] = Query(None, description="Specific version (default: active version)")
):
    """
    Get the prompt for a specific template
    """
    try:
        prompt_data = db.get_prompt(template_id, version=version)
        return prompt_data
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting prompt: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/templates/{template_id}/stats", response_model=StatsResponse)
async def get_template_stats(template_id: str):
    """
    Get usage statistics for a template
    """
    try:
        stats = db.get_template_stats(template_id)
        
        if 'error' in stats:
            raise HTTPException(status_code=404, detail=stats['error'])
        
        return stats
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/templates/{template_id}")
async def delete_template(template_id: str):
    """
    Delete a template and all its data
    """
    try:
        success = db.delete_template(template_id)
        
        if success:
            return {"message": f"Template '{template_id}' deleted successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to delete template")
    
    except Exception as e:
        logger.error(f"Error deleting template: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/identify", response_model=IdentifyResponse)
async def identify_template(request: IdentifyTemplateRequest):
    """
    Identify which template a document matches
    """
    try:
        template_id, confidence, candidates = db.identify_template(
            document_text=request.document_text,
            document_type=request.document_type,
            top_k=request.top_k,
            min_confidence=request.min_confidence
        )
        
        if not template_id:
            raise HTTPException(
                status_code=404,
                detail="No matching template found. Try adding more templates."
            )
        
        return {
            "template_id": template_id,
            "confidence": confidence,
            "template_name": candidates[0]['template_name'],
            "document_type": candidates[0]['document_type'],
            "candidates": candidates
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error identifying template: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/extract", response_model=ExtractionResponse)
async def extract_from_document(request: ExtractRequest):
    """
    Complete extraction pipeline: identify template and get prompt
    """
    try:
        result = db.extract_from_document(
            document_text=request.document_text,
            document_type=request.document_type
        )
        
        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in extraction pipeline: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/document-types")
async def list_document_types():
    """
    Get list of all document types in the database
    """
    try:
        templates = db.list_templates()
        document_types = list(set(t['document_type'] for t in templates))
        
        return {
            "document_types": sorted(document_types),
            "count": len(document_types)
        }
    
    except Exception as e:
        logger.error(f"Error listing document types: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def start_api(host: str = None, port: int = None):
    """
    Start the API server
    
    Args:
        host: Host to bind to (default from config)
        port: Port to bind to (default from config)
    """
    host = host or config.get('api.host', '0.0.0.0')
    port = port or config.get('api.port', 8000)
    
    logger.info(f"Starting API server on {host}:{port}")
    
    uvicorn.run(
        "src.api:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    start_api()


