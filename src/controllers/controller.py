from flask import Blueprint, redirect, render_template, request, url_for

from src.application.casos_uso import (
  ValidacionProductoError,
  actualizar_producto,
  crear_producto,
  eliminar_producto,
  listar_imagenes,
  obtener_catalogo_productos,
)
from src.domain.puertos import RepositorioImagenProducto, RepositorioProducto


def _datos_formulario(form_data):
  return {
    "producto": form_data.get("producto", "").strip(),
    "marca": form_data.get("marca", "").strip(),
    "precio": form_data.get("precio", "").strip(),
    "descripcion": form_data.get("descripcion", "").strip(),
    "url": form_data.get("url", "").strip(),
  }


def crear_blueprint_productos(
  repositorio_producto: RepositorioProducto,
  repositorio_imagen: RepositorioImagenProducto,
):
  productos_c = Blueprint(
    'productos_c', __name__, template_folder='../templates'
  )

  @productos_c.route("/productos")
  def obtener_productos():
    data = obtener_catalogo_productos(
      repositorio_producto,
      repositorio_imagen,
    )
    return render_template("productos.html", data=data)

  @productos_c.route("/productos/nuevo")
  def formulario_crear_producto():
    return render_template(
      "producto_form.html",
      titulo="Crear producto",
      accion=url_for("productos_c.guardar_producto"),
      producto={
        "producto": "",
        "marca": "",
        "precio": "",
        "descripcion": "",
        "url": "",
      },
      producto_original="",
    )

  @productos_c.route("/productos/nuevo", methods=["POST"])
  def guardar_producto():
    datos = _datos_formulario(request.form)

    try:
      crear_producto(
        repositorio_producto,
        repositorio_imagen,
        datos["producto"],
        datos["marca"],
        datos["precio"],
        datos["descripcion"],
        datos["url"],
      )
    except ValidacionProductoError as error:
      return render_template(
        "producto_form.html",
        titulo="Crear producto",
        accion=url_for("productos_c.guardar_producto"),
        producto=datos,
        producto_original="",
        error=str(error),
      ), 400

    return redirect(url_for("productos_c.obtener_productos"))

  @productos_c.route("/productos/<int:idproducto>/editar")
  def formulario_editar_producto(idproducto: int):
    data = obtener_catalogo_productos(
      repositorio_producto,
      repositorio_imagen,
    )

    producto = next(
      (item for item in data if item.get("idproducto") == idproducto),
      None,
    )

    if not producto:
      return redirect(url_for("productos_c.obtener_productos"))

    return render_template(
      "producto_form.html",
      titulo="Editar producto",
      accion=url_for(
        "productos_c.actualizar_producto_ruta",
        idproducto=idproducto,
      ),
      producto=producto,
      producto_original=producto.get("producto", ""),
    )

  @productos_c.route("/productos/<int:idproducto>/editar", methods=["POST"])
  def actualizar_producto_ruta(idproducto: int):
    datos = _datos_formulario(request.form)

    try:
      actualizar_producto(
        repositorio_producto,
        repositorio_imagen,
        idproducto,
        datos["producto"],
        datos["marca"],
        datos["precio"],
        datos["descripcion"],
        datos["url"],
      )
    except ValidacionProductoError as error:
      return render_template(
        "producto_form.html",
        titulo="Editar producto",
        accion=url_for(
          "productos_c.actualizar_producto_ruta",
          idproducto=idproducto,
        ),
        producto=datos,
        producto_original=datos.get("producto", ""),
        error=str(error),
      ), 400

    return redirect(url_for("productos_c.obtener_productos"))

  @productos_c.route("/productos/<int:idproducto>/eliminar", methods=["POST"])
  def eliminar_producto_ruta(idproducto: int):
    try:
      eliminar_producto(
        repositorio_producto,
        repositorio_imagen,
        idproducto,
      )
    except ValidacionProductoError:
      pass

    return redirect(url_for("productos_c.obtener_productos"))

  @productos_c.route("/imagenes_productos")
  def obtener_imagenes():
    data2 = listar_imagenes(repositorio_imagen)
    return render_template("imagenes_productos.html", data2=data2)

  return productos_c






