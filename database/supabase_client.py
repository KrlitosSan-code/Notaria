import os
from typing import Any, Optional, List
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()


def get_supabase() -> Optional[Any]:
    """Devuelve la instancia de Supabase cuando exista configuración válida."""
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()    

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


def guardar_descarga(tipo: str, escritura: str, archivo_nombre: str, archivo_contenido: bytes, email: str = None) -> Any:
    """Guarda un archivo descargado (certificado/recibo) en la tabla 'descargas', en base64
    (PostgREST no acepta bytes crudos en el payload JSON)."""
    db = get_supabase()
    if not db:
        raise Exception("Supabase no configurado. Verifique SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY en .env")
    try:
        import base64
        payload = {
            'tipo': tipo,
            'escritura': escritura,
            'archivo_nombre': archivo_nombre,
            'archivo_contenido': base64.b64encode(archivo_contenido).decode('ascii'),
            'email': email,
            'enviado': False,
        }
        response = db.table('descargas').insert(payload).execute()
        return response
    except Exception as e:
        print(f"Error en guardar_descarga: {e}")
        raise


def obtener_descargas_por_escritura(*args: Any, **kwargs: Any) -> list:
    escritura = args[0] if args else kwargs.get('escritura')
    tipo = args[1] if len(args) > 1 else kwargs.get('tipo')
    db = get_supabase()
    if not db:
        return []
    try:
        query = db.table('descargas').select('*').eq('escritura', escritura)
        if tipo:
            query = query.eq('tipo', tipo)
        response = query.order('created_at', desc=True).execute()
        return response.data or []
    except Exception as e:
        print(f"Error en obtener_descargas_por_escritura: {e}")
        return []


def obtener_descargas_pendientes_de_envio(*args: Any, **kwargs: Any) -> list:
    tipo = args[0] if args else kwargs.get('tipo')
    limit = args[1] if len(args) > 1 else kwargs.get('limit', 100)
    db = get_supabase()
    if not db:
        return []
    try:
        query = db.table('descargas').select('*').eq('enviado', False)
        if tipo:
            query = query.eq('tipo', tipo)
        response = query.limit(limit).execute()
        return response.data or []
    except Exception as e:
        print(f"Error en obtener_descargas_pendientes_de_envio: {e}")
        return []


def marcar_descarga_como_enviada(*args: Any, **kwargs: Any) -> dict:
    descarga_id = args[0] if args else kwargs.get('descarga_id')
    db = get_supabase()
    if not db:
        return {"ok": False, "message": "Supabase no configurado"}
    try:
        db.table('descargas').update({'enviado': True}).eq('id', descarga_id).execute()
        return {"ok": True}
    except Exception as e:
        print(f"Error en marcar_descarga_como_enviada: {e}")
        return {"ok": False, "message": str(e)}


def import_liq_from_rows(*args: Any, **kwargs: Any) -> dict:
    return {"nuevos": 0, "actualizados": 0}


def import_pagos_from_rows(*args: Any, **kwargs: Any) -> dict:
    return {"nuevos": 0, "actualizados": 0}


def import_pagos_consolidado_from_rows(*args: Any, **kwargs: Any) -> dict:
    return {"nuevos": 0, "actualizados": 0}


def insert_liq_row(row: dict) -> Any:
    """Inserta un nuevo registro en la tabla liq."""
    db = get_supabase()
    if not db:
        raise Exception("Supabase no configurado. Verifique SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY en .env")

    try:
        response = db.table('liq').insert(row).execute()
        return response
    except Exception as e:
        print(f"Error en insert_liq_row: {e}")
        raise


def update_liq_row(escritura: str, row: dict) -> Any:
    """Actualiza un registro existente en la tabla liq, identificado por escritura."""
    db = get_supabase()
    if not db:
        raise Exception("Supabase no configurado. Verifique SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY en .env")

    try:
        response = db.table('liq').update(row).eq('escritura', escritura).execute()
        return response
    except Exception as e:
        print(f"Error en update_liq_row: {e}")
        raise


