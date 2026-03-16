# Insurance Company Vehicle API

A lightweight FastAPI microservice that looks up vehicle information from the Israeli government vehicle registry.

## Overview

This API acts as a proxy/wrapper around the [Israeli Government Data Portal](https://data.gov.il) vehicle registry. Given a license plate number, it returns structured vehicle data including manufacturer, model, year, and color.

## Tech Stack

- **Framework**: FastAPI 0.115.12
- **Server**: Uvicorn 0.34.0
- **Validation**: Pydantic 2.11.1
- **HTTP Client**: httpx 0.28.1
- **Python**: 3.12
- **Deployment**: Google Cloud Run (Docker)

## Endpoints

### Health Check
```
GET /
GET /health
```
Returns `{"status": "ok"}`

### Vehicle Info Lookup
```
POST /vehicle-info
```

**Request Body:**
```json
{
  "license_plate": "1234567"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "license_plate": "1234567",
    "manufacturer": "TOYOTA",
    "model": "Corolla",
    "year": 2020,
    "color": "לבן"
  }
}
```

**Error Response (400 / 404):**
```json
{
  "success": false,
  "error": "Vehicle not found"
}
```

**Validation Rules:**
- License plate must contain exactly 7 or 8 digits (non-digit characters are stripped before validation)

## Running Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the server:**
   ```bash
   uvicorn main:app --reload --port 8080
   ```

3. **Test the API:**
   ```bash
   curl -X POST http://localhost:8080/vehicle-info \
     -H "Content-Type: application/json" \
     -d '{"license_plate": "1234567"}'
   ```

## Running with Docker

```bash
docker build -t insurance-company-api .
docker run -p 8080:8080 insurance-company-api
```

## Deployment (Google Cloud Run)

```bash
bash deploy.sh
```

The deployment script:
- Enables required Google Cloud APIs
- Builds and pushes the container image
- Deploys to Cloud Run in `us-central1`
- Allows unauthenticated access

**Cloud Run Config:**
- Project: `sacred-analyst-473512-c2`
- Region: `us-central1`
- Service: `insurance-company-api`

## External API

Data is fetched from the Israeli Government Data Portal:

- **URL**: `https://data.gov.il/api/3/action/datastore_search`
- **Resource ID**: `053cea08-09bc-40ec-8f7a-156f0677aff3`
- **Timeout**: 10 seconds

Hebrew field mapping:

| Hebrew Field      | English Field    |
|-------------------|------------------|
| `mispar_rechev`   | `license_plate`  |
| `tozeret_nm`      | `manufacturer`   |
| `kinuy_mishari`   | `model`          |
| `shnat_yitzur`    | `year`           |
| `tzeva_rechev`    | `color`          |

## Interactive Docs

Once running, visit:
- Swagger UI: `http://localhost:8080/docs`
- ReDoc: `http://localhost:8080/redoc`
