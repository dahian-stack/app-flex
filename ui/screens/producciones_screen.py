import asyncio
import flet as ft
from services import producciones_service
from services.api_client import ApiError
from ui.components import aviso


def _dinero(valor: float) -> str:
    return f"${valor:,.0f}"


def build_producciones(page: ft.Page, es_admin: bool, on_sesion_vencida, on_formulario):
    estado = {"pagina": 1}

    titulo = ft.Text("Producciones" if es_admin else "Mis producciones",
                     size=24, weight=ft.FontWeight.W_600)
    nueva = ft.Button(content="Nueva producción", icon=ft.Icons.ADD, visible=es_admin,
                      on_click=lambda e: on_formulario(None))
    buscar = ft.TextField(label="Buscar por título", prefix_icon=ft.Icons.SEARCH,
                          visible=es_admin, on_submit=lambda e: cargar(1))

    cargando = ft.ProgressRing(visible=False, width=22, height=22)
    mensaje_error = ft.Text(color=ft.Colors.ERROR)
    boton_reintentar = ft.TextButton("Reintentar", on_click=lambda e: cargar(estado["pagina"]))
    fila_error = ft.Row(controls=[mensaje_error, boton_reintentar], visible=False)
    vacio = ft.Text("No hay producciones para mostrar.", visible=False)

    columnas = ["Título", "Tipo", "Estado", "Etapa", "Presupuesto"]
    if es_admin:
        columnas.insert(1, "Cliente")
        columnas.append("Acciones")
    tabla = ft.DataTable(columns=[ft.DataColumn(label=ft.Text(c)) for c in columnas], rows=[])

    anterior = ft.IconButton(icon=ft.Icons.CHEVRON_LEFT,
                             on_click=lambda e: cargar(estado["pagina"] - 1))
    siguiente = ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT,
                              on_click=lambda e: cargar(estado["pagina"] + 1))
    texto_pagina = ft.Text("")

    def confirmar_eliminar(p):
        async def eliminar(e):
            page.pop_dialog()
            try:
                await asyncio.to_thread(producciones_service.eliminar, p.id)
            except ApiError as ex:
                if ex.status == 401:
                    await on_sesion_vencida()
                    return
                aviso(page, ex.message)
                return
            aviso(page, "Producción eliminada correctamente.")
            await cargar(estado["pagina"])

        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar producción"),
            content=ft.Text(f"¿Seguro que quieres eliminar «{p.titulo}»? "
                            "Esta acción no se puede deshacer."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                ft.TextButton("Eliminar", on_click=eliminar),
            ],
        ))

    def fila(p):
        excedido = p.presupuesto_gastado > p.presupuesto_inicial
        celdas = [ft.DataCell(ft.Text(p.titulo))]
        if es_admin:
            celdas.append(ft.DataCell(ft.Text(p.cliente)))
        celdas += [
            ft.DataCell(ft.Text(p.tipo)),
            ft.DataCell(ft.Text(p.estado)),
            ft.DataCell(ft.Text(p.etapa)),
            ft.DataCell(ft.Text(
                f"{_dinero(p.presupuesto_gastado)} / {_dinero(p.presupuesto_inicial)}",
                color=ft.Colors.ERROR if excedido else None,
            )),
        ]
        if es_admin:
            celdas.append(ft.DataCell(ft.Row(spacing=0, controls=[
                ft.IconButton(icon=ft.Icons.EDIT_OUTLINED, tooltip="Editar",
                              on_click=lambda e, p=p: on_formulario(p)),
                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="Eliminar",
                              on_click=lambda e, p=p: confirmar_eliminar(p)),
            ])))
        return ft.DataRow(cells=celdas)

    async def cargar(pagina: int = 1):
        estado["pagina"] = pagina
        cargando.visible = True
        fila_error.visible = False
        page.update()
        try:
            items, meta = await asyncio.to_thread(
                producciones_service.listar,
                pagina, buscar.value.strip() if es_admin else "", es_admin)
        except ApiError as ex:
            cargando.visible = False
            if ex.status == 401:
                await on_sesion_vencida()
                return
            mensaje_error.value = ex.message
            fila_error.visible = True
            page.update()
            return

        tabla.rows = [fila(p) for p in items]
        vacio.visible = len(items) == 0
        texto_pagina.value = f"Página {meta['current_page']} de {meta['last_page']} · {meta['total']} en total"
        anterior.disabled = meta["current_page"] <= 1
        siguiente.disabled = meta["current_page"] >= meta["last_page"]
        cargando.visible = False
        page.update()

    contenido = ft.Column(
        controls=[
            titulo,
            nueva,
            buscar,
            ft.Row(controls=[cargando]),
            fila_error,
            ft.Row(controls=[tabla], scroll=ft.ScrollMode.AUTO),
            vacio,
            ft.Row(controls=[anterior, texto_pagina, siguiente]),
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    return contenido, cargar