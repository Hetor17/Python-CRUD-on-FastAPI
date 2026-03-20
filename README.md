# API CRUD con FastAPI y PostgreSQL

API backend para la gestión CRUD de inventario y operación comercial, con módulos de productos, categorías, sucursales, almacén, ventas y control de permisos de usuario.
Construida con FastAPI, Pydantic y SQLAlchemy sobre PostgreSQL.

## Tecnologías

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL

## Funcionalidades

- Gestión de productos
- Gestión de categorías
- Gestión de sucursales y almacén
- Registro de ventas
- Control de usuarios y permisos

## Requisitos previos

- Python 3.11 o superior
- PostgreSQL
- pip
- Git

## Instalación y ejecución

```bash
git clone https://github.com/Hetor17/Python-CRUD-on-FastAPI
cd Python-CRUD-on-FastAPI
python -m venv .venv
```

### Activar entorno virtual

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

### Instalar dependencias y ejecutar

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

### Ejecutar módulo ListaUsuarios

```bash
uvicorn ListaUsuarios.main:app --reload --port 8001
```

Si la API principal no está ejecutándose, también puedes iniciar ListaUsuarios en el puerto por defecto:

```bash
uvicorn ListaUsuarios.main:app --reload
```

## Variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=postgresql://usuario:contrasena@localhost:5432/nombre_base_datos
```

## Documentación interactiva

- API principal (main.py)
  - Swagger UI: http://127.0.0.1:8000/docs
  - ReDoc: http://127.0.0.1:8000/redoc (opcional)
- Módulo ListaUsuarios
  - Swagger UI: http://127.0.0.1:8001/docs
  - ReDoc: http://127.0.0.1:8001/redoc (opcional)

Nota: en este proyecto se recomienda usar Swagger UI (/docs) como documentación principal. Si ReDoc no carga en tu entorno, no afecta el funcionamiento de la API ni del esquema OpenAPI.

## Endpoints de ejemplo

- GET /Producto/{Usuario_ID}/{Producto_ID}: lista o filtra productos
- POST /Producto/{Usuario_ID}/{Categoria_ID}/{Sucursal_ID}: crea un producto
  ```json
  {
    "Nombre": "Laptop",
    "Precio": 1500.00,
    "Stock": 10,
    "Descripcion": "Laptop de alto rendimiento"
  }
  ```
- GET /Categoria/{Usuario_ID}/{Categoria_ID}: lista o filtra categorías
- POST /Ventas/{Usuario_ID}/{Producto_ID}: registra una venta
- POST /Permiso/: crea un tipo de permiso
- POST /Usuario/{Permiso_ID}: crea un usuario

## Acceso a ListaUsuarios

Para administrar permisos y usuarios, inicia el módulo ListaUsuarios y usa sus rutas en el puerto 8001:

- POST /Permiso/
- GET /Permiso/{Permiso_ID}
- PUT /Permiso/{Permiso_ID}
- DELETE /Permiso/{Permiso_ID}
- POST /Usuario/{Permiso_ID}
- GET /Usuario/{Usuario_ID}
- PUT /Usuario/{Usuario_ID}
- DELETE /Usuario/{Usuario_ID}

## Autor

Héctor Edmundo Morgan Ravelo
GitHub: https://github.com/Hetor17

## Licencia

Uso académico / portafolio personal.