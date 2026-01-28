from datetime import datetime
from typing import Annotated, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

import tablas as tablas
from db import SessionLocal, engine
from ListaUsuarios import tablas as permiso

app = FastAPI(title="Comercial Global")
tablas.Base.metadata.create_all(bind=engine)

origin = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origin,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

date = datetime.now()
Fecha = date.strftime("%H:%M:%S del %d-%m-%Y")


class ProductosBase(BaseModel):
    Nombre: str
    Precio_Compra: float
    Precio_Venta: float
    Codigo_Barras: str
    Stock_Almacen: int


class CategoriasBase(BaseModel):
    Nombre: str


class SucursalesBase(BaseModel):
    Nombre: str


class AlmacenBase(BaseModel):
    Nombre: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


class Almacen:
    @app.get("/Almacen/{Usuario_ID}/{Almacen_ID}", tags=["Almacen"])
    async def Obtener_Productos(
        Usuario_ID: int, db: db_dependency, Producto_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        query = db.query(tablas.Almacen)
        if Producto_ID:
            query = query.filter(tablas.Almacen.ID == Producto_ID)
        almacenes = query.all()
        if not almacenes:
            raise HTTPException(status_code=404, detail="No se encontró el Almacen")
        resultado = []
        for item in almacenes:
            resultado.append(
                {
                    "ID": item.ID,
                    "Nombre del Producto": item.Nombre_Producto,
                    "Categoria del Producto": item.Categoria_Producto,
                    "Stock del Producto": item.Stock_Almacen,
                }
            )
        return resultado

    @app.put("/Almacen/{Usuario_ID}/{Almacen_ID}", tags=["Almacen"])
    async def Mover_Producto(
        Usuario_ID: int, Sucursal_ID: int, Producto_ID: int, db: db_dependency
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        producto = (
            db.query(tablas.Almacen).filter(tablas.Almacen.ID == Producto_ID).first()
        )
        if not producto:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        product = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Nombre == producto.Nombre_Producto)
            .first()
        )
        if not product:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        sucursal = (
            db.query(tablas.Sucursales)
            .filter(tablas.Sucursales.ID == Sucursal_ID)
            .first()
        )
        if not sucursal:
            raise HTTPException(status_code=404, detail="No se encontro la Sucursal")
        product.Ubicacion = sucursal.Nombre
        if not sucursal:
            raise HTTPException(status_code=404, detail="No se encontro la Sucursal")
        producto_sucursal = tablas.Almacen_Sucursal(
            Nombre_Producto=producto.Nombre_Producto,
            Categoria_Producto=producto.Categoria_Producto,
            Stock_Almacen=producto.Stock_Almacen,
            Sucursal=sucursal.Nombre,
        )
        db.delete(producto)
        db.commit()
        db.add(producto_sucursal)
        db.commit()
        return "El producto se envio a una Sucursal"

    @app.delete("/Almacen/{Usuario_ID}/{Almacen_ID}", tags=["Almacen"])
    async def Eliminar_Productos(Usuario_ID: int, Producto_ID: int, db: db_dependency):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Delete == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        almacen = (
            db.query(tablas.Almacen).filter(tablas.Almacen.ID == Producto_ID).first()
        )
        if not almacen:
            raise HTTPException(status_code=404, detail="No se encontro el Almacen")
        db.delete(almacen)
        db.commit()
        return "Almacen eliminada correctamente"


