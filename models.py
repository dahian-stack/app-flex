from dataclasses import dataclass


@dataclass
class Cliente:
    id: int
    nombre: str
    tipo: str = ""
    contacto: str = ""
    total_producciones: int = 0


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


@dataclass
class PlanRodaje:
    id: int
    produccion_id: int | None
    produccion: str
    localizacion_id: int | None
    localizacion: str
    direccion: str
    personal_id: int | None
    personal: str
    fecha: str
    hora_inicio: str
    hora_fin: str
    eficiencia: str
    requerimientos: str
    plan_contingencia: str

    @classmethod
    def desde_api(cls, d: dict) -> "PlanRodaje":
        prod = d.get("produccion") or {}
        loc = d.get("localizacion") or {}
        per = d.get("personal") or {}
        nombre = " ".join(x for x in [per.get("nombres"), per.get("apellidos")] if x)
        return cls(
            id=d["id"],
            produccion_id=prod.get("id"),
            produccion=prod.get("titulo") or "—",
            localizacion_id=loc.get("id"),
            localizacion=loc.get("nombre") or "—",
            direccion=loc.get("direccion") or "",
            personal_id=per.get("id"),
            personal=nombre or "Sin asignar",
            fecha=(d.get("fecha") or "")[:10],
            hora_inicio=(d.get("hora_inicio") or "")[:5],
            hora_fin=(d.get("hora_fin") or "")[:5],
            eficiencia=d.get("eficiencia") or "",
            requerimientos=d.get("requerimientos") or "",
            plan_contingencia=d.get("plan_contingencia") or "",
        )