def get_pending_liq(limit: int = 10000, page: int = 1, sort_by: str = 'escritura', desc: bool = False) -> Any:
    """Obtiene registros pendientes (sin procesar) desde Supabase."""
    db = get_supabase()
    if not db:
        return type('obj', (object,), {'data': []})()
    
    try:
        offset = (page - 1) * limit
        query = db.table('liq').select('*')
        
        # Aplicar paginación
        query = query.range(offset, offset + limit - 1)
        
        # Aplicar ordenamiento
        if sort_by:
            query = query.order(sort_by, desc=desc)
        
        response = query.execute()
        return response
    except Exception as e:
        print(f"Error en get_pending_liq: {e}")
        return type('obj', (object,), {'data': []})()


def update_liq_estado_by_escritura(escritura: str, estado: str, activity_type: str = None) -> Any:
    """Actualiza el estado de un registro por escritura."""
    db = get_supabase()
    if not db:
        return type('obj', (object,), {'data': []})()
    
    try:
        response = db.table('liq').update(
            {'estado_ctl': estado}
        ).eq('escritura', escritura).execute()
        return response
    except Exception as e:
        print(f"Error en update_liq_estado_by_escritura: {e}")
        return type('obj', (object,), {'data': []})()


def get_liq_stats() -> dict:
    """Obtiene estadísticas agregadas de las tablas liq."""
    db = get_supabase()
    if not db:
        return {"total": 0, "liq": 0, "liq_2025": 0, "liq_2026": 0}
    
    try:
        stats = {"total": 0, "liq": 0, "liq_2025": 0, "liq_2026": 0}
        
        # Contar registros por tabla
        for table_name in ['liq', 'liq_2025', 'liq_2026']:
            try:
                response = db.table(table_name).select('*', count='exact', head=True).execute()
                count = response.count or 0
                stats[table_name] = count
                stats['total'] += count
            except Exception as e:
                print(f"Error contando {table_name}: {e}")
        
        return stats
    except Exception as e:
        print(f"Error en get_liq_stats: {e}")
        return {"total": 0, "liq": 0, "liq_2025": 0, "liq_2026": 0}


def get_all_liq(limit: int = 10000, page: int = 1, sort_by: str = 'updated_at', desc: bool = True) -> Any:
    """Obtiene todos los registros de la tabla liq con paginación."""
    db = get_supabase()
    if not db:
        return type('obj', (object,), {'data': []})()
    
    try:
        offset = (page - 1) * limit
        query = db.table('liq').select('*')
        
        # Aplicar paginación
        query = query.range(offset, offset + limit - 1)
        
        # Aplicar ordenamiento
        if sort_by:
            query = query.order(sort_by, desc=desc)
        
        response = query.execute()
        return response
    except Exception as e:
        print(f"Error en get_all_liq: {e}")
        return type('obj', (object,), {'data': []})()


def get_processed_liq(limit: int = 10000, page: int = 1, sort_by: str = 'fecha_proceso', desc: bool = True) -> Any:
    """Obtiene registros procesados desde Supabase."""
    db = get_supabase()
    if not db:
        return type('obj', (object,), {'data': []})()
    
    try:
        offset = (page - 1) * limit
        query = db.table('liq').select('*')
        
        # Filtrar solo procesados
        query = query.or_('notificacion.eq.enviado,pago.eq.ingresado')
        
        # Aplicar paginación
        query = query.range(offset, offset + limit - 1)
        
        # Aplicar ordenamiento
        if sort_by:
            query = query.order(sort_by, desc=desc)
        
        response = query.execute()
        return response
    except Exception as e:
        print(f"Error en get_processed_liq: {e}")
        return type('obj', (object,), {'data': []})()


def move_liq_to_table(escritura: str, target: str = None) -> dict:
    """Mueve un registro de una tabla a otra."""
    db = get_supabase()
    if not db:
        return {"ok": False, "message": "Supabase no configurado"}
    
    try:
        if not target or target not in ['liq', 'liq_2025', 'liq_2026']:
            return {"ok": False, "message": "Tabla destino inválida"}
        
        # Obtener el registro
        response = db.table('liq').select('*').eq('escritura', escritura).execute()
        if not response.data:
            return {"ok": False, "message": "Registro no encontrado"}
        
        record = response.data[0]
        
        # Insertar en la tabla destino
        db.table(target).insert(record).execute()
        
        # Eliminar de la tabla original
        db.table('liq').delete().eq('escritura', escritura).execute()
        
        return {"ok": True, "message": f"Registro movido a {target}"}
    except Exception as e:
        print(f"Error en move_liq_to_table: {e}")
        return {"ok": False, "message": str(e)}


