from src.domain.puertos import RepositorioImagenProducto, RepositorioProducto
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse
import unicodedata
import re


class ValidacionProductoError(ValueError):
  pass


class ProductoDuplicadoError(ValidacionProductoError):
  pass


class ProductoNoEncontradoError(ValidacionProductoError):
  pass


def listar_productos(repositorio: RepositorioProducto):
  return repositorio.leer_productos()


def listar_imagenes(repositorio: RepositorioImagenProducto):
  return repositorio.leer_imagenes()


def _validar_texto(
  valor: str,
  campo: str,
  minimo: int,
  maximo: int,
  patron: str,
):
  texto = (valor or "").strip()

  if not texto:
    raise ValidacionProductoError(f"El campo '{campo}' es obligatorio.")

  if len(texto) < minimo:
    raise ValidacionProductoError(
      f"El campo '{campo}' debe tener al menos {minimo} caracteres."
    )

  if len(texto) > maximo:
    raise ValidacionProductoError(
      f"El campo '{campo}' no debe superar {maximo} caracteres."
    )

  if not re.fullmatch(patron, texto):
    raise ValidacionProductoError(
      f"El campo '{campo}' contiene caracteres no permitidos."
    )

  return texto


def _validar_precio(valor: str | float):
  texto = str(valor).strip()
  if not texto:
    raise ValidacionProductoError("El campo 'precio' es obligatorio.")

  try:
    precio = Decimal(texto)
  except (InvalidOperation, ValueError):
    raise ValidacionProductoError(
      "El campo 'precio' debe ser numerico."
    )

  if precio <= 0:
    raise ValidacionProductoError(
      "El campo 'precio' debe ser mayor que cero."
    )

  return float(precio)


def _validar_url(valor: str):
  url = (valor or "").strip()
  if not url:
    raise ValidacionProductoError(
      "El campo 'url' de la imagen es obligatorio."
    )

  if len(url) > 500:
    raise ValidacionProductoError(
      "El campo 'url' no debe superar 500 caracteres."
    )

  resultado = urlparse(url)
  if resultado.scheme not in {"http", "https"} or not resultado.netloc:
    raise ValidacionProductoError(
      "La URL de imagen debe iniciar con http:// o https:// y ser valida."
    )

  return url


def _validar_datos_producto(
  producto: str,
  marca: str,
  precio: str | float,
  descripcion: str,
  url: str,
):
  producto_limpio = _validar_texto(
    producto,
    "producto",
    2,
    120,
    r"[A-Za-z0-9\s\-.,()áéíóúÁÉÍÓÚñÑ]+",
  )
  marca_limpia = _validar_texto(
    marca,
    "marca",
    2,
    80,
    r"[A-Za-z0-9\s\-.,()áéíóúÁÉÍÓÚñÑ]+",
  )
  descripcion_limpia = _validar_texto(
    descripcion,
    "descripcion",
    5,
    500,
    r"[A-Za-z0-9\s\-.,()/:;!?'\"áéíóúÁÉÍÓÚñÑ]+",
  )

  return {
    "producto": producto_limpio,
    "marca": marca_limpia,
    "precio": _validar_precio(precio),
    "descripcion": descripcion_limpia,
    "url": _validar_url(url),
  }


def _normalizar_texto(valor: str):
  if not valor:
    return ""

  texto = unicodedata.normalize("NFD", valor.strip().lower())
  return "".join(
    caracter
    for caracter in texto
    if unicodedata.category(caracter) != "Mn"
  )


def obtener_catalogo_productos(
  repositorio_producto: RepositorioProducto,
  repositorio_imagen: RepositorioImagenProducto,
):
  productos = listar_productos(repositorio_producto)
  imagenes = listar_imagenes(repositorio_imagen)

  imagenes_por_producto = {
    _normalizar_texto(imagen.get("producto", "")): imagen
    for imagen in imagenes
  }

  catalogo = []
  for producto in productos:
    metadatos = imagenes_por_producto.get(
      _normalizar_texto(producto.get("producto", "")),
      {},
    )

    catalogo.append({
      "idproducto": producto.get("idproducto"),
      "producto": producto.get("producto", ""),
      "marca": producto.get("marca", ""),
      "precio": producto.get("precio", ""),
      "descripcion": metadatos.get("descripcion", ""),
      "url": metadatos.get("url", ""),
    })

  return catalogo


def crear_producto(
  repositorio_producto: RepositorioProducto,
  repositorio_imagen: RepositorioImagenProducto,
  producto: str,
  marca: str,
  precio: str | float,
  descripcion: str,
  url: str,
):
  datos = _validar_datos_producto(
    producto,
    marca,
    precio,
    descripcion,
    url,
  )

  if repositorio_producto.existe_producto(datos["producto"]):
    raise ProductoDuplicadoError(
      "Ya existe un producto con ese nombre."
    )

  repositorio_producto.crear_producto(
    datos["producto"],
    datos["marca"],
    datos["precio"],
  )
  repositorio_imagen.crear_imagen(
    datos["producto"],
    datos["descripcion"],
    datos["url"],
  )


def actualizar_producto(
  repositorio_producto: RepositorioProducto,
  repositorio_imagen: RepositorioImagenProducto,
  idproducto: int,
  producto_nuevo: str,
  marca: str,
  precio: str | float,
  descripcion: str,
  url: str,
):
  existente = repositorio_producto.buscar_producto_por_id(idproducto)
  if not existente:
    raise ProductoNoEncontradoError(
      "El producto a actualizar no existe."
    )

  datos = _validar_datos_producto(
    producto_nuevo,
    marca,
    precio,
    descripcion,
    url,
  )

  if repositorio_producto.existe_producto(
    datos["producto"],
    id_excluir=idproducto,
  ):
    raise ProductoDuplicadoError(
      "Ya existe un producto con ese nombre."
    )

  repositorio_producto.actualizar_producto(
    idproducto,
    datos["producto"],
    datos["marca"],
    datos["precio"],
  )

  repositorio_imagen.actualizar_imagen(
    existente.get("producto", ""),
    datos["producto"],
    datos["descripcion"],
    datos["url"],
  )


def eliminar_producto(
  repositorio_producto: RepositorioProducto,
  repositorio_imagen: RepositorioImagenProducto,
  idproducto: int,
):
  existente = repositorio_producto.buscar_producto_por_id(idproducto)
  if not existente:
    raise ProductoNoEncontradoError(
      "El producto a eliminar no existe."
    )

  repositorio_producto.eliminar_producto(idproducto)
  repositorio_imagen.eliminar_imagen(existente.get("producto", ""))
