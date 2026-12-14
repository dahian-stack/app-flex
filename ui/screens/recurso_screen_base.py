import asyncio
import flet as ft

from services.api_client import ApiError
from ui.components import (
    aviso,
    boton_degradado,
    chip,
    encabezado,
    panel,
    tabla_estilizada,
)


CONFIGURACIONES = {
    "localizaciones": {
        "titulo": ("Gestión", "Locaciones de", "rodaje."),
        "singular": "localización",
        "plural": "localizaciones",
        "id_key": "ID_localizacion",
        "boton": "NUEVA LOCALIZACIÓN",
        "campos": [
            ("Nombre", "Nombre", "text", True, "Nombre"),
            ("Direccion", "Dirección", "text", True, "Direccion"),
            ("Coordenadas", "Coordenadas", "text", False, "Coordenadas"),
            ("Tipo", "Tipo", "text", False, "Tipo"),
            ("Propietario", "Propietario", "text", False, "Propietario"),
            ("Caracteristicas", "Características", "multiline", False, "Caracteristicas"),
            ("Permisos", "Permisos", "multiline", False, "Permisos"),
            ("Estado", "Estado", "text", False, "Estado"),
            ("Costo", "Costo", "number", False, "Costo"),
            ("Limitaciones", "Limitaciones", "multiline", False, "Limitaciones"),
            ("Facilidades", "Facilidades", "multiline", False, "Facilidades"),
            ("Accesibilidad", "Accesibilidad", "multiline", False, "Accesibilidad"),
        ],

        "columnas": [
            ("Nombre", "Nombre"),
            ("Dirección", "Direccion"),
            ("Coordenadas", "Coordenadas"),
            ("Tipo", "Tipo"),
            ("Propietario", "Propietario"),
            ("Características", "Caracteristicas"),
            ("Permisos", "Permisos"),
            ("Estado", "Estado"),
            ("Costo", "Costo"),
            ("Limitaciones", "Limitaciones"),
            ("Facilidades", "Facilidades"),
            ("Accesibilidad", "Accesibilidad"),
        ],

    },
    "personal": {
        "titulo": ("Gestión", "Talento de", "producción."),
        "singular": "integrante del personal",
        "plural": "personal",
        "id_key": "ID_personal",
        "boton": "NUEVO INTEGRANTE",
        "campos": [
            ("Nombres", "Nombres", "text", True, "Nombres"),
            ("Apellidos", "Apellidos", "text", True, "Apellidos"),
            ("Especialidad", "Especialidad", "text", False, "Especialidad"),
            ("Experiencia", "Experiencia", "multiline", False, "Experiencia"),
            ("Portafolio", "Portafolio", "multiline", False, "Portafolio"),
            ("Disponibilidad", "Disponibilidad", "text", False, "Disponibilidad"),
            ("Tarifa", "Tarifa", "number", False, "Tarifa"),
            ("Contacto", "Contacto", "text", False, "Contacto"),
        ],
        "columnas": [
            ("Nombres", "Nombres"),
            ("Apellidos", "Apellidos"),
            ("Especialidad", "Especialidad"),
            ("Experiencia", "Experiencia"),
            ("Portafolio", "Portafolio"),
            ("Disponibilidad", "Disponibilidad"),
            ("Tarifa", "Tarifa"),
            ("Contacto", "Contacto")
        ],
    },
    "escenas": {
        "titulo": ("Gestión", "Escenas de", "producción."),
        "singular": "escena",
        "plural": "escenas",
        "id_key": "id",
        "boton": "NUEVA ESCENA",
        "campos": [
            ("ID_produccion", "ID de producción", "integer", True, "produccion.id"),
            ("Descripcion", "Descripción", "multiline", True, "descripcion"),
            ("Tiempo_estimado", "Tiempo estimado", "number", False, "tiempo_estimado"),
            ("Complejidad", "Complejidad", "text", False, "complejidad"),
            ("Necesidades_especiales", "Necesidades especiales", "multiline", False, "necesidades_especiales"),
            ("Estado", "Estado", "text", True, "estado"),
        ],
        "columnas": [
            ("Producción", "produccion.titulo"),
            ("Descripción", "descripcion"),
            ("Necesidades especiales", "Necesidades especiales"),
            ("Complejidad", "complejidad"),
            ("Estado", "estado"),
        ],
    },
    "equipos-tecnicos": {
        "titulo": ("Gestión", "Equipos", "técnicos."),
        "singular": "equipo técnico",
        "plural": "equipos técnicos",
        "id_key": "ID_equipo",
        "boton": "NUEVO EQUIPO",
        "campos": [
            ("Categoria", "Categoría", "text", True, "Categoria"),
            ("Modelo", "Modelo", "text", False, "Modelo"),
            ("Caracteristicas", "Características", "multiline", False, "Caracteristicas"),
            ("Fecha_adquisicion", "Fecha de adquisición (AAAA-MM-DD)", "date", False, "Fecha_adquisicion"),
            ("Valor", "Valor", "number", False, "Valor"),
            ("Estado", "Estado", "text", False, "Estado"),
            ("Disponibilidad", "Disponibilidad", "text", False, "Disponibilidad"),
            ("Seguro", "Seguro", "text", False, "Seguro"),
            ("Proximo_mantenimiento", "Próximo mantenimiento (AAAA-MM-DD)", "date", False, "Proximo_mantenimiento"),
            ("Estado_mantenimiento", "Estado de mantenimiento", "text", False, "Estado_mantenimiento"),
        ],
        "columnas": [
            ("Categoría", "Categoria"),
            ("Modelo", "Modelo"),
            ("Caracteristicas", "Caracteristicas"),
            ("Valor", "Valor"),
            ("Estado", "Estado"),
            ("Disponibilidad", "Disponibilidad"),
            ("Seguro", "Seguro"),
            ("Proximo mantenimiento", "Proximo mantenimiento"),
            ("Estado mantenimiento", "Estado mantenimiento")
        ],
    },
}


