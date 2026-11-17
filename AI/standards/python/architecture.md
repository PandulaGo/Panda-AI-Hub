# Python Architecture

## Layering

### Standard Layered Architecture
```
Controllers/Views → Services → Repositories → Database
```

- **Controllers/Views**: Handle HTTP requests/responses, routing
- **Services**: Business logic, orchestration, data transformation
- **Repositories**: Data access, database queries
- **Models**: Data structures, ORM models

## Project Structure

Framework-specific layouts live in the framework standards:
- Django: `AI/standards/django/architecture.md`
- FastAPI: `AI/standards/fastapi/architecture.md`

## Best Practices

### Do
- Use service layer for business logic
- Use repository pattern for data access
- Use type hints everywhere
- Use Pydantic for data validation (FastAPI, see `fastapi/`)
- Use Django REST Framework serializers (Django, see `django/`)
- Use environment variables for configuration
- Use virtual environments
- Write unit tests for services
- Write integration tests for views/routers
- Handle errors explicitly

### Don't
- Don't put business logic in views/controllers
- Don't query database directly from views
- Don't hardcode configuration values
- Don't expose sensitive data
- Don't skip error handling
- Don't use bare except clauses
- Don't mix synchronous and async code unnecessarily
- Don't forget to use database transactions for multi-step operations
- Don't commit .env files
