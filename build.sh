set -o errexit

pip install -r requirements.txt
pytest
python manage.py collectstatic --noinput
python manage.py makemigrations --noinput
python manage.py migrate
