from fastapi import Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from app.services.product_service import ProductService
from app.core.security import verify_token

# Security
security = HTTPBearer(auto_error=False)

def get_product_service() -> ProductService:
    """Dependency to get product service"""
    return ProductService()

def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """Get current user from JWT token (optional for this API)"""
    if credentials:
        try:
            payload = verify_token(credentials.credentials)
            return payload
        except HTTPException:
            # For this API, we'll make auth optional
            pass
    return None

def validate_pagination(
    skip: int = Query(0, ge=0, description="Nombre d'éléments à ignorer"),
    limit: int = Query(10, ge=1, le=100, description="Nombre maximum d'éléments à retourner")
):
    """Validate pagination parameters"""
    return {"skip": skip, "limit": limit}

def validate_search_query(
    q: Optional[str] = Query(None, min_length=1, max_length=100, description="Terme de recherche")
):
    """Validate search query"""
    return q