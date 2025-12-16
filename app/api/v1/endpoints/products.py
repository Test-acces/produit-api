from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from app.schemas.product import (
    ProductCreate, 
    ProductUpdate, 
    ProductResponse, 
    ProductListResponse,
    ErrorResponse
)
from app.services.product_service import ProductService
from app.api.dependencies import get_product_service, validate_pagination, validate_search_query
from app.core.exceptions import ProductNotFoundError, ProductAlreadyExistsError, InvalidProductDataError

router = APIRouter()

@router.get(
    "/",
    response_model=ProductListResponse,
    summary="Récupérer tous les produits",
    description="Récupère la liste de tous les produits avec pagination optionnelle"
)
def get_products(
    pagination: dict = Depends(validate_pagination),
    search_query: Optional[str] = Depends(validate_search_query),
    service: ProductService = Depends(get_product_service)
):
    """Récupérer tous les produits"""
    try:
        if search_query:
            products = service.search_products(
                query=search_query,
                skip=pagination["skip"],
                limit=pagination["limit"]
            )
        else:
            products = service.get_all_products(
                skip=pagination["skip"],
                limit=pagination["limit"]
            )
        
        total = service.get_products_count()
        
        return ProductListResponse(
            products=[ProductResponse(**product.to_dict()) for product in products],
            total=total,
            page=(pagination["skip"] // pagination["limit"]) + 1,
            size=pagination["limit"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des produits: {str(e)}"
        )

@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un nouveau produit",
    description="Crée un nouveau produit avec les données fournies",
    responses={
        201: {"description": "Produit créé avec succès"},
        409: {"model": ErrorResponse, "description": "Produit déjà existant"},
        422: {"model": ErrorResponse, "description": "Données invalides"}
    }
)
def create_product(
    product: ProductCreate,
    service: ProductService = Depends(get_product_service)
):
    """Créer un nouveau produit"""
    try:
        created_product = service.create_product(product)
        return ProductResponse(**created_product.to_dict())
    except ProductAlreadyExistsError as e:
        raise e
    except InvalidProductDataError as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la création du produit: {str(e)}"
        )

@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Récupérer un produit par ID",
    description="Récupère un produit spécifique par son identifiant",
    responses={
        200: {"description": "Produit trouvé"},
        404: {"model": ErrorResponse, "description": "Produit non trouvé"}
    }
)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    """Récupérer un produit par ID"""
    try:
        product = service.get_product_by_id(product_id)
        return ProductResponse(**product.to_dict())
    except ProductNotFoundError as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération du produit: {str(e)}"
        )

@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Mettre à jour un produit",
    description="Met à jour un produit existant avec les nouvelles données",
    responses={
        200: {"description": "Produit mis à jour avec succès"},
        404: {"model": ErrorResponse, "description": "Produit non trouvé"},
        409: {"model": ErrorResponse, "description": "Conflit de nom"},
        422: {"model": ErrorResponse, "description": "Données invalides"}
    }
)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    service: ProductService = Depends(get_product_service)
):
    """Mettre à jour un produit"""
    try:
        updated_product = service.update_product(product_id, product_update)
        return ProductResponse(**updated_product.to_dict())
    except (ProductNotFoundError, ProductAlreadyExistsError, InvalidProductDataError) as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour du produit: {str(e)}"
        )

@router.delete(
    "/{product_id}",
    summary="Supprimer un produit",
    description="Supprime un produit par son identifiant",
    responses={
        200: {"description": "Produit supprimé avec succès"},
        404: {"model": ErrorResponse, "description": "Produit non trouvé"}
    }
)
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service)
):
    """Supprimer un produit"""
    try:
        success = service.delete_product(product_id)
        if success:
            return {"message": f"Produit {product_id} supprimé avec succès"}
        else:
            raise ProductNotFoundError(product_id)
    except ProductNotFoundError as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la suppression du produit: {str(e)}"
        )

@router.get(
    "/low-stock/",
    response_model=List[ProductResponse],
    summary="Produits en rupture de stock",
    description="Récupère les produits avec un stock faible"
)
def get_low_stock_products(
    threshold: int = Query(5, ge=0, description="Seuil de stock faible"),
    service: ProductService = Depends(get_product_service)
):
    """Récupérer les produits en rupture de stock"""
    try:
        products = service.check_low_stock(threshold)
        return [ProductResponse(**product.to_dict()) for product in products]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des produits en rupture: {str(e)}"
        )