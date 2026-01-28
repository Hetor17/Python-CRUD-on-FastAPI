from typing import Annotated, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

import ListaUsuarios.tablas as tablas
from db import SessionLocal, engine

app = FastAPI(title="Lista de Usuarios")
tablas.Base.metadata.create_all(bind=engine)


class PermisoBase(BaseModel):
    Tipo_Usuario: str
    Post: bool
    Get: bool
    Put: bool
    Patch: bool
    Delete: bool


class UsuarioBase(BaseModel):
    Nombre: str
    Contraseña: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@app.post("/Permiso/", tags=["Permiso"])
async def Crear_Permiso(Permiso: PermisoBase, db: db_dependency):
    permiso = tablas.Permiso(
        Tipo_Usuario=Permiso.Tipo_Usuario.capitalize(),
        Post=Permiso.Post,
        Get=Permiso.Get,
        Put=Permiso.Put,
        Patch=Permiso.Patch,
        Delete=Permiso.Delete,
    )
    db.add(permiso)
    db.commit()
    return "Permiso agregado correctamente"


@app.post("/Usuario/{Permiso_ID}", tags=["Usuario"])
async def Crear_Usuario(Permiso_ID: int, Usuario: UsuarioBase, db: db_dependency):
    permiso = db.query(tablas.Permiso).filter(tablas.Permiso.ID == Permiso_ID).first()
    if not permiso:
        raise HTTPException(status_code=404, detail="No se encontro el permiso")
    usuario = tablas.Usuarios(
        Nombre=Usuario.Nombre.capitalize(),
        Nombre_Tipo=permiso.Tipo_Usuario,
        ID_Tipo_Usuario=permiso.ID,
        Contraseña=Usuario.Contraseña,
    )
    db.add(usuario)
    db.commit()
    return "Se ha ingresado el usuario correctamente"


@app.get("/Permiso/{Permiso_ID}", tags=["Permiso"])
async def Obtener_Permiso(db: db_dependency, permiso_ID: Optional[int] = Query(None)):
    query = db.query(tablas.Permiso)
    if permiso_ID:
        query = query.filter(tablas.Permiso.ID == permiso_ID)
    permisos = query.all()
    if not permisos:
        raise HTTPException(status_code=404, detail="No se encontró el Permiso")
    resultado = []
    for item in permisos:
        resultado.append(
            {
                "ID": item.ID,
                "Tipo de Usuario": item.Tipo_Usuario,
                "Permiso para crear": item.Post,
                "Permiso para obtener": item.Get,
                "Permiso para editar": item.Put,
                "Permiso para agregar": item.Patch,
                "Permiso para borrar": item.Delete,
            }
        )
    return resultado


@app.get("/Usuario/{Usuario_ID}", tags=["Usuario"])
async def Obtener_Usuario(db: db_dependency, usuario_ID: Optional[int] = Query(None)):
    query = db.query(tablas.Usuarios)
    if usuario_ID:
        query = query.filter(tablas.Usuarios.ID == usuario_ID)
    usuarios = query.all()
    if not usuarios:
        raise HTTPException(status_code=404, detail="No se encontraron usuarios")
    resultado = []
    for item in usuarios:
        resultado.append(
            {
                "ID": item.ID,
                "Nombre de Usuario": item.Nombre,
                "Tipo de Usuario": item.Nombre_Tipo,
            }
        )
    return resultado


@app.put("/Permiso/{Permiso_ID}", tags=["Permiso"])
async def Actualizar_Permiso(Permiso_ID: int, permisos: PermisoBase, db: db_dependency):
    permiso = db.query(tablas.Permiso).filter(tablas.Permiso.ID == Permiso_ID).first()
    if not permiso:
        raise HTTPException(status_code=404, detail="No se encontro la permiso")
    usuarios = (
        db.query(tablas.Usuarios)
        .filter(tablas.Usuarios.Nombre_Tipo == permiso.Tipo_Usuario)
        .all()
    )
    for usuario in usuarios:
        usuario.Nombre_Tipo = permisos.Tipo_Usuario.capitalize()
    db.commit()
    permiso.Tipo_Usuario = permisos.Tipo_Usuario.capitalize()
    permiso.Post = permisos.Post
    permiso.Get = permisos.Get
    permiso.Put = permisos.Put
    permiso.Patch = permisos.Patch
    permiso.Delete = permisos.Delete
    db.commit()
    return "Permiso actualizado"


@app.put("/Usuario/{Usuario_ID}", tags=["Usuario"])
async def Actualizar_Usuario(Usuario_ID: int, usuarios: UsuarioBase, db: db_dependency):
    usuario = db.query(tablas.Usuarios).filter(tablas.Usuarios.ID == Usuario_ID).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="No se encontro el usuario")
    usuario.Nombre = usuarios.Nombre.capitalize()
    usuario.Contraseña = usuarios.Contraseña
    db.commit()
    return "Usuario actualizado"


@app.delete("/Permiso/{Permiso_ID}", tags=["Permiso"])
async def Eliminar_Permiso(Permiso_ID: int, db: db_dependency):
    permiso = db.query(tablas.Permiso).filter(tablas.Permiso.ID == Permiso_ID).first()
    if not permiso:
        raise HTTPException(status_code=404, detail="No se encontro el Permiso")
    usuarios = (
        db.query(tablas.Usuarios)
        .filter(tablas.Usuarios.Tipo_Usuario == permiso.Tipo_Usuario)
        .all()
    )
    for usuario in usuarios:
        db.delete(usuario)
    db.commit()
    db.delete(permiso)
    db.commit()
    return "Permiso eliminado correctamente"


@app.delete("/Usuario/{Usuario_ID}", tags=["Usuario"])
async def Eliminar_Usuario(Usuario_ID: int, db: db_dependency):
    usuario = db.query(tablas.Usuarios).filter(tablas.Usuarios.ID == Usuario_ID).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="No se encontro el usuario")
    db.delete(usuario)
    db.commit()
    return "Usuario eliminado correctamente"
