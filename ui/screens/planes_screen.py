import asyncio
import datetime
import flet as ft
import validators

from services import planes_service, producciones_service
from services.api_client import ApiError
from ui.components import (
    aviso,
    boton_degradado,
    encabezado,
    panel,
    tabla_estilizada,
)


def _poner_error(campo, mensaje):
    """TextField usa 'error'; Dropdown usa 'error_text'."""
    if isinstance(campo, ft.Dropdown):
        campo.error_text = mensaje
    else:
        campo.error = mensaje


def _campo_fecha(page: ft.Page, etiqueta: str, valor: str = ""):
    campo = ft.TextField(
        label=etiqueta,
        value=valor or "",
        read_only=True,
        expand=True,
    )

    def elegida(e):
        if e.control.value:
            campo.value = e.control.value.strftime("%Y-%m-%d")
            _poner_error(campo, None)
            page.update()

    def abrir(e):
        picker = ft.DatePicker(
            first_date=datetime.datetime(2000, 1, 1),
            last_date=datetime.datetime(2100, 12, 31),
            on_change=elegida,
        )

        if campo.value:
            try:
                picker.value = datetime.datetime.strptime(
                    campo.value, "%Y-%m-%d"
                )
            except ValueError:
                pass

        page.show_dialog(picker)

    fila = ft.Row(
        controls=[
            campo,
            ft.IconButton(
                icon=ft.Icons.CALENDAR_MONTH,
                tooltip="Elegir fecha",
                on_click=abrir,
            ),
        ]
    )

    return fila, campo


def _campo_hora(page: ft.Page, etiqueta: str, valor: str = ""):
    campo = ft.TextField(
        label=etiqueta,
        value=valor or "",
        read_only=True,
        expand=True,
    )

    def elegida(e):
        if e.control.value:
            campo.value = e.control.value.strftime("%H:%M")
            _poner_error(campo, None)
            page.update()

    def abrir(e):
        picker = ft.TimePicker(on_change=elegida)

        if campo.value:
            try:
                picker.value = datetime.datetime.strptime(
                    campo.value, "%H:%M"
                ).time()
            except ValueError:
                pass

        page.show_dialog(picker)

    fila = ft.Row(
        controls=[
            campo,
            ft.IconButton(
                icon=ft.Icons.ACCESS_TIME,
                tooltip="Elegir hora",
                on_click=abrir,
            ),
        ]
    )

    return fila, campo


def _catalogos():
    """Producciones de la API y localizaciones/personal ya presentes en planes."""
    producciones = producciones_service.todas()
    planes = planes_service.todos()

    localizaciones = {}
    personal = {}

    for p in planes:
        if p.localizacion_id:
            localizaciones[p.localizacion_id] = p.localizacion

        if p.personal_id:
            personal[p.personal_id] = p.personal

    return producciones, localizaciones, personal


