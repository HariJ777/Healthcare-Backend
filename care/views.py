from django.shortcuts import get_object_or_404
from rest_framework import generics, mixins, permissions, viewsets
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Doctor, Mapping, Patient
from .serializers import (
    DoctorSerializer, LoginSerializer, MappingSerializer, PatientSerializer,
    RegistrationSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer

    def get_queryset(self):
        return Patient.objects.filter(owner=self.request.user).order_by("id")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class DoctorPermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in permissions.SAFE_METHODS or obj.owner_id == request.user.pk


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.order_by("id")
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated, DoctorPermission]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class MappingViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet
):
    serializer_class = MappingSerializer

    def get_queryset(self):
        return Mapping.objects.filter(patient__owner=self.request.user).select_related("doctor").order_by("id")

    def by_patient(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, owner=request.user)
        mappings = self.get_queryset().filter(patient=patient)
        return Response(self.get_serializer(mappings, many=True).data)
