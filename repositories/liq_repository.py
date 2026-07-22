from database.supabase_client import get_supabase

class LiqRepository:
    
    def __init__(self):
        self.supabase = get_supabase()
        
    def recibos_pendientes(self):
        return (
            self.supabase.table("liq")
            .select("*")
            .ilike("notificacion", "pendiente")
            .execute().data
        )
        
    def certificados_pendientes(self):
        result = (
            self.supabase
            .table("liq")
            .select("*")
            .eq("pago", "ingresado")
            .execute()
        )
        return result.data or []
    
    def certificados_procesando(self):
        result = (
            self.supabase
            .table("liq")
            .select("*")
            .ilike("estado_ctl", "%procesando%")
            .execute()
        )
        return result.data or []
    