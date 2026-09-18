# Getting Started

# Build and start services
`docker compose up --build`

## Create superuser account
Run command in a separate shell
`docker compose run --rm app python manage.py createsuperuser`