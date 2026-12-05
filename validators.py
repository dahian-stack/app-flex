import re

_PERMITIDOS = re.compile(r"^[\w\s.,;:\-()¿?¡!'\"/&#%$@+]*$")
_NUMERO = re.compile(r"^\d+(\.\d{1,2})?$")


def obligatorio(valor, nombre):
    if valor is None or not str(valor).strip():
        return f"{nombre} es obligatorio."
    return None


def texto(valor, nombre, minimo=0, maximo=255, requerido=False):
    valor = (valor or "").strip()
    if not valor:
        return f"{nombre} es obligatorio." if requerido else None
    if len(valor) < minimo:
        return f"{nombre} debe tener al menos {minimo} caracteres."
    if len(valor) > maximo:
        return f"{nombre} no puede superar {maximo} caracteres."
    if not _PERMITIDOS.match(valor):
        return f"{nombre} contiene caracteres no permitidos."
    return None


def numero(valor, nombre, requerido=False):
    valor = (valor or "").strip()
    if not valor:
        return f"{nombre} es obligatorio." if requerido else None
    if not _NUMERO.match(valor):
        return f"{nombre} solo admite números (ej. 95000 o 95000.50)."
    return None


def rango_fechas(inicio, fin):
    if inicio and fin and fin < inicio:
        return "La fecha fin no puede ser anterior a la fecha de inicio."
    return None