from rest_framework.test import APITestCase


class HealthcareAPITests(APITestCase):
    patient = {"name": "Sample Patient", "date_of_birth": "2000-01-01"}
    doctor = {"name": "Sample Doctor", "specialty": "General Medicine"}

    def sign_in(self, email):
        credentials = {"email": email, "password": "Valid!Example4372"}
        register = self.client.post("/api/auth/register/", {"name": "Reviewer", **credentials}, format="json")
        self.assertEqual(register.status_code, 201, register.data)
        self.assertNotIn("password", register.data)
        login = self.client.post("/api/auth/login/", credentials, format="json")
        self.assertEqual(login.status_code, 200, login.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        return login.data["access"]

    def create(self, collection, payload):
        result = self.client.post(f"/api/{collection}/", payload, format="json")
        self.assertEqual(result.status_code, 201, result.data)
        return result.data["id"]

    def test_record_and_assignment_lifecycle(self):
        for collection in ("patients", "doctors", "mappings"):
            self.assertEqual(self.client.get(f"/api/{collection}/").status_code, 401)
        self.sign_in("one@example.com")
        patient = self.create("patients", self.patient)
        doctor = self.create("doctors", self.doctor)
        for collection, record, payload in (("patients", patient, self.patient), ("doctors", doctor, self.doctor)):
            detail = f"/api/{collection}/{record}/"
            self.assertEqual(len(self.client.get(f"/api/{collection}/").data), 1)
            self.assertEqual(self.client.get(detail).data["id"], record)
            self.assertEqual(self.client.put(detail, {**payload, "name": "Updated"}, format="json").data["name"], "Updated")
        payload = {"patient": patient, "doctor": doctor}
        mapping = self.create("mappings", payload)
        self.assertEqual(self.client.get("/api/mappings/").data[0]["id"], mapping)
        self.assertEqual(self.client.get(f"/api/mappings/{patient}/").data[0]["doctor_details"]["id"], doctor)
        self.assertEqual(self.client.post("/api/mappings/", payload, format="json").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/mappings/{mapping}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/patients/{patient}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/doctors/{doctor}/").status_code, 204)

    def test_cross_account_access(self):
        self.sign_in("one@example.com")
        patient = self.create("patients", self.patient)
        doctor = self.create("doctors", self.doctor)
        payload = {"patient": patient, "doctor": doctor}
        mapping = self.create("mappings", payload)
        self.sign_in("two@example.com")
        self.assertEqual(self.client.get("/api/patients/").data, [])
        self.assertEqual(self.client.get("/api/mappings/").data, [])
        self.assertEqual(self.client.get(f"/api/doctors/{doctor}/").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/doctors/{doctor}/").status_code, 403)
        patient_url = f"/api/patients/{patient}/"
        self.assertEqual(self.client.get(patient_url).status_code, 404)
        self.assertEqual(self.client.put(patient_url, self.patient, format="json").status_code, 404)
        self.assertEqual(self.client.delete(patient_url).status_code, 404)
        self.assertEqual(self.client.get(f"/api/mappings/{patient}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/mappings/{mapping}/").status_code, 404)
        self.assertEqual(self.client.post("/api/mappings/", payload, format="json").status_code, 404)

    def test_validation(self):
        self.sign_in("one@example.com")
        response = self.client.post("/api/auth/register/", {
            "name": "Other", "email": "ONE@example.com", "password": "Valid!Example4372",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post("/api/patients/", {
            "name": "Sample", "date_of_birth": "2999-01-01",
        }, format="json").status_code, 400)
