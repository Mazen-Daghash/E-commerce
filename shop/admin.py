from django.contrib import admin
from django.utils.html import format_html, mark_safe
from django.utils.text import slugify
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from mptt.admin import DraggableMPTTAdmin
from .models import Category, Product, Order, OrderItem, Cart, CartItem, ProductImage, ProductImageMapping, SiteSettings
import logging
from django.utils import timezone
import traceback

# Define the inline class first to avoid circular imports
class ProductImageInline(admin.TabularInline):
    model = ProductImageMapping
    extra = 1
    verbose_name = 'Additional Image'
    verbose_name_plural = 'Additional Images'
    raw_id_fields = ('image',)
    autocomplete_fields = ('image',)
    fields = ('image', 'image_alt_text', 'is_primary', 'order')
    readonly_fields = ('image_alt_text',)
    
    def image_alt_text(self, obj):
        if obj.image and hasattr(obj.image, 'alt_text'):
            return obj.image.alt_text
        return "No alt text"
    image_alt_text.short_description = 'Alt Text'

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')
    can_delete = False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'total_price', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at', 'updated_at')
    list_editable = ('status',)  # Make status editable directly from the list view
    search_fields = ('user__username', 'id')
    readonly_fields = ('created_at', 'updated_at', 'total_price')
    inlines = [OrderItemInline]
    fieldsets = (
        (None, {
            'fields': ('user', 'status', 'total_price')
        }),
        ('Shipping Information', {
            'fields': ('shipping_address', 'payment_method')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """
        Override save_model to handle stock adjustments when order status changes
        """
        import logging
        logger = logging.getLogger(__name__)
        
        if change:  # Only for existing orders
            old_obj = Order.objects.get(pk=obj.pk)
            old_status = old_obj.status
            new_status = obj.status
            
            logger.info(f"Order {obj.id} status changing from '{old_status}' to '{new_status}'")
            
            # Call the parent's save method to save the order first
            super().save_model(request, obj, form, change)
            
            # Handle stock adjustments based on status changes
            if old_status != new_status:
                if new_status == 'cancelled' and old_status != 'cancelled':
                    # Order cancelled - add stock back
                    logger.info(f"Order {obj.id} cancelled - adding stock back")
                    obj.adjust_stock(increase=True)
                elif old_status == 'cancelled' and new_status != 'cancelled':
                    # Order uncancelled - reduce stock again
                    logger.info(f"Order {obj.id} uncancelled - reducing stock")
                    obj.adjust_stock(increase=False)
                return
        
        # For new orders or no status change, just save
        super().save_model(request, obj, form, change)

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at')
    inlines = [CartItemInline]

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'status', 'is_featured', 'created_at')
    inlines = [ProductImageInline]
    list_filter = ('category', 'status', 'is_featured', 'created_at')
    list_editable = ('price', 'stock', 'status', 'is_featured')
    search_fields = ('name', 'description', 'category__name')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at', 'thumbnail_preview')
    
    def get_queryset(self, request):
        # Only show products that have a category assigned
        qs = super().get_queryset(request)
        return qs.filter(category__isnull=False)
    fieldsets = (
        ('Product Information', {
            'fields': ('name', 'slug', 'category', 'description', 'price', 'stock', 'status', 'is_featured')
        }),
        ('Images', {
            'fields': ('image', 'thumbnail_preview'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 200px;" />', obj.image.url)
        return "No image"
    thumbnail_preview.short_description = 'Preview'
    
    def save_model(self, request, obj, form, change):
        logger = logging.getLogger(__name__)
        
        # Log stock changes for existing products
        if change:
            try:
                old_obj = Product.objects.get(pk=obj.pk)
                if old_obj.stock != obj.stock:
                    # Get stack trace
                    stack_trace = '\n'.join(traceback.format_stack())
                    
                    logger.info(
                        f"ADMIN STOCK CHANGE - Product: {obj.id} ({obj.name})\n"
                        f"Old stock: {old_obj.stock}, New stock: {obj.stock}, "
                        f"Change: {obj.stock - old_obj.stock}\n"
                        f"Changed by: {request.user}\n"
                        f"Time: {timezone.now()}\n"
                        f"Form data: {form.cleaned_data if hasattr(form, 'cleaned_data') else 'N/A'}\n"
                        f"Stack trace:\n{stack_trace}"
                    )
                    
                    # Also log to console for immediate feedback
                    print(f"\n=== ADMIN STOCK CHANGE ===")
                    print(f"Product: {obj.name} (ID: {obj.id})")
                    print(f"Stock changed from {old_obj.stock} to {obj.stock}")
                    print(f"Changed by: {request.user}")
                    print(f"Time: {timezone.now()}")
                    print("Stack trace:")
                    traceback.print_stack()
                    print("\n")
            except Exception as e:
                logger.error(f"Error logging stock change: {e}")
        
        # Generate slug if needed
        if not obj.slug:
            obj.slug = slugify(obj.name)
            
        # Save the product
        super().save_model(request, obj, form, change)
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'category':
            kwargs['queryset'] = Category.objects.filter(level__lte=1)  # Only show top-level and first-level categories
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

# Register Category model with MPTT admin
@admin.register(Category)
class CategoryAdmin(DraggableMPTTAdmin):
    mptt_indent_field = "name"
    list_display = ('tree_actions', 'indented_title', 'name', 'slug', 'product_count', 'view_products_link', 'is_active')
    list_display_links = ('indented_title',)
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at', 'thumbnail_preview')
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'parent', 'description', 'is_active')
        }),
        ('Image', {
            'fields': ('image', 'thumbnail_preview'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 200px;" />', obj.image.url)
        return "No image"
    thumbnail_preview.short_description = 'Preview'
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'
    
    def save_model(self, request, obj, form, change):
        if not obj.slug:
            obj.slug = slugify(obj.name)
        super().save_model(request, obj, form, change)
    
    def indented_title(self, instance):
        return format_html(
            '<div style="text-indent:{}px">{}</div>',
            instance.level * 20,
            instance.name
        )
    indented_title.short_description = 'Category Name'
    
    def view_products_link(self, obj):
        url = (
            reverse('admin:shop_product_changelist') 
            + f'?category__id__exact={obj.id}'
        )
        return format_html(
            '<a class="button" href="{}">View Products ({})</a>',
            url,
            obj.products.count()
        )
    view_products_link.short_description = 'Products'
    view_products_link.allow_tags = True

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'image_preview', 'alt_text', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('alt_text', 'id')
    list_editable = ('alt_text',)
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('image', 'image_preview', 'alt_text')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="150" style="max-height: 150px; object-fit: contain;" alt="{obj.alt_text or "Product image"}" />')
        return "No Image"
    image_preview.short_description = 'Preview'
    image_preview.allow_tags = True

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('new_arrivals_duration_days',)
    
    def has_add_permission(self, request):
        # Only allow one settings instance
        if self.model.objects.count() >= 1:
            return False
        return True

# Register your models here
admin.site.site_header = 'E-Commerce Admin'
admin.site.site_title = 'E-Commerce Administration'
admin.site.index_title = 'Welcome to E-Commerce Admin'
