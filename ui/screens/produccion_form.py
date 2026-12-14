import datetime
import flet as ft
import asyncio
import validators

from services import producciones_service
from services.api_client import ApiError
from ui.components import aviso


def _poner_error(campo, mensaje):
    """TextField usa 'error'; Dropdown usa 'error_text'."""
    if isinstance(campo, ft.Dropdown):
        campo.error_text = mensaje
    else:
        campo.error = mensaje


def _campo_fecha(page: ft.Page, etiqueta: str, valor: str):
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


def build_form(
    page,
    produccion,
    clientes,
    on_guardado,
    on_cancelar,
    on_sesion_vencida,
):
    p = produccion
    editando = p is not None

    titulo = ft.TextField(
        label="Título",
        value=p.titulo if p else "",
    )

    cliente = ft.Dropdown(
        label="Cliente",
        options=[
            ft.DropdownOption(key=str(c.id), text=c.nombre)
            for c in clientes
        ],
        value=str(p.cliente_id) if p and p.cliente_id else None,
    )

    tipo = ft.TextField(
        label="Tipo",
        value=p.tipo if p else "",
    )

    genero = ft.TextField(
        label="Género",
        value=p.genero if p else "",
    )

    estado = ft.TextField(
        label="Estado",
        value=p.estado if p else "",
    )

    etapa = ft.TextField(
        label="Etapa",
        value=p.etapa if p else "",
    )

    inicial = ft.TextField(
        label="Presupuesto inicial",
        keyboard_type=ft.KeyboardType.NUMBER,
        value=f"{p.presupuesto_inicial:.2f}" if p else "",
    )

    gastado = ft.TextField(
        label="Presupuesto gastado",
        keyboard_type=ft.KeyboardType.NUMBER,
        value=f"{p.presupuesto_gastado:.2f}" if p else "",
    )

    fila_inicio, f_inicio = _campo_fecha(
        page,
        "Fecha de inicio",
        p.fecha_inicio if p else "",
    )

    fila_fin, f_fin = _campo_fecha(
        page,
        "Fecha de fin",
        p.fecha_fin if p else "",
    )

    # Nombre del campo en la API -> control del formulario
    campos_api = {
        "ID_cliente": cliente,
        "Titulo": titulo,
        "Tipo": tipo,
        "Genero": genero,
        "Estado": estado,
        "Etapa": etapa,
        "Presupuesto_inicial": inicial,
        "Presupuesto_gastado": gastado,
        "Fecha_inicio": f_inicio,
        "Fecha_fin": f_fin,
    }

    def validar() -> bool:
        for campo in campos_api.values():
            _poner_error(campo, None)

        reglas = [
            (
                titulo,
                validators.texto(
                    titulo.value, "El título", 3, 255, True
                ),
            ),
            (
                cliente,
                validators.obligatorio(
                    cliente.value, "El cliente"
                ),
            ),
            (
                tipo,
                validators.texto(
                    tipo.value, "El tipo", maximo=50
                ),
            ),
            (
                genero,
                validators.texto(
                    genero.value, "El género", maximo=50
                ),
            ),
            (
                estado,
                validators.texto(
                    estado.value, "El estado", maximo=50
                ),
            ),
            (
                etapa,
                validators.texto(
                    etapa.value, "La etapa", maximo=50
                ),
            ),
            (
                inicial,
                validators.numero(
                    inicial.value, "El presupuesto inicial"
                ),
            ),
            (
                gastado,
                validators.numero(
                    gastado.value, "El presupuesto gastado"
                ),
            ),
        ]

        hay_error = False

        for campo, mensaje in reglas:
            if mensaje:
                _poner_error(campo, mensaje)
                hay_error = True

        # Validar que la fecha de fin no sea anterior a la de inicio.
        if f_inicio.value and f_fin.value:
            try:
                fecha_inicio = datetime.datetime.strptime(
                    f_inicio.value, "%Y-%m-%d"
                ).date()

                fecha_fin = datetime.datetime.strptime(
                    f_fin.value, "%Y-%m-%d"
                ).date()

                if fecha_fin < fecha_inicio:
                    _poner_error(
                        f_fin,
                        "La fecha de fin no puede ser anterior a la de inicio.",
                    )
                    hay_error = True

            except ValueError:
                _poner_error(
                    f_fin,
                    "Selecciona fechas válidas.",
                )
                hay_error = True

        page.update()
        return not hay_error

    async def enviar(e):
        page.pop_dialog()

        datos = {
            "ID_cliente": int(cliente.value),
            "Titulo": titulo.value.strip(),
            "Tipo": tipo.value.strip(),
            "Genero": genero.value.strip(),
            "Estado": estado.value.strip(),
            "Etapa": etapa.value.strip(),
            "Presupuesto_inicial": inicial.value.strip(),
            "Presupuesto_gastado": gastado.value.strip(),
            "Fecha_inicio": f_inicio.value or None,
            "Fecha_fin": f_fin.value or None,
        }

        try:
            if editando:
                await asyncio.to_thread(
                    producciones_service.actualizar,
                    p.id,
                    datos,
                )
            else:
                await asyncio.to_thread(
                    producciones_service.crear,
                    datos,
                )

        except ApiError as ex:
            if ex.status == 401:
                await on_sesion_vencida()
                return

            if ex.status == 422 and ex.errors:
                for clave, mensajes in ex.errors.items():
                    if clave in campos_api:
                        _poner_error(
                            campos_api[clave],
                            mensajes[0],
                        )

                page.update()
                return

            aviso(page, ex.message)
            return

        aviso(
            page,
            "Producción actualizada."
            if editando
            else "Producción creada.",
        )

        await on_guardado()

    def guardar(e):
        if not validar():
            return

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Confirmar"),
                content=ft.Text(
                    "¿Guardar los cambios de esta producción?"
                    if editando
                    else "¿Crear esta producción?"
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

    return ft.Column(
        controls=[
            ft.Text(
                "Editar producción"
                if editando
                else "Nueva producción",
                size=24,
                weight=ft.FontWeight.W_600,
            ),
            titulo,
            cliente,
            tipo,
            genero,
            estado,
            etapa,
            inicial,
            gastado,
            fila_inicio,
            fila_fin,
            ft.Row(
                controls=[
                    ft.OutlinedButton(
                        "Cancelar",
                        on_click=lambda e: on_cancelar(),
                    ),
                    ft.Button(
                        content="Guardar",
                        on_click=guardar,
                    ),
                ]
            ),
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