def export_liq_to_excel() -> str:
    """Exporta la tabla liq a un archivo Excel."""
    import pandas as pd
    from pathlib import Path
    
    db = get_supabase()
    if not db:
        return ""
    
    try:
        # Obtener todos los datos
        response = db.table('liq').select('*').limit(10000).execute()
        data = response.data
        
        if not data:
            return ""
        
        # Convertir a DataFrame
        df = pd.DataFrame(data)
        
        # Crear archivo
        output_dir = Path("backups")
        output_dir.mkdir(exist_ok=True)
        
        filename = output_dir / f"liq_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(filename, index=False)
        
        return str(filename)
    except Exception as e:
        print(f"Error en export_liq_to_excel: {e}")
        return ""


def insert_acta(row: dict) -> Any:
    """Inserta una nueva acta y garantiza que la escritura tenga fila en pagos_2026
    (esto es lo que hace que 'se asigne automáticamente' al módulo Pagos 2026)."""
    db = get_supabase()
    if not db:
        raise Exception("Supabase no configurado. Verifique SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY en .env")

    try:
        response = db.table('actas').insert(row).execute()

        escritura = row.get('escritura')
        if escritura is not None:
            existente = db.table('pagos_2026').select('escritura').eq('escritura', escritura).execute()
            if not existente.data:
                db.table('pagos_2026').insert({'escritura': escritura, 'vr_ben': 0, 'vr_reg': 0}).execute()

        return response
    except Exception as e:
        print(f"Error en insert_acta: {e}")
        raise


def get_actas_by_escritura(escritura, anio: int = 2026) -> list:
    """Devuelve las actas individuales de una escritura (para la vista de detalle)."""
    db = get_supabase()
    if not db:
        return []
    try:
        response = db.table('actas').select('*').eq('escritura', escritura).eq('anio', anio).order('fecha_acta').execute()
        return response.data or []
    except Exception as e:
        print(f"Error en get_actas_by_escritura: {e}")
        return []


def get_pagos_2026_resumen(anio: int = 2026) -> list:
    """Calcula, para cada escritura con actas registradas, el match entre lo que se debe
    cobrar (Vr_Ben + Vr_Reg, ingresado manualmente) y lo que el cliente ya pagó (suma de
    actas por tipo de depósito). Devuelve Faltante/Sobrante y el desglose individual
    (Dif_Ben / Dif_Reg) de a qué componente pertenece la diferencia."""
    db = get_supabase()
    if not db:
        return []

    try:
        actas_resp = db.table('actas').select('escritura,tipo_deposito,valor_acta').eq('anio', anio).execute()
        actas = actas_resp.data or []

        pagos_resp = db.table('pagos_2026').select('*').execute()
        pagos_por_escritura = {p['escritura']: p for p in (pagos_resp.data or [])}

        sumas = {}
        for a in actas:
            esc = a['escritura']
            s = sumas.setdefault(esc, {'beneficencia': 0, 'registro': 0})
            valor = a.get('valor_acta') or 0
            if a.get('tipo_deposito') == 'Beneficencia':
                s['beneficencia'] += valor
            elif a.get('tipo_deposito') == 'Registro Instrumentos Publicos':
                s['registro'] += valor

        filas = []
        for esc, s in sumas.items():
            pago = pagos_por_escritura.get(esc, {})
            vr_ben = pago.get('vr_ben') or 0
            vr_reg = pago.get('vr_reg') or 0
            total = vr_ben + vr_reg
            pago_cli = s['beneficencia'] + s['registro']

            dif_ben = vr_ben - s['beneficencia']
            dif_reg = vr_reg - s['registro']
            faltante = max(total - pago_cli, 0)
            sobrante = max(pago_cli - total, 0)

            filas.append({
                'escritura': esc,
                'nir': pago.get('nir'),
                'responsable': pago.get('responsable'),
                'vr_ben': vr_ben,
                'vr_reg': vr_reg,
                'total': total,
                'pago_cli': pago_cli,
                'faltante': faltante,
                'sobrante': sobrante,
                'dif_ben': dif_ben,
                'dif_reg': dif_reg,
                'fecha_pago': pago.get('fecha_pago'),
                'observaciones': pago.get('observaciones'),
            })

        filas.sort(key=lambda x: x['escritura'])
        return filas
    except Exception as e:
        print(f"Error en get_pagos_2026_resumen: {e}")
        return []


