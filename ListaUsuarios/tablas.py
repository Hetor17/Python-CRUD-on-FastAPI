from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String

from ListaUsuarios.db import Base


class Usuarios(Base):
    __tablename__ = "Usuarios"

    ID = Column(Integer, primary_key=True)
    Nombre = Column(String, index=True)
    ID_Tipo_Usuario = Column(Integer, ForeignKey("Permiso.ID"), index=True)
    Nombre_Tipo = Column(String, index=True)
    Contraseña = Column(String, index=True)


class Permiso(Base):
    __tablename__ = "Permiso"

    ID = Column(Integer, primary_key=True, index=True)
    Tipo_Usuario = Column(String, index=True)
    Post = Column(Boolean, index=True)
    Get = Column(Boolean, index=True)
    Put = Column(Boolean, index=True)
    Patch = Column(Boolean, index=True)
    Delete = Column(Boolean, index=True)