class Categorias:
    @app.post("/Categoria/{Usuario_ID}", tags=["Categoria"])
    async def Crear_Categoria(
        Usuario_ID: int, Categorias: CategoriasBase, db: db_dependency
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Post == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        categoria = tablas.Categorias(
            Nombre=Categorias.Nombre.capitalize(), ID_Agregado=Usuario_ID
        )
        db.add(categoria)
        db.commit()
        return "Categoria agregada correctamente"

    @app.get("/Categoria/{Usuario_ID}/{Categoria_ID}", tags=["Categoria"])
    async def Obtener_Categoria(
        Usuario_ID: int, db: db_dependency, categoria_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        query = db.query(tablas.Categorias)
        if categoria_ID:
            query = query.filter(tablas.Categorias.ID == categoria_ID)
        categorias = query.all()
        if not categorias:
            raise HTTPException(status_code=404, detail="No se encontró la Categoria")
        resultado = []
        for item in categorias:
            resultado.append(
                {
                    "ID": item.ID,
                    "Nombre de la Categoria": item.Nombre,
                    "Usuario que Agrego el Producto": item.ID_Agregado,
                }
            )
        return resultado

    @app.put("/Categoria/{Usuario_ID}/{Categoria_ID}", tags=["Categoria"])
    async def Actualizar_Categoria(
        Usuario_ID: int,
        Categoria_ID: int,
        categorias: CategoriasBase,
        db: db_dependency,
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Put == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        categoria = (
            db.query(tablas.Categorias)
            .filter(tablas.Categorias.ID == Categoria_ID)
            .first()
        )
        if not categoria:
            raise HTTPException(status_code=404, detail="No se encontro la Categoria")
        productos = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Categoria == categoria.Nombre)
            .all()
        )
        for producto in productos:
            producto.Categoria = categorias.Nombre.capitalize()
            sucursales = (
                db.query(tablas.Almacen_Sucursal)
                .filter(tablas.Almacen_Sucursal.Nombre_Producto == producto.Nombre)
                .all()
            )
            almacenes = (
                db.query(tablas.Almacen)
                .filter(tablas.Almacen.Nombre_Producto == producto.Nombre)
                .all()
            )
            if sucursales:
                for sucursal in sucursales:
                    sucursal.Categoria_Producto = categorias.Nombre.capitalize()
            if almacenes:
                for almacen in almacenes:
                    almacen.Categoria_Producto = categorias.Nombre.capitalize()
        db.commit()
        categoria.Nombre = categorias.Nombre.capitalize()
        categoria.ID_Agregado = Usuario_ID
        db.commit()
        return "Categoria actualizada"

    @app.delete("/Categoria/{Usuario_ID}/{Categoria_ID}", tags=["Categoria"])
    async def Eliminar_Categoria(Usuario_ID: int, Categoria_ID: int, db: db_dependency):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Delete == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        categoria = (
            db.query(tablas.Categorias)
            .filter(tablas.Categorias.ID == Categoria_ID)
            .first()
        )
        if not categoria:
            raise HTTPException(status_code=404, detail="No se encontro la Categoria")
        productos = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Categoria == categoria.Nombre)
            .all()
        )
        for producto in productos:
            db.delete(producto)
        db.commit()
        db.delete(categoria)
        db.commit()
        return "Categoria eliminada correctamente"


