from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Doctor, Mapping, Patient, User


class RegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)

    class Meta:
        model = User
        fields = ["id", "name", "email", "password"]

    def validate(self, attrs):
        attrs["email"] = attrs["email"].lower()
        validate_password(attrs["password"], User(name=attrs["name"], email=attrs["email"]))
        return attrs

    def create(self, validated_data):
        try:
            with transaction.atomic():
                return User.objects.create_user(**validated_data)
        except IntegrityError as exc:
            raise serializers.ValidationError({"email": "This email is already registered."}) from exc


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        attrs["email"] = attrs["email"].strip().lower()
        return super().validate(attrs)


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["id", "name", "date_of_birth", "phone"]

    def validate_date_of_birth(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ["id", "name", "specialty", "email"]


class MappingSerializer(serializers.ModelSerializer):
    patient = serializers.IntegerField(source="patient_id", min_value=1, max_value=2**63 - 1)
    doctor_details = DoctorSerializer(source="doctor", read_only=True)

    class Meta:
        model = Mapping
        fields = ["id", "patient", "doctor", "doctor_details"]
        validators = []

    def create(self, validated_data):
        with transaction.atomic():
            patient = get_object_or_404(
                Patient.objects.select_for_update(),
                pk=validated_data["patient_id"],
                owner=self.context["request"].user,
            )
            doctor = get_object_or_404(
                Doctor.objects.select_for_update(), pk=validated_data["doctor"].pk
            )
            mapping, created = Mapping.objects.get_or_create(patient=patient, doctor=doctor)
            if not created:
                raise serializers.ValidationError({"doctor": "Already assigned to this patient."})
            return mapping
