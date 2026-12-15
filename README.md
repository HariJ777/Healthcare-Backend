# WhatBytes Healthcare API

Django REST Framework backend with PostgreSQL and JWT authentication.

## Local setup

Requires Python 3.10 or newer and PostgreSQL. Run the following from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
$secret = python -c "import secrets; print(secrets.token_urlsafe(64))"
(Get-Content .env) -replace '^SECRET_KEY=$', "SECRET_KEY=$secret" | Set-Content .env
docker compose up -d --wait db
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

The Compose database credentials are for local development. For an existing PostgreSQL server, set DATABASE_URL in .env to your database connection string and skip the Compose command. Keep .env private. Use synthetic records when demonstrating the API.

## Endpoints

Send JSON and use an Authorization header with the value Bearer ACCESS_TOKEN for protected endpoints.

| Method | Path | JSON body or result |
| --- | --- | --- |
| POST | /api/auth/register/ | name, email, password |
| POST | /api/auth/login/ | email, password. Returns access and refresh tokens. |
| POST | /api/auth/refresh/ | refresh. Returns a new access token. |
| POST | /api/patients/ | name, date_of_birth (YYYY-MM-DD), optional phone |
| GET | /api/patients/ | Your patient records |
| GET, PUT, DELETE | /api/patients/{id}/ | Read, replace or delete your patient record |
| POST | /api/doctors/ | name, specialty, optional email |
| GET | /api/doctors/ | All doctors |
| GET, PUT, DELETE | /api/doctors/{id}/ | Read any doctor. The creator can edit or delete. |
| POST | /api/mappings/ | patient and doctor as integer IDs |
| GET | /api/mappings/ | Assignments for your patients |
| GET | /api/mappings/{patient_id}/ | Assignments with doctor details for one patient |
| DELETE | /api/mappings/{mapping_id}/ | Remove one assignment from your patient |

The mapping detail URL uses a patient ID for GET and a mapping ID for DELETE. Duplicate assignments are rejected. Deleting a patient or doctor removes associated assignments.

## Verify

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

The test suite uses DRF's API client, including real bearer tokens and two-account permission checks. The PostgreSQL test user needs permission to create the test database. For a manual Postman run, register, log in, set the bearer token, create a patient and a doctor, assign them, list the assignments, then delete the assignment by its returned ID.
