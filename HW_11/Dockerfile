FROM orders-api:local
COPY secure.py .
CMD ["uvicorn", "secure:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
