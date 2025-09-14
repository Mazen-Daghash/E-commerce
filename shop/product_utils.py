from django.core.files.uploadedfile import InMemoryUploadedFile
from io import BytesIO
import os
from .models import ProductImage, ProductImageMapping

def get_primary_image(product):
    """
    Get the primary image for a product.
    Returns the primary ProductImage if it exists, otherwise the first image,
    or None if no images exist.
    """
    try:
        # Try to get the primary image through the mapping
        primary_mapping = product.image_mappings.filter(is_primary=True).first()
        if primary_mapping and primary_mapping.image:
            return primary_mapping.image
        
        # If no primary image is set, try to get the first image
        first_mapping = product.image_mappings.first()
        if first_mapping and first_mapping.image:
            return first_mapping.image
            
        # Fall back to the legacy image field if no images in the new system
        if product.image:
            # Create a ProductImage on the fly for backward compatibility
            temp_file = BytesIO()
            temp_file.write(product.image.read())
            temp_file.flush()
            
            # Create a new ProductImage
            filename = os.path.basename(product.image.name)
            image_file = InMemoryUploadedFile(
                temp_file, None, filename, product.image.file.content_type, None, None
            )
            
            product_image = ProductImage.objects.create(
                image=image_file,
                alt_text=product.name
            )
            
            # Create the mapping
            ProductImageMapping.objects.create(
                product=product,
                image=product_image,
                is_primary=True
            )
            
            return product_image
            
    except Exception as e:
        print(f"Error getting primary image for product {product.id}: {str(e)}")
        
    return None
