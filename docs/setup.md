```
python -m pipenv shell
```
```
pipenv install django
```

```
cd C:\Users\Amir\Desktop\Inventory
```

```
django-admin startproject config .
```

```
python manage.py migrate
```

```
python manage.py runserver
```

```
python manage.py startapp core
```

Register in settings:
```
INSTALLED_APPS = [
    ...
    'core',
]
```

```
pipenv install djangorestframework
```

```
python manage.py createsuperuser
```

```
INSTALLED_APPS = [
    ...
    'rest_framework',
]
```