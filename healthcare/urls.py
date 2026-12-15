from django.urls import include, path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from care.views import (
    DoctorViewSet, LoginView, MappingViewSet, PatientViewSet, RegisterView,
)

router = SimpleRouter()
router.register("patients", PatientViewSet, basename="patient")
router.register("doctors", DoctorViewSet, basename="doctor")
mapping_detail = MappingViewSet.as_view({"get": "by_patient", "delete": "destroy"})
urlpatterns = [
    path("api/auth/register/", RegisterView.as_view()),
    path("api/auth/login/", LoginView.as_view()),
    path("api/auth/refresh/", TokenRefreshView.as_view()),
    path("api/mappings/", MappingViewSet.as_view({"get": "list", "post": "create"})),
    path("api/mappings/<int:pk>/", mapping_detail),
    path("api/", include(router.urls)),
]
