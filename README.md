# City Petals

A city flower delivery service application built in Python.

## Project Structure

```
src/city_petals/
  models/       - Domain models (Flower, Customer, Order)
  services/     - Business logic (Delivery, Inventory, Pricing)
  utils/        - Validators and formatters
tests/          - Unit tests mirroring src layout
```

## Setup

```bash
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

This will run all tests with coverage reporting (configured in `pyproject.toml`).

## Linting

```bash
ruff check .
```
