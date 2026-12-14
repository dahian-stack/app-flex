import asyncio
import flet as ft

from services import clientes_service, producciones_service
from services.api_client import ApiError
from ui.components import (
    aviso,
    boton_degradado,
    chip,
    encabezado,
    panel,
    tabla_estilizada,
)


def _dinero(valor: float) -> str:
    return f"${valor:,.0f}"


def _fecha(valor):
    if not valor:
        return "—"

    try:
        return str(valor)[:10]
    except Exception:
        return "—"


def build_producciones(
    page: ft.Page,
    es_admin: bool,
    on_sesion_vencida,
    on_formulario,
):
    estado = {"pagina": 1, "items": []}

    titulo = encabezado(
        "Proyectos" if es_admin else "Tu espacio",
        "Gestión de" if es_admin else "Mis",
        "producciones.",
    )

    nueva = boton_degradado(
        "NUEVA PRODUCCIÓN",
        lambda e: on_formulario(None),
        ft.Icons.ADD,
    )
    nueva.visible = es_admin

    # ---------- Búsqueda y filtros (solo admin) ----------
    buscar = ft.TextField(
        label="Buscar por título",
        prefix_icon=ft.Icons.SEARCH,
        width=260,
        on_submit=lambda e: cargar(1),
    )

    filtro_cliente = ft.Dropdown(
        label="Cliente",
        width=260,
        options=[
            ft.DropdownOption(
                key="0",
                text="Todos los clientes",
            )
        ],
        value="0",
    )

    filtro_estado = ft.TextField(
        label="Estado",
        width=260,
        on_submit=lambda e: cargar(1),
    )

    async def limpiar():
        buscar.value = ""
        filtro_cliente.value = "0"
        filtro_estado.value = ""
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
                        buscar,
                        filtro_cliente,
                        filtro_estado,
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

    filtros.visible = es_admin

    def filtros_actuales() -> dict:
        cliente = (
            filtro_cliente.value
            if filtro_cliente.value != "0"
            else ""
        )

        return {
            "ID_cliente": cliente,
            "Estado": (filtro_estado.value or "").strip(),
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
        "No hay producciones para mostrar.",
        visible=False,
    )

    # ---------- Columnas ----------
    columnas = [
        "Título",
        "Tipo",
        "Estado",
        "Etapa",
        "Fecha de inicio",
        "Fecha de fin",
        "Presupuesto",
    ]

    if es_admin:
        columnas.insert(1, "Cliente")
        columnas.append("Acciones")

    # ---------- Ordenamiento ----------
    claves = {
        "Título": lambda p: (p.titulo or "").lower(),
        "Cliente": lambda p: (p.cliente or "").lower(),
        "Tipo": lambda p: (p.tipo or "").lower(),
        "Estado": lambda p: (p.estado or "").lower(),
        "Etapa": lambda p: (p.etapa or "").lower(),
        "Fecha de inicio": lambda p: _fecha(p.fecha_inicio),
        "Fecha de fin": lambda p: _fecha(p.fecha_fin),
        "Presupuesto": lambda p: p.presupuesto_gastado,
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

    # ---------- Eliminar producción ----------
    def confirmar_eliminar(p):
        async def eliminar(e):
            page.pop_dialog()

            try:
                await asyncio.to_thread(
                    producciones_service.eliminar,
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
                "Producción eliminada correctamente.",
            )

            await cargar(estado["pagina"])

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Eliminar producción"),
                content=ft.Text(
                    f"¿Seguro que quieres eliminar «{p.titulo}»? "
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

    # ---------- Construcción de filas ----------
    def fila(p):
        excedido = (
            p.presupuesto_gastado > p.presupuesto_inicial
        )

        celdas = [
            ft.DataCell(
                ft.Text(
                    p.titulo,
                    weight=ft.FontWeight.W_600,
                )
            )
        ]

        if es_admin:
            celdas.append(
                ft.DataCell(ft.Text(p.cliente or "—"))
            )

        celdas += [
            ft.DataCell(ft.Text(p.tipo or "—")),
            ft.DataCell(chip(p.estado)),
            ft.DataCell(ft.Text(p.etapa or "—")),
            ft.DataCell(ft.Text(_fecha(p.fecha_inicio))),
            ft.DataCell(ft.Text(_fecha(p.fecha_fin))),
            ft.DataCell(
                ft.Text(
                    f"{_dinero(p.presupuesto_gastado)} / "
                    f"{_dinero(p.presupuesto_inicial)}",
                    color=(
                        ft.Colors.ERROR
                        if excedido
                        else None
                    ),
                )
            ),
        ]

        if es_admin:
            celdas.append(
                ft.DataCell(
                    ft.Row(
                        spacing=0,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.EDIT_OUTLINED,
                                tooltip="Editar",
                                icon_color=ft.Colors.PRIMARY,
                                on_click=lambda e, p=p: on_formulario(p),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                tooltip="Eliminar",
                                on_click=lambda e, p=p: confirmar_eliminar(p),
                            ),
                        ],
                    )
                )
            )

        return ft.DataRow(cells=celdas)

    # ---------- Cargar producciones ----------
    async def cargar(pagina: int = 1):
        estado["pagina"] = pagina

        cargando.visible = True
        fila_error.visible = False
        page.update()

        try:
            items, meta = await asyncio.to_thread(
                producciones_service.listar,
                pagina,
                buscar.value.strip() if es_admin else "",
                es_admin,
                filtros_actuales() if es_admin else None,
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

        texto_pagina.value = (
            f"Página {meta.get('page', 1)} "
            f"de {meta.get('pages', 1)} "
            f"· {meta.get('total_items', 0)} en total"
        )

        pagina_actual = meta.get("page", 1)
        total_paginas = meta.get("pages", 1)

        anterior.disabled = pagina_actual <= 1
        siguiente.disabled = pagina_actual >= total_paginas

        cargando.visible = False
        page.update()

    # ---------- Inicialización ----------
    async def iniciar():
        if es_admin:
            try:
                clientes = await asyncio.to_thread(
                    clientes_service.todos
                )

            except ApiError as ex:
                if ex.status == 401:
                    await on_sesion_vencida()
                    return

                aviso(
                    page,
                    "No se pudieron cargar los clientes del filtro: "
                    + ex.message,
                )

            else:
                filtro_cliente.options = (
                    [
                        ft.DropdownOption(
                            key="0",
                            text="Todos los clientes",
                        )
                    ]
                    + [
                        ft.DropdownOption(
                            key=str(c.id),
                            text=c.nombre,
                        )
                        for c in clientes
                    ]
                )

                page.update()

        await cargar(1)

    contenido = ft.Column(
        controls=[
            titulo,
            ft.Row(controls=[nueva]),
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
