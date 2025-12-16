from typing import List, Optional
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.core.exceptions import ProductNotFoundError, InvalidProductDataError
from app.schemas.product import ProductCreate, ProductUpdate

class ProductService:
    """Service layer for product business logic"""
    
    def __init__(self):
        self.repository = ProductRepository()
    
    def create_product(self, product_data: ProductCreate) -> Product:
        """Create a new product with business logic validation"""
        # Additional business logic can be added here
        if product_data.price < 0:
            raise InvalidProductDataError("Le prix ne peut pas être négatif")
        
        if product_data.quantity < 0:
            raise InvalidProductDataError("La quantité ne peut pas être négative")
        
        product = Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            quantity=product_data.quantity
        )
        
        return self.repository.create(product)
    
    def get_all_products(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """Get all products with pagination"""
        if limit > 100:
            limit = 100  # Max limit for performance
        return self.repository.get_all(skip=skip, limit=limit)
    
    def get_product_by_id(self, product_id: int) -> Product:
        """Get product by ID"""
        product = self.repository.get_by_id(product_id)
        if not product:
            raise ProductNotFoundError(product_id)
        return product
    
    def update_product(self, product_id: int, update_data: ProductUpdate) -> Product:
        """Update product with business logic validation"""
        # Check if product exists
        existing_product = self.repository.get_by_id(product_id)
        if not existing_product:
            raise ProductNotFoundError(product_id)
        
        # Prepare update data
        update_dict = {}
        if update_data.name is not None:
            update_dict['name'] = update_data.name
        if update_data.description is not None:
            update_dict['description'] = update_data.description
        if update_data.price is not None:
            if update_data.price < 0:
                raise InvalidProductDataError("Le prix ne peut pas être négatif")
            update_dict['price'] = update_data.price
        if update_data.quantity is not None:
            if update_data.quantity < 0:
                raise InvalidProductDataError("La quantité ne peut pas être négative")
            update_dict['quantity'] = update_data.quantity
        
        if not update_dict:
            raise InvalidProductDataError("Aucune donnée à mettre à jour")
        
        # Check for name conflicts (if name is being updated)
        if 'name' in update_dict:
            existing_with_name = self.repository.get_by_name(update_dict['name'])
            if existing_with_name and existing_with_name.id != product_id:
                from app.core.exceptions import ProductAlreadyExistsError
                raise ProductAlreadyExistsError(update_dict['name'])
        
        updated_product = self.repository.update(product_id, update_dict)
        if not updated_product:
            raise ProductNotFoundError(product_id)
        
        return updated_product
    
    def delete_product(self, product_id: int) -> bool:
        """Delete product"""
        # Check if product exists
        existing_product = self.repository.get_by_id(product_id)
        if not existing_product:
            raise ProductNotFoundError(product_id)
        
        return self.repository.delete(product_id)
    
    def search_products(self, query: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Search products"""
        if not query.strip():
            return self.get_all_products(skip=skip, limit=limit)
        
        if limit > 100:
            limit = 100
            
        return self.repository.search(query.strip(), skip=skip, limit=limit)
    
    def get_products_count(self) -> int:
        """Get total products count"""
        return self.repository.count()
    
    def check_low_stock(self, threshold: int = 5) -> List[Product]:
        """Get products with low stock"""
        all_products = self.repository.get_all()
        return [p for p in all_products if p.quantity <= threshold]