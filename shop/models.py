import uuid
from django.db import models
from django.db.models import Avg, Count
from django.contrib.auth.models import User
from django.urls import reverse
from mptt.models import MPTTModel, TreeForeignKey
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.timezone import now

class Category(MPTTModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    parent = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class MPTTMeta:
        order_insertion_by = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('category-detail', kwargs={'slug': self.slug})


class SiteSettings(models.Model):
    """Stores site-wide settings that can be configured in the admin."""
    new_arrivals_duration_days = models.PositiveIntegerField(
        default=1,
        help_text="Number of days a product is considered 'new' after being added"
    )
    
    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'
    
    def __str__(self):
        return 'Site Settings'
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists
        self.pk = 1
        super().save(*args, **kwargs)

class Product(models.Model):
    STATUS_CHOICES = [
        (None, 'None'),
        ('sale', 'Sale'),
        ('new', 'New'),
        ('hot', 'Hot'),
    ]
    
    category = TreeForeignKey(Category, related_name='products', on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    sku = models.CharField(max_length=100, unique=True, blank=True, null=True)
    barcode = models.CharField(max_length=100, blank=True, null=True)
    date_added = models.DateTimeField(auto_now_add=True, null=True, blank=True, help_text="When the product was added to the store")
    
    # Main product image (for backward compatibility and quick access)
    image = models.ImageField(upload_to='products/%Y/%m/%d/', blank=True, null=True)
    
    # Many-to-many relationship with ProductImage through ProductImageMapping
    images = models.ManyToManyField(
        'ProductImage',
        through='ProductImageMapping',
        through_fields=('product', 'image'),
        related_name='products',
        blank=True
    )
    
    stock = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5, help_text='Get notified when stock reaches this level')
    weight = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text='Weight in grams')
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        null=True, 
        blank=True,
        help_text='Product status (Sale, New, Hot)'
    )
    sale_percentage = models.PositiveIntegerField(
        null=True, 
        blank=True,
        help_text='Sale percentage (only applicable if status is "sale")',
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100)
        ]
    )
    meta_title = models.CharField(max_length=100, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    meta_keywords = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
            # Ensure slug is unique
            original_slug = self.slug
            num = 1
            while Product.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{original_slug}-{num}"
                num += 1
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('shop:product-detail', kwargs={'slug': self.slug})
    
    def get_discount_percentage(self):
        if self.compare_at_price and self.compare_at_price > self.price:
            return int(((self.compare_at_price - self.price) / self.compare_at_price) * 100)
        return 0
    
    def is_in_stock(self):
        return self.stock > 0
    
    def get_primary_image(self):
        primary_mapping = self.image_mappings.filter(is_primary=True).first()
        if primary_mapping:
            return primary_mapping.image
        first_mapping = self.image_mappings.first()
        return first_mapping.image if first_mapping else None
        
    def get_average_rating(self):
        """Return the average rating for this product"""
        return self.reviews.filter(approved=True).aggregate(Avg('rating'))['rating__avg'] or 0
    
    def get_review_count(self):
        """Return the number of approved reviews for this product"""
        return self.reviews.filter(approved=True).count()
    
    def get_rating_percentage(self, rating):
        """Return the percentage of reviews with the given rating"""
        total = self.get_review_count()
        if total == 0:
            return 0
        count = self.reviews.filter(approved=True, rating=rating).count()
        return (count / total) * 100

class ProductImage(models.Model):
    image = models.ImageField(upload_to='products/images/%Y/%m/%d/')
    alt_text = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product Image'
        verbose_name_plural = 'Product Images'

    def __str__(self):
        return f"Image {self.id}"

class ProductImageMapping(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='image_mappings')
    image = models.ForeignKey('ProductImage', on_delete=models.CASCADE, related_name='product_mappings')
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'created_at']
        unique_together = ('product', 'image')
        verbose_name = 'Product Image Mapping'
        verbose_name_plural = 'Product Image Mappings'

    def __str__(self):
        return f"{self.product.name} - {self.image}"
    
    def save(self, *args, **kwargs):
        if self.is_primary:
            # Ensure only one primary image per product
            ProductImageMapping.objects.filter(
                product=self.product, 
                is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )
    
    PAYMENT_METHODS = (
        ('credit_card', 'Credit/Debit Card'),
        ('paypal', 'PayPal'),
        ('cod', 'Cash on Delivery'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_address = models.TextField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='credit_card')

    def __str__(self):
        return f'Order {self.id} by {self.user.username}'
        
    def adjust_stock(self, increase=False):
        """
        Adjust stock levels for all items in the order
        increase=True will add stock back (for cancellations)
        increase=False will reduce stock (for new orders)
        """
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(
            f"=== Stock Adjustment Started ===\n"
            f"Order ID: {self.id}\n"
            f"Action: {'Adding' if increase else 'Removing'} stock\n"
            f"Current status: {self.status}\n"
            f"Order items: {self.items.all().count()}"
        )
        
        # Get all order items
        order_items = self.items.all()
        logger.info(f"Found {order_items.count()} order items")
        
        for item in order_items:
            logger.info(f"Processing item: {item.product.name} (ID: {item.product.id})")
            logger.info(f"Current stock: {item.product.stock}")
            
            old_stock = item.product.stock
            if increase:
                new_stock = item.product.stock + item.quantity
                action = 'added'
            else:
                new_stock = item.product.stock - item.quantity
                action = 'removed'
                
            # Ensure stock doesn't go negative when removing
            if new_stock < 0 and not increase:
                logger.warning(
                    f"Stock would go negative for product {item.product.id} ({item.product.name}). "
                    f"Current stock: {old_stock}, trying to remove: {item.quantity}"
                )
                new_stock = 0  # Set to 0 instead of negative
                
            # Update the product stock
            item.product.stock = new_stock
            item.product.save()
            
            logger.info(
                f"=== Stock Update Complete ===\n"
                f"Product: {item.product.name} (ID: {item.product.id})\n"
                f"Action: {action}\n"
                f"Old stock: {old_stock}\n"
                f"New stock: {item.product.stock}\n"
                f"Quantity: {item.quantity}\n"
                f"============================="
            )
    
    def save(self, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        
        # Check if this is a new order
        is_new = self._state.adding
        logger.info(f"=== Order Save Started ===\n"
                    f"Order ID: {self.id if not is_new else 'new'}\n"
                    f"Is new: {is_new}\n"
                    f"Status: {self.status}")
        
        # Get the old status if updating
        if not is_new:
            try:
                old_order = Order.objects.get(pk=self.pk)
                old_status = old_order.status
                logger.info(f"Old order status: {old_status}")
            except Order.DoesNotExist:
                old_status = None
        else:
            old_status = None
            
        # Save the order first
        super().save(*args, **kwargs)
        logger.info(f"Order saved successfully. ID: {self.id}")
        
        # Handle stock adjustments
        if is_new:
            # New order - reduce stock
            logger.info(f"New order detected - reducing stock for order {self.id}")
            self.adjust_stock(increase=False)
        elif old_status != self.status:
            # Status changed
            if self.status == 'cancelled' and old_status != 'cancelled':
                # Order cancelled - add stock back
                logger.info(f"Order {self.id} cancelled - adding stock back")
                self.adjust_stock(increase=True)
            elif old_status == 'cancelled' and self.status != 'cancelled':
                # Order uncancelled - reduce stock again
                logger.info(f"Order {self.id} uncancelled - reducing stock again")
                self.adjust_stock(increase=False)
                
            # Log the status change for debugging
            logger.info(
                f"Order {self.id} status changed from '{old_status}' to '{self.status}'. "
                f"Stock adjustment: {'added' if self.status == 'cancelled' else 'reduced' if is_new else 'none'}"
            )
        
        logger.info("=== Order Save Completed ===")

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f'{self.quantity} x {self.product.name}'

class Review(models.Model):
    """Model for product reviews"""
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]
    
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='reviews',
        help_text='The product this review is for'
    )
    user = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text='User who left the review (if authenticated)'
    )
    name = models.CharField(
        max_length=100, 
        help_text='Name of the reviewer (for guests)'
    )
    email = models.EmailField(
        help_text='Email of the reviewer (for guests)'
    )
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Rating from 1 to 5 stars'
    )
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text='Optional title for the review'
    )
    comment = models.TextField(
        help_text='Detailed review text'
    )
    approved = models.BooleanField(
        default=False,
        help_text='Whether this review has been approved by an admin'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='When the review was created'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='When the review was last updated'
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product Review'
        verbose_name_plural = 'Product Reviews'
    
    def __str__(self):
        return f"{self.get_rating_display()} review by {self.name} for {self.product.name}"
    
    def save(self, *args, **kwargs):
        # Automatically approve reviews from authenticated users
        if self.user and not self.pk and not self.approved:
            self.approved = True
        super().save(*args, **kwargs)


class Cart(models.Model):
    """
    Represents a shopping cart that can belong to either a registered user or a guest.
    Guest carts are tracked using the session key.
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text='The user this cart belongs to (if authenticated)'
    )
    session_key = models.CharField(
        max_length=40, 
        default=uuid.uuid4,
        unique=True,
        db_index=True,
        help_text='Session key for guest users'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Shopping Cart'
        verbose_name_plural = 'Shopping Carts'
        unique_together = ('user', 'session_key')

    def __str__(self):
        if self.user:
            return f"Cart for {self.user.username} ({self.id})"
        return f"Guest Cart ({self.session_key or 'no session'})"
    
    @property
    def is_guest_cart(self):
        """Check if this is a guest cart (no associated user)"""
        return self.user is None
    
    @property
    def total_price(self):
        """Calculate the total price of all items in the cart"""
        from django.db.models import F, Sum
        total = self.items.aggregate(
            total=Sum(F('quantity') * F('product__price'))
        )['total']
        return total or 0
    
    @property
    def items_count(self):
        """Get the total number of items in the cart"""
        from django.db.models import Sum
        count = self.items.aggregate(total=Sum('quantity'))['total']
        return count or 0
    
    def clear(self):
        """Remove all items from the cart"""
        self.items.all().delete()
        self.save(update_fields=['updated_at'])
    
    def merge_with(self, other_cart):
        """
        Merge another cart's items into this cart.
        Used when a guest logs in and we want to merge their guest cart with their user cart.
        """
        if not other_cart or other_cart == self:
            return
            
        for item in other_cart.items.all():
            # Try to get existing item with same product
            existing_item = self.items.filter(product=item.product).first()
            
            if existing_item:
                # Update quantity if item already exists
                existing_item.quantity += item.quantity
                existing_item.save()
            else:
                # Create new item if it doesn't exist
                item.pk = None
                item.cart = self
                item.save()
        
        # Update timestamps
        self.save(update_fields=['updated_at'])
        
        # Clear the other cart
        other_cart.clear()
        other_cart.delete()
    
    @classmethod
    def get_or_create_cart(cls, request):
        """
        Get or create a cart for the current request.
        Handles both authenticated users and guests.
        """
        if not hasattr(request, 'session') or not request.session.session_key:
            request.session.create()
        
        session_key = request.session.session_key
        cart = None
        
        if request.user.is_authenticated:
            # For authenticated users, get or create a user cart
            cart, created = cls.objects.get_or_create(user=request.user)
            
            # Check for guest cart with the same session key
            if session_key:
                guest_cart = cls.objects.filter(
                    session_key=session_key,
                    user__isnull=True
                ).first()
                
                # Merge guest cart into user cart if exists
                if guest_cart and guest_cart != cart:
                    cart.merge_with(guest_cart)
                    
        else:
            # For guests, get or create a session-based cart
            cart, created = cls.objects.get_or_create(
                session_key=session_key,
                user=None
            )
        
        return cart

class CartItem(models.Model):
    """
    Represents an item in a shopping cart with a specific quantity of a product.
    """
    cart = models.ForeignKey(
        Cart, 
        related_name='items', 
        on_delete=models.CASCADE,
        help_text='The cart this item belongs to'
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE,
        help_text='The product being ordered'
    )
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text='Quantity of the product in the cart'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Cart Item'
        verbose_name_plural = 'Cart Items'
        unique_together = ('cart', 'product')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.quantity} x {self.product.name} (${self.total_price:.2f})'
    
    def clean(self):
        """
        Validate the cart item before saving.
        - Ensures quantity doesn't exceed available stock
        - Ensures product is in stock
        """
        if self.quantity < 1:
            raise ValidationError({'quantity': 'Quantity must be at least 1'})
            
        if self.product.stock < self.quantity:
            raise ValidationError({
                'quantity': f'Only {self.product.stock} available in stock'
            })
    
    def save(self, *args, **kwargs):
        """Override save to include validation and update timestamps"""
        self.full_clean()
        self.updated_at = timezone.now()
        super().save(*args, **kwargs)
        # Update cart's updated_at timestamp
        self.cart.save(update_fields=['updated_at'])
    
    def get_absolute_url(self):
        """Get URL for this cart item's product"""
        return self.product.get_absolute_url()
    
    @property
    def total_price(self):
        """Calculate the total price for this cart item (price * quantity)"""
        return self.product.price * self.quantity
