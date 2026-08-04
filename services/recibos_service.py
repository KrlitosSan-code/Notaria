from repositories.liq_repository import LiqRepository
from templates.estados import Notificacion
from services.downloads_service import DownloadsService

class RecibosService:

    def __init__(self):

        self.repo = LiqRepository()

    def pendientes(self):

        return self.repo.recibos_pendientes()

    def marcar_enviado(
        self,
        escritura
    ):

        self.repo.supabase.table("liq").update({

            "notificacion": Notificacion.ENVIADO

        }).eq(

            "escritura",
            escritura

        ).execute()
    
    def buscar_archivos_recibo(self, escritura):
        return DownloadsService.buscar_archivos(escritura, tipo="recibo")
        
    def marcar_error(
        self,
        escritura
    ):
        self.repo.supabase.table(
            "logss"
        ).update({
            "estado": "Error"
        }).eq(
            "escritura",
            escritura
        ).execute()