def build_planes(page: ft.Page, on_sesion_vencida):
    estado = {"pagina": 1, "items": []}

    titulo = encabezado(
        "Planificación",
        "Planes de",
        "rodaje.",
    )

    nuevo = boton_degradado(
        "NUEVO PLAN",
        lambda e: abrir_formulario(None),
        ft.Icons.ADD,
    )

    # ---------- Filtros ----------
    filtro_produccion = ft.Dropdown(
        label="Producción",
        width=260,
        options=[
            ft.DropdownOption(
                key="0",
                text="Todas las producciones",
            )
        ],
        value="0",
    )

    fila_fecha_filtro, filtro_fecha = _campo_fecha(
        page,
        "Fecha",
    )

    async def limpiar():
        filtro_produccion.value = "0"
        filtro_fecha.value = ""
        await cargar(1)

    filtros = panel(
        ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                    controls=[
                        filtro_produccion,
                        ft.Container(
                            width=260,
                            content=fila_fecha_filtro,
                        ),
                    ],
                ),
                ft.Row(
                    controls=[
                        ft.Button(
                            content="Filtrar",
                            icon=ft.Icons.FILTER_ALT_OUTLINED,
                            on_click=lambda e: cargar(1),
                        ),
                        ft.TextButton(
                            "Limpiar filtros",
                            on_click=lambda e: limpiar(),
                        ),
                    ]
                ),
            ],
        )
    )

    def filtros_actuales() -> dict:
        produccion = (
            filtro_produccion.value
            if filtro_produccion.value != "0"
            else ""
        )

        return {
            "ID_produccion": produccion,
            "Fecha": filtro_fecha.value or "",
        }

    cargando = ft.ProgressRing(
        visible=False,
        width=22,
        height=22,
    )

    mensaje_error = ft.Text(color=ft.Colors.ERROR)

    boton_reintentar = ft.TextButton(
        "Reintentar",
        on_click=lambda e: cargar(estado["pagina"]),
    )

    fila_error = ft.Row(
        controls=[
            mensaje_error,
            boton_reintentar,
        ],
        visible=False,
    )

    vacio = ft.Text(
        "No hay planes de rodaje para mostrar.",
        visible=False,
    )

    # ---------- Columnas de la tabla ----------
    columnas = [
        "Producción",
        "Localización",
        "Fecha",
        "Horario",
        "Personal",
        "Eficiencia",
        "Requerimientos",
        "Plan de contingencia",
        "Acciones",
    ]

    # ---------- Ordenamiento ----------
    claves = {
        "Producción": lambda p: (p.produccion or "").lower(),
        "Localización": lambda p: (p.localizacion or "").lower(),
        "Fecha": lambda p: p.fecha or "",
        "Horario": lambda p: p.hora_inicio or "",
        "Personal": lambda p: (p.personal or "").lower(),
    }

    def pintar_filas():
        items = list(estado["items"])

        indice = tabla.sort_column_index

        if indice is not None:
            clave = claves.get(columnas[indice])

            if clave:
                items.sort(
                    key=clave,
                    reverse=not tabla.sort_ascending,
                )

        tabla.rows = [fila(p) for p in items]

    def ordenar(e):
        tabla.sort_column_index = e.column_index
        tabla.sort_ascending = e.ascending

        pintar_filas()
        page.update()

    tabla = tabla_estilizada(
        [
            ft.DataColumn(
                label=ft.Text(c),
                on_sort=ordenar if c in claves else None,
            )
            for c in columnas
        ]
    )

    anterior = ft.IconButton(
        icon=ft.Icons.CHEVRON_LEFT,
        on_click=lambda e: cargar(estado["pagina"] - 1),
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

    # ---------- Formulario ----------
    async def abrir_formulario(plan):
        try:
            producciones, localizaciones, personal_cat = (
                await asyncio.to_thread(_catalogos)
            )

        except ApiError as ex:
            if ex.status == 401:
                await on_sesion_vencida()
                return

            aviso(page, ex.message)
            return

        editando = plan is not None

        if editando:
            if plan.localizacion_id:
                localizaciones.setdefault(
                    plan.localizacion_id,
                    plan.localizacion,
                )

            if plan.personal_id:
                personal_cat.setdefault(
                    plan.personal_id,
                    plan.personal,
                )

        produccion = ft.Dropdown(
            label="Producción",
            options=[
                ft.DropdownOption(
                    key=str(p.id),
                    text=p.titulo,
                )
                for p in producciones
            ],
            value=(
                str(plan.produccion_id)
                if editando and plan.produccion_id
                else None
            ),
        )

        localizacion = ft.Dropdown(
            label="Localización",
            options=[
                ft.DropdownOption(
                    key=str(k),
                    text=v,
                )
                for k, v in localizaciones.items()
            ],
            value=(
                str(plan.localizacion_id)
                if editando and plan.localizacion_id
                else None
            ),
        )

        personal = ft.Dropdown(
            label="Personal (opcional)",
            options=[
                ft.DropdownOption(
                    key="0",
                    text="Sin asignar",
                )
            ] + [
                ft.DropdownOption(
                    key=str(k),
                    text=v,
                )
                for k, v in personal_cat.items()
            ],
            value=(
                str(plan.personal_id)
                if editando and plan.personal_id
                else "0"
            ),
        )

        fila_fecha, fecha = _campo_fecha(
            page,
            "Fecha",
            plan.fecha if editando else "",
        )

        fila_ini, h_ini = _campo_hora(
            page,
            "Hora de inicio",
            plan.hora_inicio if editando else "",
        )

        fila_fin, h_fin = _campo_hora(
            page,
            "Hora de fin",
            plan.hora_fin if editando else "",
        )

        eficiencia = ft.TextField(
            label="Eficiencia",
            value=plan.eficiencia if editando else "",
        )

        requerimientos = ft.TextField(
            label="Requerimientos",
            multiline=True,
            min_lines=2,
            max_lines=4,
            value=plan.requerimientos if editando else "",
        )

        contingencia = ft.TextField(
            label="Plan de contingencia",
            multiline=True,
            min_lines=2,
            max_lines=4,
            value=plan.plan_contingencia if editando else "",
        )

        mensaje = ft.Text(
            color=ft.Colors.ERROR,
            size=12,
        )

        aviso_catalogo = ft.Text(
            "Aún no hay localizaciones disponibles: la API solo ofrece "
            "las que ya están en planes de rodaje existentes.",
            size=12,
            color=ft.Colors.ERROR,
            visible=len(localizaciones) == 0,
        )

        campos_api = {
            "ID_produccion": produccion,
            "ID_localizacion": localizacion,
            "ID_personal": personal,
            "Fecha": fecha,
            "Hora_inicio": h_ini,
            "Hora_fin": h_fin,
            "Eficiencia": eficiencia,
            "Requerimientos": requerimientos,
            "Plan_contingencia": contingencia,
        }

        def validar() -> bool:
            for campo in campos_api.values():
                _poner_error(campo, None)

            mensaje.value = ""

            error_fin = validators.obligatorio(
                h_fin.value,
                "La hora de fin",
            )

            if (
                not error_fin
                and h_ini.value
                and h_fin.value <= h_ini.value
            ):
                error_fin = (
                    "La hora de fin debe ser posterior a la de inicio."
                )

            reglas = [
                (
                    produccion,
                    validators.obligatorio(
                        produccion.value,
                        "La producción",
                    ),
                ),
                (
                    localizacion,
                    validators.obligatorio(
                        localizacion.value,
                        "La localización",
                    ),
                ),
                (
                    fecha,
                    validators.obligatorio(
                        fecha.value,
                        "La fecha",
                    ),
                ),
                (
                    h_ini,
                    validators.obligatorio(
                        h_ini.value,
                        "La hora de inicio",
                    ),
                ),
                (h_fin, error_fin),
                (
                    eficiencia,
                    validators.texto(
                        eficiencia.value,
                        "La eficiencia",
                        maximo=50,
                    ),
                ),
                (
                    requerimientos,
                    validators.texto(
                        requerimientos.value,
                        "Los requerimientos",
                        maximo=1000,
                    ),
                ),
                (
                    contingencia,
                    validators.texto(
                        contingencia.value,
                        "El plan de contingencia",
                        maximo=1000,
                    ),
                ),
            ]

            hay_error = False

            for campo, texto in reglas:
                if texto:
                    _poner_error(campo, texto)
                    hay_error = True

            page.update()
            return not hay_error

        async def enviar(e):
            page.pop_dialog()

            datos = {
                "ID_produccion": int(produccion.value),
                "ID_localizacion": int(localizacion.value),
                "ID_personal": (
                    int(personal.value)
                    if personal.value not in (None, "", "0")
                    else None
                ),
                "Fecha": fecha.value,
                "Hora_inicio": h_ini.value,
                "Hora_fin": h_fin.value,
                "Eficiencia": eficiencia.value.strip() or None,
                "Requerimientos": requerimientos.value.strip() or None,
                "Plan_contingencia": contingencia.value.strip() or None,
            }

            try:
                if editando:
                    await asyncio.to_thread(
                        planes_service.actualizar,
                        plan.id,
                        datos,
                    )
                else:
                    await asyncio.to_thread(
                        planes_service.crear,
                        datos,
                    )

            except ApiError as ex:
                if ex.status == 401:
                    page.pop_dialog()
                    await on_sesion_vencida()
                    return

                if ex.status == 422 and ex.errors:
                    for clave, mensajes in ex.errors.items():
                        if clave in campos_api:
                            _poner_error(
                                campos_api[clave],
                                mensajes[0],
                            )
                else:
                    mensaje.value = ex.message

                page.update()
                return

            page.pop_dialog()

            aviso(
                page,
                "Plan de rodaje actualizado."
                if editando
                else "Plan de rodaje creado.",
            )

            await cargar(estado["pagina"])

        def guardar(e):
            if not validar():
                return

            page.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Confirmar"),
                    content=ft.Text(
                        "¿Guardar los cambios de este plan de rodaje?"
                        if editando
                        else "¿Crear este plan de rodaje?"
                    ),
                    actions=[
                        ft.TextButton(
                            "Cancelar",
                            on_click=lambda e: page.pop_dialog(),
                        ),
                        ft.TextButton(
                            "Guardar",
                            on_click=enviar,
                        ),
                    ],
                )
            )

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    "Editar plan de rodaje"
                    if editando
                    else "Nuevo plan de rodaje"
                ),
                content=ft.Column(
                    tight=True,
                    width=320,
                    height=420,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=12,
                    controls=[
                        produccion,
                        localizacion,
                        aviso_catalogo,
                        personal,
                        fila_fecha,
                        fila_ini,
                        fila_fin,
                        eficiencia,
                        requerimientos,
                        contingencia,
                        mensaje,
                    ],
                ),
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

    # ---------- Eliminar ----------
    def confirmar_eliminar(p):
        async def eliminar(e):
            page.pop_dialog()

            try:
                await asyncio.to_thread(
                    planes_service.eliminar,
                    p.id,
                )

            except ApiError as ex:
                if ex.status == 401:
                    await on_sesion_vencida()
                    return

                aviso(page, ex.message)
                return

            aviso(
                page,
                "Plan de rodaje eliminado correctamente.",
            )

            await cargar(estado["pagina"])

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Eliminar plan de rodaje"),
                content=ft.Text(
                    f"¿Seguro que quieres eliminar el plan de "
                    f"«{p.produccion}» del {p.fecha}? "
                    "Esta acción no se puede deshacer."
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

    # ---------- Tabla ----------
    def fila(p):
        return ft.DataRow(
            cells=[
                ft.DataCell(
                    ft.Text(
                        p.produccion or "—",
                        weight=ft.FontWeight.W_600,
                    )
                ),
                ft.DataCell(
                    ft.Text(p.localizacion or "—")
                ),
                ft.DataCell(
                    ft.Text(p.fecha or "—")
                ),
                ft.DataCell(
                    ft.Text(
                        f"{p.hora_inicio or '—'} – "
                        f"{p.hora_fin or '—'}"
                    )
                ),
                ft.DataCell(
                    ft.Text(p.personal or "—")
                ),
                ft.DataCell(
                    ft.Text(p.eficiencia or "—")
                ),
                ft.DataCell(
                    ft.Text(
                        p.requerimientos or "—",
                        max_lines=4,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    )
                ),
                ft.DataCell(
                    ft.Text(
                        p.plan_contingencia or "—",
                        max_lines=4,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    )
                ),
                ft.DataCell(
                    ft.Row(
                        spacing=0,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.EDIT_OUTLINED,
                                tooltip="Editar",
                                icon_color=ft.Colors.PRIMARY,
                                on_click=lambda e, p=p: abrir_formulario(p),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                tooltip="Eliminar",
                                on_click=lambda e, p=p: confirmar_eliminar(p),
                            ),
                        ],
                    )
                ),
            ]
        )

    # ---------- Cargar planes ----------
    async def cargar(pagina: int = 1):
        estado["pagina"] = pagina

        cargando.visible = True
        fila_error.visible = False
        page.update()

        try:
            items, meta = await asyncio.to_thread(
                planes_service.listar,
                pagina,
                filtros_actuales(),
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

        estado["items"] = items

        pintar_filas()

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

    # ---------- Inicializar ----------
    async def iniciar():
        try:
            producciones = await asyncio.to_thread(
                producciones_service.todas
            )

        except ApiError as ex:
            if ex.status == 401:
                await on_sesion_vencida()
                return

            aviso(
                page,
                "No se pudieron cargar las producciones del filtro: "
                + ex.message,
            )

        else:
            filtro_produccion.options = (
                [
                    ft.DropdownOption(
                        key="0",
                        text="Todas las producciones",
                    )
                ]
                + [
                    ft.DropdownOption(
                        key=str(p.id),
                        text=p.titulo,
                    )
                    for p in producciones
                ]
            )

            page.update()

        await cargar(1)

    contenido = ft.Column(
        controls=[
            titulo,
            ft.Row(controls=[nuevo]),
            filtros,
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

    return contenido, iniciar
