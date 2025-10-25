
# Where To Go — Django Backend

Django backend для интерактивной карты мест активного отдыха в Москве.

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## API

- `GET /` – Главная страница
- `GET /api/places/` – GeoJSON всех мест
- `GET /api/places/<id>/` – Детали места
- `GET /api/categories/` – Список категорий
- `GET /api/tags/` – Список тегов
- `POST /api/places/<id>/reviews/` – Добавить отзыв
- `POST /api/places/<id>/ratings/` – Добавить рейтинг
- `POST /api/places/<id>/like/` – Лайкнуть место

## Загрузка данных

```bash
python manage.py load_place https://example.com/place.json
```
