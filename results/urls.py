from django.urls import path
from . import views

app_name = "results"

urlpatterns = [
    path('', views.q1_view, name='q1_pu_results'),
    path('q2/', views.q2_view, name='q2_lga_total'),
    path('q3/', views.q3_view, name='q3_new_pu'),

    # JSON APIs for chained dropdowns
    path('api/wards/<int:lga_id>/', views.get_wards, name='api_wards'),
    path('api/pus/<int:ward_uniqueid>/', views.get_pus, name='api_pus'),
    path('api/results/<str:pu_id>/', views.get_pu_results, name='api_pu_results'),
    path('api/lga-sum/<int:lga_id>/', views.get_lga_sum, name='api_lga_sum'),
]
