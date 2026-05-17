# Fruit Recognition Backend

## This is Backend directory written on FastAPI

### Endpoints:
1. GET `/api/v1/meta` 
2. GET `/api/v1/fruits`
3. POST `/api/v1/predictions`
4. GET `/api/v1/status`


## Запуск
1. `pip install -r requirements.txt`
2. `добавить .env`
3. `прописать url для БД в alembic.ini (postgresql+psycopg2)`
4. `alembic upgrade head`
5. `py src/main.py`