class Sucursales:
    @app.post("/Sucursales/{Usuario_ID}", tags=["Sucursal"])
    async def Crear_Sucursal(
        Usuario_ID: int, Sucursales: SucursalesBase, db: db_dependency
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Post == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        sucursal = tablas.Sucursales(
            Nombre=Sucursales.Nombre.capitalize(), ID_Agregado=Usuario_ID
        )
        db.add(sucursal)
        db.commit()
        return "Sucursal agregada correctamente"

    @app.get("/Sucursal/{Usuario_ID}/{Sucursal_ID}", tags=["Sucursal"])
    async def Obtener_Sucursal(
        Usuario_ID: int, db: db_dependency, sucursal_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        query = db.query(tablas.Sucursales)
        if sucursal_ID:
            query = query.filter(tablas.Sucursales.ID == sucursal_ID)
        sucursales = query.all()
        if not sucursales:
            raise HTTPException(status_code=404, detail="No se encontró la Sucursal")
        resultado = []
        for item in sucursales:
            resultado.append(
                {
                    "ID": item.ID,
                    "Nombre de la Sucursal": item.Nombre,
                    "Usuario que Agrego el Producto": item.ID_Agregado,
                }
            )
        return resultado

    @app.get("/Almacen_Sucursal/{Usuario_ID}/{Sucursal_ID}", tags=["Sucursal"])
    async def Obtener_Producto(
        Usuario_ID: int, db: db_dependency, sucursal_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        query = db.query(tablas.Almacen_Sucursal)
        if sucursal_ID:
            query = query.filter(tablas.Almacen_Sucursal.ID == sucursal_ID)
        sucursales = query.all()
        if not sucursales:
            raise HTTPException(status_code=404, detail="No se encontró la Sucursal")
        resultado = []
        for item in sucursales:
            resultado.append(
                {
                    "ID": item.ID,
                    "Nombre del Producto": item.Nombre_Producto,
                    "Categoria del Producto": item.Categoria_Producto,
                    "Stock de Almacen": item.Stock_Almacen,
                    "Sucursal del Almacen": item.Sucursal,
                }
            )
        return resultado

    @app.put("/Sucursal/{Usuario_ID}/{Sucursal_ID}", tags=["Sucursal"])
    async def Actualizar_Sucursal(
        Usuario_ID: int, Sucursal_ID: int, sucursales: SucursalesBase, db: db_dependency
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Put == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        sucursal = (
            db.query(tablas.Sucursales)
            .filter(tablas.Sucursales.ID == Sucursal_ID)
            .first()
        )
        if not sucursal:
            raise HTTPException(status_code=404, detail="No se encontro la Sucursal")
        productos = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Ubicacion == sucursal.Nombre)
            .all()
        )
        for producto in productos:
            producto.Ubicacion = sucursales.Nombre.capitalize()
        db.commit()
        sucursals = (
            db.query(tablas.Almacen_Sucursal)
            .filter(tablas.Almacen_Sucursal.Sucursal == sucursal.Nombre)
            .all()
        )
        if sucursals:
            for sucursale in sucursals:
                sucursale.Sucursal = sucursales.Nombre.capitalize()
        db.commit()
        sucursal.Nombre = sucursales.Nombre.capitalize()
        sucursal.ID_Agregado = Usuario_ID
        db.commit()
        return "Sucursal actualizada"

    @app.put("/Sucursal/{Usuario_ID}", tags=["Sucursal"])
    async def Mover_Producto(Usuario_ID: int, Producto_ID: int, db: db_dependency):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        producto = (
            db.query(tablas.Almacen_Sucursal)
            .filter(tablas.Almacen_Sucursal.ID == Producto_ID)
            .first()
        )
        if not producto:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        product = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Nombre == producto.Nombre_Producto)
            .first()
        )
        if not product:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        producto_almacen = tablas.Almacen(
            Nombre_Producto=producto.Nombre_Producto,
            Categoria_Producto=producto.Categoria_Producto,
            Stock_Almacen=producto.Stock_Almacen,
        )
        product.Ubicacion = "Almacen Principal"
        db.delete(producto)
        db.commit()
        db.add(producto_almacen)
        db.commit()
        return "El producto se envio al Almacen"

    @app.delete("/Sucursal/{Usuario_ID}/{Sucursal_ID}", tags=["Sucursal"])
    async def Eliminar_Sucursal(Usuario_ID: int, Sucursal_ID: int, db: db_dependency):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Delete == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        sucursal = (
            db.query(tablas.Sucursales)
            .filter(tablas.Sucursales.ID == Sucursal_ID)
            .first()
        )
        if not sucursal:
            raise HTTPException(status_code=404, detail="No se encontro la Sucursal")
        productos = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Ubicacion == sucursal.Nombre)
            .all()
        )
        for producto in productos:
            db.delete(producto)
        db.commit()
        db.delete(sucursal)
        db.commit()
        return "Sucursal eliminada correctamente"


