from sqlalchemy import Column, Integer, String, Float
from db import Base

class Almacen(Base): 
    __tablename__ = "Almacen"

    ID = Column(Integer, primary_key=True, index=True)
    Nombre_Producto = Column(String, index=True)
    Categoria_Producto = Column(String, index=True)
    Stock_Almacen = Column(Integer, index=True)

class Sucursales(Base):
    __tablename__ = "Sucursales"

    ID = Column(Integer, primary_key=True, index=True)
    Nombre = Column(String, index=True)
    ID_Agregado = Column(Integer, index=True)

class Almacen_Sucursal(Base):
    __tablename__ = "Almacen_Sucursal"

    ID = Column(Integer, primary_key=True, index=True)
    Nombre_Producto = Column(String, index=True)
    Categoria_Producto = Column(String, index=True)
    Stock_Almacen = Column(Integer, index=True)
    Sucursal = Column(String, index=True)

class Categorias(Base):
    __tablename__ = "Categorias"

    ID = Column(Integer, primary_key=True, index=True)
    Nombre = Column(String, index=True)
    ID_Agregado = Column(Integer, index=True)

class Productos(Base):
    __tablename__ = "Productos"

    ID = Column(Integer, primary_key=True, index=True)
    Nombre = Column(String, index=True)
    Precio_Compra = Column(Float, index=True)
    Precio_Venta = Column(Float, index=True)
    Codigo_Barras = Column(String, index=True)
    Categoria = Column(String, index=True)
    Ubicacion = Column(String, index=True)
    Stock_Almacen = Column(Integer, index=True)
    ID_Agregado = Column(Integer, index=True)

class Ventas(Base):
    __tablename__ = "Ventas"

    ID = Column(Integer, primary_key=True, index=True)
    Producto_Nombre = Column(String, index=True)
    Cantidad_Producto = Column(Integer, index=True)
    Total_Venta = Column(Float, index=True)
    Codigo_Barras = Column(String, index=True)
    Categoria = Column(String, index=True)
    Sucursal = Column(String, index=True)
    Fecha_Venta = Column(String, index=True)