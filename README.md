Here’s your README.md version, properly formatted for GitHub or similar:

````markdown
# Wiremit Backend Developer Technical Interview Project

## Project Overview
This project is a backend service for **Wiremit** that aggregates forex rates from three different public APIs, calculates a weighted average, and applies a markup.  

It is built with:
- **Django**
- **Django REST Framework**
- **Celery**
- **Redis**

The service provides **authenticated API endpoints** for retrieving the latest and historical forex rates.

---

## How to Run the API

The entire application is containerized using **Docker** and **Docker Compose** for easy setup and running.

### **Prerequisites**
- Docker installed
- Docker Compose installed

---

### **1. Build and Run the Containers**
From the project root directory, run:
```bash
docker compose up --build
````

This will:

* Build the Docker images
* Start:

  * Django web server
  * Celery worker
  * Celery beat scheduler
  * Redis server

> **Note:** The `--build` flag is only required the first time or after changes to `Dockerfile` or `requirements.txt`.
> For subsequent runs:

```bash
docker compose up
```

---

### **2. Run Migrations**

Once containers are running, apply database migrations:

```bash
docker compose run --rm web python manage.py makemigrations forex
docker compose run --rm web python manage.py migrate
```

---

### **3. Access the API**

The API will be available at:

```
http://localhost:8000
```

---

## Authentication Flow

This service uses **JWT (JSON Web Tokens)** for authentication.
All rate endpoints are **protected** and require a valid token.

### **Sign Up**

```http
POST http://localhost:8000/api/signup/
Content-Type: application/json

{
    "username": "yourusername",
    "password": "yourpassword"
}
```

---

### **Log In**

```http
POST http://localhost:8000/api/login/
Content-Type: application/json

{
    "username": "yourusername",
    "password": "yourpassword"
}
```

The response will include:

* `access` token
* `refresh` token

Use the **access token** in the `Authorization` header for subsequent requests:

```
Authorization: Bearer <your_access_token>
```

---

## API Endpoints

| Method | Endpoint                 | Description                                                                           |
| ------ | ------------------------ | ------------------------------------------------------------------------------------- |
| GET    | `/api/rates/`            | Retrieves latest aggregated rates for all currency pairs                              |
| GET    | `/api/rates/{currency}/` | Retrieves latest aggregated rate for a specific pair (e.g. `/api/rates/USD-GBP/`)     |
| GET    | `/api/historical/rates/` | Retrieves paginated list of historical rates, filterable by date (`?date=YYYY-MM-DD`) |

---

## Rate Aggregation Logic

The aggregation is handled by a **Celery periodic task** that runs **every hour**.

1. **Data Fetching**

   * Fetches rates for `USD`, `GBP`, and `ZAR` from three public APIs.

2. **Averaging**

   * Calculates a **simple average** for:

     * USD-GBP
     * USD-ZAR
     * ZAR-GBP

3. **Markup**

   * Adds a `0.10` markup to the average rate.

4. **Persistence**

   * Saves the final rate and timestamp to the **Rate** model in PostgreSQL.

---

## Design Thinking & Technical Considerations

### **1. Security**

* JWT authentication for all endpoints.
* Sensitive credentials stored in environment variables (`.env` or `docker-compose.yml`), never hardcoded.

### **2. Error Resilience**

* External API calls wrapped in `try-except`.
* If one API fails, the task logs the error and continues with the others.

### **3. Performance & Scalability**

* **Celery** runs heavy aggregation tasks asynchronously, keeping API requests fast.
* **PostgreSQL** stores historical rate data efficiently.
* **Docker Compose** makes horizontal scaling easy (add more web or Celery worker containers as needed).