class Productos:
    @app.post("/Producto/{Usuario_ID}/{Categoria_ID}/{Sucursal_ID}", tags=["Producto"])
    async def Crear_Producto(
        Usuario_ID: int,
        categoria_ID: int,
        productos: ProductosBase,
        db: db_dependency,
        sucursal_ID: Optional[int] = Query(None),
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Post == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        categoria = (
            db.query(tablas.Categorias)
            .filter(tablas.Categorias.ID == categoria_ID)
            .first()
        )
        sucursal = (
            db.query(tablas.Sucursales)
            .filter(tablas.Sucursales.ID == sucursal_ID)
            .first()
        )
        if not categoria:
            raise HTTPException(status_code=404, detail="No se encontro la Categoria")
        if sucursal_ID and not sucursal:
            raise HTTPException(status_code=404, detail="No se encontro la Sucursal")
        if sucursal:
            producto = tablas.Productos(
                Nombre=productos.Nombre.capitalize(),
                Precio_Compra=productos.Precio_Compra,
                Precio_Venta=productos.Precio_Venta,
                Codigo_Barras=productos.Codigo_Barras,
                Categoria=categoria.Nombre,
                Ubicacion=sucursal.Nombre,
                Stock_Almacen=productos.Stock_Almacen,
                ID_Agregado=Usuario_ID,
            )
            agregar_sucursal = tablas.Almacen_Sucursal(
                Nombre_Producto=productos.Nombre.capitalize(),
                Categoria_Producto=categoria.Nombre,
                Stock_Almacen=producto.Stock_Almacen,
                Sucursal=sucursal.Nombre,
            )
            db.add(producto)
            db.commit()
            db.add(agregar_sucursal)
            db.commit()
        if not sucursal_ID:
            producto = tablas.Productos(
                Nombre=productos.Nombre.capitalize(),
                Precio_Compra=productos.Precio_Compra,
                Precio_Venta=productos.Precio_Venta,
                Codigo_Barras=productos.Codigo_Barras,
                Categoria=categoria.Nombre,
                Ubicacion="Almacen Principal",
                Stock_Almacen=productos.Stock_Almacen,
                ID_Agregado=Usuario_ID,
            )
            agregar_almacen = tablas.Almacen(
                Nombre_Producto=productos.Nombre.capitalize(),
                Categoria_Producto=categoria.Nombre,
                Stock_Almacen=producto.Stock_Almacen,
            )
            db.add(producto)
            db.commit()
            db.add(agregar_almacen)
            db.commit()
        return "Se ha ingresado el producto correctamente"

    @app.get("/Producto/{Usuario_ID}/{Producto_ID}", tags=["Producto"])
    async def Obtener_Producto(
        Usuario_ID: int, db: db_dependency, producto_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        query = db.query(tablas.Productos)
        if producto_ID:
            query = query.filter(tablas.Productos.ID == producto_ID)
        productos = query.all()
        if not productos:
            raise HTTPException(status_code=404, detail="No se encontró el Producto")
        resultado = []
        for item in productos:
            resultado.append(
                {
                    "ID": item.ID,
                    "Nombre del Producto": item.Nombre,
                    "Precio de Compra": f"${item.Precio_Compra}",
                    "Precio de Venta": f"${item.Precio_Venta}",
                    "Codigo de Barras": item.Codigo_Barras,
                    "Categoria del Producto": item.Categoria,
                    "Ubicacion del Producto": item.Ubicacion,
                    "Stock de Almacen": item.Stock_Almacen,
                    "Usuario que Agrego el Producto": item.ID_Agregado,
                }
            )
        return resultado

    @app.put("/Producto/{Usuario_ID}/{Producto_ID}", tags=["Producto"])
    async def Actualizar_Producto(
        Usuario_ID: int,
        Producto_ID: int,
        productos: ProductosBase,
        db: db_dependency,
        Categoria_ID: Optional[int] = Query(None),
        Sucursal_ID: Optional[int] = Query(None),
        Almacen_ID: Optional[int] = Query(None),
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Put == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        producto = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.ID == Producto_ID)
            .first()
        )
        if Categoria_ID:
            categoria = (
                db.query(tablas.Categorias)
                .filter(tablas.Categorias.ID == Categoria_ID)
                .first()
            )
            if not categoria:
                raise HTTPException(
                    status_code=404, detail="No se encontro la Categoria"
                )
            producto.Categoria = categoria.Nombre
        if Sucursal_ID:
            sucursal = (
                db.query(tablas.Sucursales)
                .filter(tablas.Sucursales.ID == Sucursal_ID)
                .first()
            )
            if not sucursal:
                raise HTTPException(
                    status_code=404, detail="No se encontro la Sucursal"
                )
            producto_almacen = (
                db.query(tablas.Almacen)
                .filter(tablas.Almacen.Nombre_Producto == producto.Nombre)
                .first()
            )
            if not producto_almacen:
                producto_sucursale = (
                    db.query(tablas.Almacen_Sucursal)
                    .filter(tablas.Almacen_Sucursal.Nombre_Producto == producto.Nombre)
                    .first()
                )
                if not producto_sucursale:
                    raise HTTPException(
                        status_code=404, detail="No se encontro el Producto"
                    )
                producto_sucursale.Nombre_Producto = productos.Nombre.capitalize()
                producto_sucursale.Categoria_Producto = categoria.Nombre
                producto_sucursale.Stock_Almacen = productos.Stock_Almacen
                producto_sucursale.Sucursal = sucursal.Nombre
            if not (producto_almacen == None):
                db.delete(producto_almacen)
                db.commit()
                producto_sucursal = tablas.Almacen_Sucursal(
                    Nombre_Producto=productos.Nombre.capitalize(),
                    Categoria_Producto=categoria.Nombre,
                    Stock_Almacen=productos.Stock_Almacen,
                    Sucursal=sucursal.Nombre,
                )
                db.add(producto_sucursal)
                db.commit()
                producto.Ubicacion = sucursal.Nombre
        if Almacen_ID:
            sucursal_producto = (
                db.query(tablas.Almacen_Sucursal)
                .filter(tablas.Almacen_Sucursal.Nombre_Producto == producto.Nombre)
                .first()
            )
            if not sucursal_producto:
                producto_almacene = (
                    db.query(tablas.Almacen)
                    .filter(tablas.Almacen.Nombre_Producto == producto.Nombre)
                    .first()
                )
                if not producto_almacene:
                    raise HTTPException(
                        status_code=404, detail="No se encontro el Producto"
                    )
                producto_almacene.Nombre_Producto = productos.Nombre.capitalize()
                producto_almacene.Categoria_Producto = categoria.Nombre
                producto_almacene.Stock_Almacen = productos.Stock_Almacen
            if not (sucursal_producto == None):
                db.delete(sucursal_producto)
                almacen_producto = tablas.Almacen(
                    Nombre_Producto=productos.Nombre.capitalize(),
                    Categoria_Producto=categoria.Nombre,
                    Stock_Almacen=productos.Stock_Almacen,
                )
                db.add(almacen_producto)
                db.commit()
                producto.Ubicacion = "Almacen Principal"
        producto.Nombre = productos.Nombre.capitalize()
        producto.Precio_Compra = productos.Precio_Compra
        producto.Precio_Venta = productos.Precio_Venta
        producto.Codigo_Barras = productos.Codigo_Barras
        producto.Stock_Almacen = productos.Stock_Almacen
        producto.ID_Agregado = Usuario_ID
        db.commit()
        return "Producto actualizado"

    @app.patch("/Producto/{Usuario_ID}/{Producto_ID}", tags=["Producto"])
    async def Agregar_Producto(
        Usuario_ID: int, Producto_ID: int, Cantidad_Agregar: int, db: db_dependency
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Patch == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        producto = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.ID == Producto_ID)
            .first()
        )
        almacen = (
            db.query(tablas.Almacen)
            .filter(tablas.Almacen.Nombre_Producto == producto.Nombre)
            .first()
        )
        sucursal = (
            db.query(tablas.Almacen_Sucursal)
            .filter(tablas.Almacen_Sucursal.Nombre_Producto == producto.Nombre)
            .first()
        )
        if not producto:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        if not almacen and not sucursal:
            raise HTTPException(
                status_code=404, detail="No se encontro el Producto en el almacen"
            )
        producto.Stock_Almacen += Cantidad_Agregar
        if almacen:
            almacen.Stock_Almacen += Cantidad_Agregar
        if sucursal:
            sucursal.Stock_Almacen += Cantidad_Agregar
        db.commit()
        return "Producto actualizado"

    @app.delete("/Producto/{Usuario_ID}/{Producto_ID}", tags=["Producto"])
    async def Eliminar_Producto(Usuario_ID: int, Producto_ID: int, db: db_dependency):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Delete == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        producto = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.ID == Producto_ID)
            .first()
        )
        if not producto:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        db.commit()
        db.delete(producto)
        return "Producto eliminado correctamente"


