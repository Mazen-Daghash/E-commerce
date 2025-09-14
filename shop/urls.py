from django.urls import path
from . import views
from .views import ProductDetailView, CategoryProductView, CategoryListView

app_name = 'shop'  # Define the app namespace

urlpatterns = [
    # Home page with categories
    path('', views.home, name='home'),
    
    # Product and category views
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('product/<slug:slug>/', ProductDetailView.as_view(), name='product-detail'),
    path('category/<slug:slug>/', CategoryProductView.as_view(), name='category-products'),
    
    # Cart and order views
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add-to-cart'),
    path('cart/', views.view_cart, name='view-cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove-from-cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update-cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_list, name='order-list'),
    path('orders/<int:order_id>/', views.order_detail, name='order-detail'),
    
    # Search and other pages
    path('search/', views.search_products, name='product-search'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('search-autocomplete/', views.product_autocomplete, name='product-autocomplete'),
    path('terms/', views.terms, name='terms'),
    path('privacy/', views.privacy, name='privacy'),
]