def _valor(item: dict, ruta: str):
    actual = item

    for parte in ruta.split("."):
        if not isinstance(actual, dict):
            return ""
        actual = actual.get(parte)

    return actual if actual is not None else ""


def build_recurso(page: ft.Page, recurso: str, recursos_service, on_sesion_vencida):
    config = CONFIGURACIONES[recurso]
    estado = {"pagina": 1}

    titulo = encabezado(*config["titulo"])

    buscar = ft.TextField(
        label=f"Buscar {config['plural']}",
        prefix_icon=ft.Icons.SEARCH,
        width=320,
        on_submit=lambda e: cargar(1),
    )

    cargando = ft.ProgressRing(
        visible=False,
        width=22,
        height=22,
    )

    mensaje_error = ft.Text(
        color=ft.Colors.ERROR,
        size=12,
    )

    fila_error = ft.Row(
        controls=[
            mensaje_error,
            ft.TextButton(
                "Reintentar",
                on_click=lambda e: cargar(estado["pagina"]),
            ),
        ],
        visible=False,
    )

    vacio = ft.Text(
        f"No hay {config['plural']} para mostrar.",
        visible=False,
    )

    tabla = tabla_estilizada(
        [
            ft.DataColumn(label=ft.Text(nombre))
            for nombre, _ in config["columnas"]
        ]
        + [ft.DataColumn(label=ft.Text("Acciones"))]
    )

    anterior = ft.IconButton(
        icon=ft.Icons.CHEVRON_LEFT,
        on_click=lambda e: cargar(max(1, estado["pagina"] - 1)),
    )

    siguiente = ft.IconButton(
        icon=ft.Icons.CHEVRON_RIGHT,
        on_click=lambda e: cargar(estado["pagina"] + 1),
    )

    texto_pagina = ft.Text(
        "",
        size=12,
        color=ft.Colors.ON_SURFACE_VARIANT,
    )

    def identificador(item):
        return item.get(config["id_key"])

    def abrir_formulario(item=None):
        editando = item is not None
        controles = {}

        mensaje = ft.Text(
            color=ft.Colors.ERROR,
            size=12,
        )

        for clave, etiqueta, tipo, requerido, ruta_lectura in config["campos"]:
            valor = _valor(item, ruta_lectura) if editando else ""

            if tipo in ("integer", "number"):
                control = ft.TextField(
                    label=etiqueta,
                    value=str(valor) if valor != "" else "",
                    keyboard_type=ft.KeyboardType.NUMBER,
                )
            elif tipo == "multiline":
                control = ft.TextField(
                    label=etiqueta,
                    value=str(valor) if valor != "" else "",
                    multiline=True,
                    min_lines=2,
                    max_lines=4,
                )
            else:
                control = ft.TextField(
                    label=etiqueta,
                    value=str(valor) if valor != "" else "",
                )

            controles[clave] = control

        async def guardar(e):
            mensaje.value = ""
            datos = {}
            valido = True

            for clave, etiqueta, tipo, requerido, _ in config["campos"]:
                control = controles[clave]
                texto = (control.value or "").strip()
                control.error = None

                if requerido and not texto:
                    control.error = "Este campo es obligatorio."
                    valido = False
                    continue

                if not texto:
                    datos[clave] = None
                    continue

                try:
                    if tipo == "integer":
                        datos[clave] = int(texto)
                    elif tipo == "number":
                        datos[clave] = float(texto.replace(",", "."))
                    else:
                        datos[clave] = texto

                except ValueError:
                    control.error = "Ingresa un número válido."
                    valido = False

            if not valido:
                page.update()
                return

            try:
                if editando:
                    await asyncio.to_thread(
                        recursos_service.actualizar,
                        identificador(item),
                        datos,
                    )
                else:
                    await asyncio.to_thread(
                        recursos_service.crear,
                        datos,
                    )

            except ApiError as ex:
                if ex.status == 401:
                    page.pop_dialog()
                    await on_sesion_vencida()
                    return

                if ex.status == 422 and ex.errors:
                    for clave, errores in ex.errors.items():
                        if clave in controles:
                            controles[clave].error = errores[0]

                    mensaje.value = "Revisa los campos señalados."
                else:
                    mensaje.value = ex.message

                page.update()
                return

            except (ValueError, KeyError) as ex:
                mensaje.value = str(ex)
                page.update()
                return

            page.pop_dialog()

            aviso(
                page,
                f"{config['singular'].capitalize()} "
                f"{'actualizada' if editando else 'creada'} correctamente.",
            )

            await cargar(estado["pagina"])

        contenido_form = ft.Column(
            controls=[
                *controles.values(),
                mensaje,
            ],
            spacing=10,
            tight=True,
            width=440,
            scroll=ft.ScrollMode.AUTO,
            height=480,
        )

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    f"{'Editar' if editando else 'Nuevo'} {config['singular']}"
                ),
                content=contenido_form,
                actions=[
                    ft.TextButton(
                        "Cancelar",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.Button(
                        content="Guardar",
                        on_click=guardar,
                    ),
                ],
            )
        )

    def confirmar_eliminar(item):
        nombre = " · ".join(
            str(_valor(item, ruta))
            for _, ruta in config["columnas"][:2]
        )

        async def eliminar(e):
            page.pop_dialog()

            try:
                await asyncio.to_thread(
                    recursos_service.eliminar,
                    identificador(item),
                )

            except ApiError as ex:
                if ex.status == 401:
                    await on_sesion_vencida()
                    return

                aviso(page, ex.message)
                return

            aviso(
                page,
                f"{config['singular'].capitalize()} eliminado correctamente.",
            )

            await cargar(estado["pagina"])

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(f"Eliminar {config['singular']}"),
                content=ft.Text(
                    f"¿Seguro que deseas eliminar este registro? {nombre}"
                ),
                actions=[
                    ft.TextButton(
                        "Cancelar",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.TextButton(
                        "Eliminar",
                        on_click=eliminar,
                    ),
                ],
            )
        )

    def fila(item):
        celdas = []

        for indice, (_, ruta) in enumerate(config["columnas"]):
            valor = _valor(item, ruta)

            if indice == len(config["columnas"]) - 1:
                celdas.append(
                    ft.DataCell(chip(str(valor or "—")))
                )
            else:
                celdas.append(
                    ft.DataCell(
                        ft.Text(
                            str(valor or "—"),
                            max_lines=2,
                        )
                    )
                )

        celdas.append(
            ft.DataCell(
                ft.Row(
                    spacing=0,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.EDIT_OUTLINED,
                            tooltip="Editar",
                            icon_color=ft.Colors.PRIMARY,
                            on_click=lambda e, registro=item: abrir_formulario(registro),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            tooltip="Eliminar",
                            on_click=lambda e, registro=item: confirmar_eliminar(registro),
                        ),
                    ],
                )
            )
        )

        return ft.DataRow(cells=celdas)

    async def cargar(pagina: int = 1):
        estado["pagina"] = pagina
        cargando.visible = True
        fila_error.visible = False
        page.update()

        try:
            # Cada servicio ya conoce su recurso.
            # Por eso solo recibe página y término de búsqueda.
            items, meta = await asyncio.to_thread(
                recursos_service.listar,
                pagina,
                buscar.value.strip(),
            )

        except ApiError as ex:
            cargando.visible = False

            if ex.status == 401:
                await on_sesion_vencida()
                return

            mensaje_error.value = ex.message
            fila_error.visible = True
            page.update()
            return

        tabla.rows = [fila(item) for item in items]
        vacio.visible = len(items) == 0

        pagina_actual = meta.get("page", 1)
        total_paginas = meta.get("pages", 1)
        total_items = meta.get("total_items", len(items))

        texto_pagina.value = (
            f"Página {pagina_actual} de {total_paginas} "
            f"· {total_items} en total"
        )

        anterior.disabled = pagina_actual <= 1
        siguiente.disabled = pagina_actual >= total_paginas

        cargando.visible = False
        page.update()

    nuevo = boton_degradado(
        config["boton"],
        lambda e: abrir_formulario(None),
        ft.Icons.ADD,
    )

    contenido = ft.Column(
        controls=[
            titulo,
            ft.Row(controls=[nuevo]),
            panel(ft.Row(wrap=True, controls=[buscar])),
            ft.Row(controls=[cargando]),
            fila_error,
            panel(
                ft.Row(
                    controls=[tabla],
                    scroll=ft.ScrollMode.AUTO,
                )
            ),
            vacio,
            ft.Row(
                controls=[
                    anterior,
                    texto_pagina,
                    siguiente,
                ]
            ),
        ],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    return contenido, cargar
