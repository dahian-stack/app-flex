from dataclasses import dataclass


@dataclass
class Cliente:
    id: int
    nombre: str
    tipo: str = ""


@dataclass
class Produccion:
    id: int
    titulo: str
    tipo: str
    genero: str
    estado: str
    etapa: str
    presupuesto_inicial: float
    presupuesto_gastado: float
    fecha_inicio: str
    fecha_fin: str
    descripcion: str
    cliente_id: int | None
    cliente: str

    @classmethod
    def desde_api(cls, d: dict) -> "Produccion":
        presupuesto = d.get("presupuesto") or {}
        cliente = d.get("cliente") or {}
        return cls(
            id=d["id"],
            titulo=d.get("titulo") or "",
            tipo=d.get("tipo") or "",
            genero=d.get("genero") or "",
            estado=d.get("estado") or "",
            etapa=d.get("etapa") or "",
            presupuesto_inicial=float(presupuesto.get("inicial") or 0),
            presupuesto_gastado=float(presupuesto.get("gastado") or 0),
            fecha_inicio=d.get("fecha_inicio") or "",
            fecha_fin=d.get("fecha_fin") or "",
            descripcion=d.get("descripcion") or "",
            cliente_id=cliente.get("id"),
            cliente=cliente.get("nombre") or "—",
        )