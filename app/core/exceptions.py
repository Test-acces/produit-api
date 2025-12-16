from fastapi import HTTPException, status

class ProductNotFoundError(HTTPException):
    def __init__(self, product_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'ID {product_id} non trouvé"
        )

class ProductAlreadyExistsError(HTTPException):
    def __init__(self, product_name: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Un produit avec le nom '{product_name}' existe déjà"
        )

class InvalidProductDataError(HTTPException):
    def __init__(self, message: str = "Données du produit invalides"):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=message
        )

class DatabaseError(HTTPException):
    def __init__(self, message: str = "Erreur de base de données"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=message
        )