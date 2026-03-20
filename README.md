# API CRUD con FastAPI y PostgreSQL

API backend para gestion CRUD de inventario y operacion comercial, con modulos de productos, categorias, sucursales, almacen, ventas y control de permisos de usuario, construida con FastAPI, Pydantic y SQLAlchemy sobre PostgreSQL.

## Tecnologias

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL

## Requisitos Previos

- Python 3.11 o superior
- PostgreSQL
- pip
- Git

## Instalacion y Ejecucion

```bash
git clone <URL_DEL_REPOSITORIO>
cd "CRUD FastApi"
python -m venv .venv
```

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Documentacion interactiva disponible en:

```text
http://127.0.0.1:8000/docs
```

## Variables de Entorno

```env
DATABASE_URL=postgresql://usuario:contrasena@localhost:5432/nombre_base_datos
```