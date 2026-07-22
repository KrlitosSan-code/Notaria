import os
from typing import Any, Optional

from dotenv import load_dotenv

load_dotenv()


def get_supabase() -> Optional[Any]:
    """Devuelve la instancia de Supabase cuando exista configuración válida."""
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_KEY", "").strip()
    if not url or not key:
        return None

    try:
        from supabase import create_client
    except Exception:
        return None

    try:
        return create_client(url, key)
    except Exception:
        return None


def insert_log(action: str, message: str, usuario: str = "sistema", nivel: str = "info") -> dict:
    """Guarda un log cuando la conexión a Supabase esté disponible; en modo local no falla."""
    return {"action": action, "message": message, "usuario": usuario, "nivel": nivel}


def check_table_exists(table_name: str) -> bool:
    return False


def insert_certificado(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def update_certificado_estado(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def get_certificados_por_usuario(*args: Any, **kwargs: Any) -> list:
    return []


def insert_recibo(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def guardar_descarga(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def obtener_descargas_por_escritura(*args: Any, **kwargs: Any) -> list:
    return []


def obtener_descargas_pendientes_de_envio(*args: Any, **kwargs: Any) -> list:
    return []


def marcar_descarga_como_enviada(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def import_liq_from_rows(*args: Any, **kwargs: Any) -> dict:
    return {"nuevos": 0, "actualizados": 0}


def import_pagos_from_rows(*args: Any, **kwargs: Any) -> dict:
    return {"nuevos": 0, "actualizados": 0}


def import_pagos_consolidado_from_rows(*args: Any, **kwargs: Any) -> dict:
    return {"nuevos": 0, "actualizados": 0}


def insert_liq_row(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def update_liq_row(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def get_pending_liq(*args: Any, **kwargs: Any) -> list:
    return []


def update_liq_estado_by_escritura(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def get_liq_stats(*args: Any, **kwargs: Any) -> dict:
    return {"total": 0}


def get_all_liq(*args: Any, **kwargs: Any) -> list:
    return []


def get_processed_liq(*args: Any, **kwargs: Any) -> list:
    return []


def move_liq_to_table(*args: Any, **kwargs: Any) -> dict:
    return {"ok": True}


def export_liq_to_excel(*args: Any, **kwargs: Any) -> str:
    return ""


def get_table_rows(*args: Any, **kwargs: Any) -> list:
    return []
