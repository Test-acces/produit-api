import json
import os
from typing import List, Optional
from datetime import datetime
from app.models.product import Product
from app.core.exceptions import DatabaseError
from app.config import settings

class ProductRepository:
    """Repository for product data operations"""
    
    def __init__(self):
        self.database_path = settings.DATABASE_PATH
        self._ensure_database_exists()
    
    def _ensure_database_exists(self):
        """Ensure database file and directory exist"""
        try:
            os.makedirs(os.path.dirname(self.database_path), exist_ok=True)
            if not os.path.exists(self.database_path):
                self._save_products([])
        except Exception as e:
            raise DatabaseError(f"Erreur lors de l'initialisation de la base de données: {str(e)}")
    
    def _load_products(self) -> List[dict]:
        """Load products from JSON file"""
        try:
            with open(self.database_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError) as e:
            raise DatabaseError(f"Erreur lors du chargement des données: {str(e)}")
    
    def _save_products(self, products: List[dict]) -> None:
        """Save products to JSON file"""
        try:
            with open(self.database_path, 'w', encoding='utf-8') as f:
                json.dump(products, f, indent=2, ensure_ascii=False)
        except Exception as e:
            raise DatabaseError(f"Erreur lors de la sauvegarde: {str(e)}")
    
    def _get_next_id(self) -> int:
        """Get next available ID"""
        products = self._load_products()
        if not products:
            return 1
        return max(product.get('id', 0) for product in products) + 1
    
    def create(self, product: Product) -> Product:
        """Create a new product"""
        products = self._load_products()
        
        # Check if product with same name exists
        if any(p.get('name', '').lower() == product.name.lower() for p in products):
            from app.core.exceptions import ProductAlreadyExistsError
            raise ProductAlreadyExistsError(product.name)
        
        product.id = self._get_next_id()
        product.created_at = datetime.utcnow()
        product.updated_at = datetime.utcnow()
        
        products.append(product.to_dict())
        self._save_products(products)
        return product
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """Get all products with pagination"""
        products_data = self._load_products()
        products = [Product.from_dict(p) for p in products_data]
        return products[skip:skip + limit]
    
    def get_by_id(self, product_id: int) -> Optional[Product]:
        """Get product by ID"""
        products = self._load_products()
        product_data = next((p for p in products if p.get('id') == product_id), None)
        return Product.from_dict(product_data) if product_data else None
    
    def get_by_name(self, name: str) -> Optional[Product]:
        """Get product by name"""
        products = self._load_products()
        product_data = next((p for p in products if p.get('name', '').lower() == name.lower()), None)
        return Product.from_dict(product_data) if product_data else None
    
    def update(self, product_id: int, update_data: dict) -> Optional[Product]:
        """Update product by ID"""
        products = self._load_products()
        
        for i, product_data in enumerate(products):
            if product_data.get('id') == product_id:
                product = Product.from_dict(product_data)
                product.update(**update_data)
                products[i] = product.to_dict()
                self._save_products(products)
                return product
        
        return None
    
    def delete(self, product_id: int) -> bool:
        """Delete product by ID"""
        products = self._load_products()
        original_length = len(products)
        products = [p for p in products if p.get('id') != product_id]
        
        if len(products) < original_length:
            self._save_products(products)
            return True
        return False
    
    def count(self) -> int:
        """Count total products"""
        return len(self._load_products())
    
    def search(self, query: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Search products by name or description"""
        products_data = self._load_products()
        query_lower = query.lower()
        
        filtered_products = [
            Product.from_dict(p) for p in products_data
            if query_lower in p.get('name', '').lower() or 
               query_lower in p.get('description', '').lower()
        ]
        
        return filtered_products[skip:skip + limit]