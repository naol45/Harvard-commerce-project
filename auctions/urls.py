from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create_listing", views.create_listing, name="create_listing"),
    path("listing/<int:pk>", views.single_listing, name="listing"),
    path("listing/close/<int:pk>", views.close_bid, name="closebid"),
    path("watchlist", views.watchlist, name="watchlist"),
    path("catagories", views.catagories, name="catagories"),
    path("catagories/<str:catagory_name>/", views.catagory, name="catagory"),
]
