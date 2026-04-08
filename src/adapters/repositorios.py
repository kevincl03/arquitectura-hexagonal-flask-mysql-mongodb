from src.config.mongo_connection import get_mongo_connection
from src.config.mysql_connection import get_mysql_connection
import re


class ProductoMysql:

  @staticmethod
  def leer_productos():
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute("SELECT * FROM producto AS p ORDER BY p.idproducto")
      datos = cursor.fetchall()
    connection.close()

    return datos

  @staticmethod
  def crear_producto(producto: str, marca: str, precio: float):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        """
        INSERT INTO producto (producto, marca, precio)
        VALUES (%s, %s, %s)
        """,
        (producto, marca, precio),
      )
    connection.commit()
    connection.close()

  @staticmethod
  def actualizar_producto(
    idproducto: int,
    producto: str,
    marca: str,
    precio: float,
  ):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        """
        UPDATE producto
        SET producto = %s, marca = %s, precio = %s
        WHERE idproducto = %s
        """,
        (producto, marca, precio, idproducto),
      )
    connection.commit()
    connection.close()

  @staticmethod
  def eliminar_producto(idproducto: int):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        "DELETE FROM producto WHERE idproducto = %s",
        (idproducto,),
      )
    connection.commit()
    connection.close()

  @staticmethod
  def existe_producto(
    producto: str,
    id_excluir: int | None = None,
  ) -> bool:
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      if id_excluir is None:
        cursor.execute(
          """
          SELECT COUNT(*) AS total
          FROM producto
          WHERE LOWER(TRIM(producto)) = LOWER(TRIM(%s))
          """,
          (producto,),
        )
      else:
        cursor.execute(
          """
          SELECT COUNT(*) AS total
          FROM producto
          WHERE LOWER(TRIM(producto)) = LOWER(TRIM(%s))
            AND idproducto <> %s
          """,
          (producto, id_excluir),
        )

      fila = cursor.fetchone()

    connection.close()
    return bool(fila and fila.get("total", 0) > 0)

  @staticmethod
  def buscar_producto_por_id(idproducto: int):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        "SELECT * FROM producto WHERE idproducto = %s",
        (idproducto,),
      )
      fila = cursor.fetchone()

    connection.close()
    return fila


class ImagenProductoMongo:

  @staticmethod
  def leer_imagenes():
    db = get_mongo_connection()
    imagenes = list(db.producto.aggregate([
      {
        "$project": {
          "_id": 0
        }
      }
    ]))

    return imagenes

  @staticmethod
  def _filtro_producto(producto: str):
    return {
      "producto": {
        "$regex": f"^{re.escape(producto)}$",
        "$options": "i",
      }
    }

  @staticmethod
  def crear_imagen(producto: str, descripcion: str, url: str):
    db = get_mongo_connection()
    db.producto.insert_one({
      "producto": producto,
      "descripcion": descripcion,
      "url": url,
    })

  @staticmethod
  def actualizar_imagen(
    producto_original: str,
    producto_nuevo: str,
    descripcion: str,
    url: str,
  ):
    db = get_mongo_connection()
    db.producto.update_one(
      ImagenProductoMongo._filtro_producto(producto_original),
      {
        "$set": {
          "producto": producto_nuevo,
          "descripcion": descripcion,
          "url": url,
        }
      },
      upsert=True,
    )

  @staticmethod
  def eliminar_imagen(producto: str):
    db = get_mongo_connection()
    db.producto.delete_one(ImagenProductoMongo._filtro_producto(producto))
