# Amount Total API

A cloud-ready Python (FastAPI) web API that reads two amounts and returns their total.

## Endpoints

| Method | Path | Description |
| ------ | ---- | ----------- |
| `POST` | `/api/add` | Adds `firstAmount` and `secondAmount` |
| `GET` | `/health` | Health check for Azure App Service |

### Request / response

```http
POST /api/add
Content-Type: application/json

{
  "firstAmount": 10.50,
  "secondAmount": 5.25
}
```

```json
{
  "firstAmount": "10.50",
  "secondAmount": "5.25",
  "total": "15.75"
}
```

Missing, malformed, or non-numeric input returns `400 Bad Request` with a `message` field. Amounts use Python `Decimal` for exact currency arithmetic.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 5080
```

Then:

```bash
curl -X POST http://localhost:5080/api/add \
  -H "Content-Type: application/json" \
  -d '{"firstAmount": 10.50, "secondAmount": 5.25}'
```

## Run tests

```bash
source .venv/bin/activate
python -m pytest -q
```

## Deploy to Azure App Service

### Option A: Azure CLI (quickest)

```bash
az login
az group create --name amount-total-rg --location southafricanorth
az webapp up --name amount-total-api --resource-group amount-total-rg \
  --runtime "PYTHON:3.12" --sku B1
```

In the Azure portal (or via CLI), set the startup command to:

```bash
gunicorn -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:8000 app:app
```

and configure the health check path to `/health`.

### Option B: GitHub Actions

The workflow in `.github/workflows/azure-webapps-python.yml` installs dependencies, runs tests, and deploys on pushes to `main`.

1. Create an Azure App Service Web App for Python 3.12 (Linux).
2. In the Azure portal, download its Publish Profile.
3. Add a repository secret named `AZURE_WEBAPP_PUBLISH_PROFILE` with the profile contents.
4. Update `AZURE_WEBAPP_NAME` in the workflow to match your app name.
5. Set the App Service startup command as shown in Option A.
