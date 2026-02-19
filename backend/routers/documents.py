import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from services import pdf_service, embedding_service, vector_service

router = APIRouter(tags=["documents"])


@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process a PDF document."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Generate unique document ID
    doc_id = str(uuid.uuid4())

    try:
        # Step 1: Extract text
        pages = pdf_service.extract_text_from_pdf(content)
        if not pages:
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from this PDF. It may be image-based.",
            )

        # Step 2: Chunk text
        chunks = pdf_service.chunk_text(pages)
        if not chunks:
            raise HTTPException(status_code=422, detail="PDF produced no text chunks.")

        # Step 3: Generate embeddings
        texts = [c["text"] for c in chunks]
        embeddings = embedding_service.embed_texts(texts)

        # Step 4: Store in Qdrant
        stored_count = vector_service.upsert_chunks(
            doc_id=doc_id,
            chunks=chunks,
            embeddings=embeddings,
            filename=file.filename,
        )

        return JSONResponse(
            status_code=200,
            content={
                "message": "PDF processed successfully.",
                "doc_id": doc_id,
                "filename": file.filename,
                "pages_extracted": len(pages),
                "chunks_stored": stored_count,
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing PDF: {str(e)}"
        )


@router.get("/documents")
async def list_documents():
    """List all uploaded documents."""
    try:
        docs = vector_service.list_documents()
        return {"documents": docs, "total": len(docs)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")


@router.delete("/document/{doc_id}")
async def delete_document(doc_id: str):
    """Delete all vectors for a document by its ID."""
    try:
        status = vector_service.delete_document(doc_id)
        return {"message": f"Document {doc_id} deleted successfully.", "status": str(status)}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error deleting document: {str(e)}"
        )
