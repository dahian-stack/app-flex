import asyncio
import flet as ft
import flet_charts as fch
import validators
from services import clientes_service
from services.api_client import ApiError
from ui.components import aviso, boton_degradado, chip, encabezado, panel, tabla_estilizada

COLORES = [ft.Colors.PURPLE_300, ft.Colors.PINK_300, ft.Colors.AMBER_400,
           ft.Colors.TEAL_300, ft.Colors.BLUE_300, ft.Colors.ORANGE_300]


def build_clientes(page: ft.Page, on_sesion_vencida):
    estado = {"pagina": 1}

    titulo = encabezado("Gestión", "Cartera de", "clientes.")
    nuevo = boton_degradado("NUEVO CLIENTE", lambda e: abrir_formulario(None), ft.Icons.ADD)
    buscar = ft.TextField(label="Buscar cliente", prefix_icon=ft.Icons.SEARCH,
                          width=300, on_submit=lambda e: cargar(1))

    cargando = ft.ProgressRing(visible=False, width=22, height=22)
    mensaje_error = ft.Text(color=ft.Colors.ERROR)
    boton_reintentar = ft.TextButton("Reintentar", on_click=lambda e: cargar(estado["pagina"]))
    fila_error = ft.Row(controls=[mensaje_error, boton_reintentar], visible=False)
    vacio = ft.Text("No hay clientes para mostrar.", visible=False)

    tabla = tabla_estilizada([
        ft.DataColumn(label=ft.Text(c))
        for c in ["Nombre", "Tipo", "Contacto", "Producciones", "Acciones"]
    ])
    grafico = ft.Column(spacing=8)
    panel_grafico = panel(grafico)
    panel_grafico.visible = False

    anterior = ft.IconButton(icon=ft.Icons.CHEVRON_LEFT,
                             on_click=lambda e: cargar(estado["pagina"] - 1))
    siguiente = ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT,
                              on_click=lambda e: cargar(estado["pagina"] + 1))
    texto_pagina = ft.Text("", size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    # ---------- Formulario (diálogo) ----------
    def abrir_formulario(cliente):
        editando = cliente is not None
        nombre = ft.TextField(label="Nombre", value=cliente.nombre if cliente else "")
        tipo = ft.TextField(label="Tipo (ej. Particular, Empresa)", value=cliente.tipo if cliente else "")
        contacto = ft.TextField(label="Contacto", value=cliente.contacto if cliente else "")
        mensaje = ft.Text(color=ft.Colors.ERROR, size=12)
        campos_api = {"Nombre": nombre, "Tipo": tipo, "Contacto": contacto}

        def validar() -> bool:
            for campo in campos_api.values():
                campo.error = None
            mensaje.value = ""
            reglas = [
                (nombre, validators.texto(nombre.value, "El nombre", 3, 100, True)),
                (tipo, validators.texto(tipo.value, "El tipo", maximo=50)),
                (contacto, validators.texto(contacto.value, "El contacto", maximo=100)),
            ]
            hay_error = False
            for campo, texto in reglas:
                if texto:
                    campo.error = texto
                    hay_error = True
            page.update()
            return not hay_error

        async def enviar(e):
            page.pop_dialog()  # cierra la confirmación
            datos = {
                "Nombre": nombre.value.strip(),
                "Tipo": tipo.value.strip() or None,
                "Contacto": contacto.value.strip() or None,
            }
            try:
                if editando:
                    await asyncio.to_thread(clientes_service.actualizar, cliente.id, datos)
                else:
                    await asyncio.to_thread(clientes_service.crear, datos)
            except ApiError as ex:
                if ex.status == 401:
                    page.pop_dialog()
                    await on_sesion_vencida()
                    return
                if ex.status == 422 and ex.errors:
                    for clave, mensajes in ex.errors.items():
                        if clave in campos_api:
                            campos_api[clave].error = mensajes[0]
                else:
                    mensaje.value = ex.message
                page.update()
                return
            page.pop_dialog()  # cierra el formulario
            aviso(page, "Cliente actualizado." if editando else "Cliente creado.")
            await cargar(estado["pagina"])

        def guardar(e):
            if not validar():
                return
            page.show_dialog(ft.AlertDialog(
                modal=True,
                title=ft.Text("Confirmar"),
                content=ft.Text("¿Guardar los cambios de este cliente?" if editando
                                else "¿Crear este cliente?"),
                actions=[
                    ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                    ft.TextButton("Guardar", on_click=enviar),
                ],
            ))

        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar cliente" if editando else "Nuevo cliente"),
            content=ft.Column(tight=True, width=300, controls=[nombre, tipo, contacto, mensaje]),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                ft.Button(content="Guardar", on_click=guardar),
            ],
        ))

    # ---------- Eliminar ----------
    def confirmar_eliminar(c):
        async def eliminar(e):
            page.pop_dialog()
            try:
                await asyncio.to_thread(clientes_service.eliminar, c.id)
            except ApiError as ex:
                if ex.status == 401:
                    await on_sesion_vencida()
                    return
                aviso(page, ex.message)
                return
            aviso(page, "Cliente eliminado correctamente.")
            await cargar(estado["pagina"])

        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar cliente"),
            content=ft.Text(f"¿Seguro que quieres eliminar a «{c.nombre}»? "
                            "Esta acción no se puede deshacer."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog()),
                ft.TextButton("Eliminar", on_click=eliminar),
            ],
        ))

    # ---------- Tabla y gráfico ----------
    def fila(c):
        return ft.DataRow(cells=[
            ft.DataCell(ft.Text(c.nombre, weight=ft.FontWeight.W_600)),
            ft.DataCell(chip(c.tipo or "—")),
            ft.DataCell(ft.Text(c.contacto or "—")),
            ft.DataCell(ft.Text(str(c.total_producciones))),
            ft.DataCell(ft.Row(spacing=0, controls=[
                ft.IconButton(icon=ft.Icons.EDIT_OUTLINED, tooltip="Editar",
                              icon_color=ft.Colors.PRIMARY,
                              on_click=lambda e, c=c: abrir_formulario(c)),
                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="Eliminar",
                              on_click=lambda e, c=c: confirmar_eliminar(c)),
            ])),
        ])

    def armar_grafico(clientes):
        con_datos = [c for c in clientes if c.total_producciones > 0]
        if not con_datos:
            return []
        secciones, leyenda = [], []
        for i, c in enumerate(con_datos):
            color = COLORES[i % len(COLORES)]
            secciones.append(fch.PieChartSection(
                value=c.total_producciones, title=str(c.total_producciones), color=color, radius=80,
                title_style=ft.TextStyle(size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            ))
            leyenda.append(ft.Row(spacing=6, controls=[
                ft.Container(width=12, height=12, bgcolor=color, border_radius=6),
                ft.Text(c.nombre, size=12),
            ]))
        return [
            ft.Text("Producciones por cliente (esta página)", size=16, weight=ft.FontWeight.W_600),
            fch.PieChart(sections=secciones, sections_space=2, center_space_radius=25, height=220),
            ft.Row(controls=leyenda, wrap=True, spacing=16),
        ]

    async def cargar(pagina: int = 1):
        estado["pagina"] = pagina
        cargando.visible = True
        fila_error.visible = False
        page.update()
        try:
            items, meta = await asyncio.to_thread(
                clientes_service.listar, pagina, buscar.value.strip())
        except ApiError as ex:
            cargando.visible = False
            if ex.status == 401:
                await on_sesion_vencida()
                return
            mensaje_error.value = ex.message
            fila_error.visible = True
            page.update()
            return

        tabla.rows = [fila(c) for c in items]
        grafico.controls = armar_grafico(items)
        panel_grafico.visible = len(grafico.controls) > 0
        vacio.visible = len(items) == 0
        pagina_actual = meta.get("page", 1)
        total_paginas = meta.get("pages", 1)
        total_items = meta.get("total_items", len(items))
        texto_pagina.value = (
            f"Página {pagina_actual} de {total_paginas} · {total_items} en total"
        )
        anterior.disabled = pagina_actual <= 1
        siguiente.disabled = pagina_actual >= total_paginas
        cargando.visible = False
        page.update()

    contenido = ft.Column(
        controls=[
            titulo,
            ft.Row(controls=[nuevo]),
            panel(ft.Row(wrap=True, controls=[buscar])),
            ft.Row(controls=[cargando]),
            fila_error,
            panel(ft.Row(controls=[tabla], scroll=ft.ScrollMode.AUTO)),
            vacio,
            ft.Row(controls=[anterior, texto_pagina, siguiente]),
            panel_grafico,
        ],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    return contenido, cargar