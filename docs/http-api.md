# HTTP API pilot

Run a real HTTP server backed by the 10 intentionally defective domain fixtures:

```bash
python3 applications/sample-api/server.py --host 127.0.0.1 --port 8080
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/customers/1
curl -X POST http://127.0.0.1:8080/emails/normalize -H 'Content-Type: application/json' -d '{"email":" ADA@EXAMPLE.COM "}'
python3 -m unittest tests.test_http_api -v
```

Endpoints: GET /health, GET /customers/{id}, GET /products, POST /emails/normalize, POST /transfers, POST /inventory/reserve, POST /authorize, POST /payments, POST /accounts/update, POST /orders.

The HTTP server is a minimal stdlib adapter for local experiments, not a production-ready service. Domain fixtures are deliberately buggy and use shared in-memory state. Do not expose this server publicly. The baseline defect tests currently exercise domain functions, not all HTTP endpoints.