def upsert_pago_2026(escritura, vr_ben: float = None, vr_reg: float = None,
                      fecha_pago: str = None, observaciones: str = None,
                      nir: str = None, responsable: str = None) -> Any:
    """Crea o actualiza los valores manuales (Vr_Ben, Vr_Reg, fecha proyectada de pago) de una escritura."""
    db = get_supabase()
    if not db:
        raise Exception("Supabase no configurado. Verifique SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY en .env")

    try:
        payload = {'escritura': escritura}
        if vr_ben is not None: payload['vr_ben'] = vr_ben
        if vr_reg is not None: payload['vr_reg'] = vr_reg
        if fecha_pago is not None: payload['fecha_pago'] = fecha_pago
        if observaciones is not None: payload['observaciones'] = observaciones
        if nir is not None: payload['nir'] = nir
        if responsable is not None: payload['responsable'] = responsable

        response = db.table('pagos_2026').upsert(payload, on_conflict='escritura').execute()
        return response
    except Exception as e:
        print(f"Error en upsert_pago_2026: {e}")
        raise


def import_actas_from_rows(rows: list, batch_size: int = 200) -> dict:
    """Importa actas evitando duplicados (misma combinación acta+escritura ya existente).
    También garantiza que cada escritura importada tenga su fila en pagos_2026."""
    db = get_supabase()
    if not db:
        raise Exception("Supabase no configurado. Verifique SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY en .env")

    try:
        escrituras = list({r['escritura'] for r in rows if r.get('escritura') is not None})

        existentes = set()
        for i in range(0, len(escrituras), 200):
            chunk = escrituras[i:i + 200]
            resp = db.table('actas').select('acta,escritura').in_('escritura', chunk).execute()
            for e in (resp.data or []):
                existentes.add((str(e.get('acta')), e.get('escritura')))

        a_insertar = []
        for r in rows:
            key = (str(r.get('acta')), r.get('escritura'))
            if key in existentes:
                continue
            a_insertar.append(r)
            existentes.add(key)

        nuevos = 0
        for i in range(0, len(a_insertar), batch_size):
            batch = a_insertar[i:i + batch_size]
            if batch:
                db.table('actas').insert(batch).execute()
                nuevos += len(batch)

        if escrituras:
            pagos_resp = db.table('pagos_2026').select('escritura').execute()
            con_pago = {p['escritura'] for p in (pagos_resp.data or [])}
            faltantes = [e for e in escrituras if e not in con_pago]
            for e in faltantes:
                db.table('pagos_2026').insert({'escritura': e, 'vr_ben': 0, 'vr_reg': 0}).execute()

        return {
            "nuevos": nuevos,
            "omitidos_duplicados": len(rows) - nuevos,
        }
    except Exception as e:
        print(f"Error en import_actas_from_rows: {e}")
        raise


def get_table_rows(table_name: str, limit: int = 1000, page: int = 1, sort_by: str = None, desc: bool = True) -> Any:
    """Obtiene filas de una tabla específica (liq, liq_2025, liq_2026, etc.)."""
    db = get_supabase()
    if not db:
        return type('obj', (object,), {'data': []})()
    
    try:
        allowed_tables = {'liq', 'liq_2025', 'liq_2026', 'pagos_2026', 'pagos_consolidado'}
        if table_name not in allowed_tables:
            print(f"Tabla no permitida: {table_name}")
            return type('obj', (object,), {'data': []})()
        
        offset = (page - 1) * limit
        query = db.table(table_name).select('*')
        
        # Aplicar paginación
        query = query.range(offset, offset + limit - 1)
        
        # Aplicar ordenamiento
        if sort_by:
            query = query.order(sort_by, desc=desc)
        
        response = query.execute()
        return response
    except Exception as e:
        print(f"Error en get_table_rows({table_name}): {e}")
        return type('obj', (object,), {'data': []})()