class Ventas:
    @app.post("/Ventas/{Usuario_ID}/{Producto_ID}", tags=["Ventas"])
    async def Crear_Venta(
        Codigo_Barras: str, Cantidad_Producto: int, Sucursal_ID: int, db: db_dependency
    ):
        producto = (
            db.query(tablas.Productos)
            .filter(tablas.Productos.Codigo_Barras == Codigo_Barras)
            .first()
        )
        if not producto:
            raise HTTPException(status_code=404, detail="No se encontro el Producto")
        if Cantidad_Producto > producto.Stock_Almacen:
            raise HTTPException(status_code=404, detail="No hay stock suficiente")
        sucursal = (
            db.query(tablas.Sucursales)
            .filter(tablas.Sucursales.ID == Sucursal_ID)
            .first()
        )
        if not sucursal:
            raise HTTPException(status_code=404, detail="No existe la sucursal")
        almacen = (
            db.query(tablas.Almacen_Sucursal)
            .filter(tablas.Almacen_Sucursal.Sucursal == sucursal.Nombre)
            .all()
        )
        if not almacen:
            raise HTTPException(status_code=404, detail="No existe tal almacen")
        productos = (
            db.query(tablas.Almacen_Sucursal)
            .filter(tablas.Almacen_Sucursal.Nombre_Producto == producto.Nombre)
            .first()
        )
        if productos in almacen:
            productos.Stock_Almacen -= Cantidad_Producto
            Total_Venta = Cantidad_Producto * producto.Precio_Venta
            producto.Stock_Almacen -= Cantidad_Producto
            Venta = tablas.Ventas(
                Producto_Nombre=producto.Nombre,
                Cantidad_Producto=Cantidad_Producto,
                Total_Venta=Total_Venta,
                Codigo_Barras=Codigo_Barras,
                Categoria=producto.Categoria,
                Sucursal=sucursal.Nombre,
                Fecha_Venta=Fecha,
            )
            db.add(Venta)
            db.commit()
            return {
                "Nombre del Producto": producto.Nombre,
                "Cantidad de Producto": Cantidad_Producto,
                "Total de Venta": f"$ {Total_Venta}",
                "Codigo de Barras": Codigo_Barras,
                "Categoria del Producto": producto.Categoria,
                "Ubicacion del Producto": producto.Ubicacion,
                "Fecha de Venta": Fecha,
            }
        if productos not in almacen:
            raise HTTPException(
                status_code=404, detail="No existe el producto en esta sucursal"
            )

    @app.get("/Ventas/{Usuario_ID}/{Ventas_ID}", tags=["Ventas"])
    async def Obtener_Ventas(
        Usuario_ID: int, db: db_dependency, ventas_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        query = db.query(tablas.Ventas)
        if ventas_ID:
            query = query.filter(tablas.Ventas.ID == ventas_ID)
        ventas = query.all()
        if not ventas:
            raise HTTPException(status_code=404, detail="No se encontró la Venta")
        resultado = []
        for item in ventas:
            resultado.append(
                {
                    "ID": item.ID,
                    "Nombre del Producto": item.Producto_Nombre,
                    "Cantidad del Producto": item.Cantidad_Producto,
                    "Precio de Venta": f"${item.Total_Venta}",
                    "Codigo de Barras": item.Codigo_Barras,
                    "Categoria del Producto": item.Categoria,
                    "Sucursal del Producto": item.Sucursal,
                    "Fecha de Venta": item.Fecha_Venta,
                }
            )
        return resultado

    @app.get("/Dinero_Ventas/{Usuario_ID}/{Sucursal_ID}", tags=["Ventas"])
    async def Dinero_Obtenido(
        Usuario_ID: int, db: db_dependency, sucursal_ID: Optional[int] = Query(None)
    ):
        usuario = (
            db.query(permiso.Usuarios).filter(permiso.Usuarios.ID == Usuario_ID).first()
        )
        if not usuario:
            raise HTTPException(status_code=404, detail="No se encontro el Usuario")
        permisos = (
            db.query(permiso.Permiso)
            .filter(permiso.Permiso.ID == usuario.ID_Tipo_Usuario)
            .first()
        )
        if not permisos:
            raise HTTPException(status_code=404, detail="No se encontro el Permiso")
        if permisos.Get == False:
            raise HTTPException(
                status_code=404, detail="No tienes permisos para realizar esta accion"
            )
        ventas = 0
        cantidad = 0
        if sucursal_ID:
            sucursal = (
                db.query(tablas.Sucursales)
                .filter(tablas.Sucursales.ID == sucursal_ID)
                .first()
            )
            ventas_sucursal = (
                db.query(tablas.Ventas)
                .filter(tablas.Ventas.Sucursal == sucursal.Nombre)
                .all()
            )
            for venta_sucursal in ventas_sucursal:
                ventas += venta_sucursal.Total_Venta
                cantidad += venta_sucursal.Cantidad_Producto
            return f"El total del dinero obtenido por {cantidad} productos en la {sucursal.Nombre} es de ${ventas} dolares"
        total_ventas = (
            db.query(tablas.Ventas).filter(tablas.Ventas.Total_Venta >= 0).all()
        )
        for venta in total_ventas:
            ventas += venta.Total_Venta
            cantidad += venta.Cantidad_Producto
        return f"El total del dinero obtenido por {cantidad} productos en todas las sucursales es de ${ventas} dolares"
