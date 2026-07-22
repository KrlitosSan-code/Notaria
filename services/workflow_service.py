import asyncio
import re
import threading
from playwright.sync_api import sync_playwright
from database.settings import DOWNLOADS_DIR

from services.playwright_manager import (
    PlaywrightManager
)
from services.certificados_service import (
    CertificadosService
)
from services.gmail_playwright_service import (
    GmailPlaywrightService
)

from repositories.log_repository import (
    LogRepository
)
from services.recibos_service import (
    RecibosService
)

from repositories.descargas_repository import (
    DescargasRepository
)

from services.supernotariado_service import SupernotariadoService
from templates.email_templates import (
    asunto_certificado,
    cargar_cuerpo_certificado,
    asunto_recibo,
    cargar_cuerpo_recibo
)
class WorkflowService:

    def __init__(
        self,
        gmail_service=None,
        certificados_service=None,
        logs_repository=None,
        recibos_service=None
    ):
        self.browser = PlaywrightManager()
        self.supernotariado = (
            SupernotariadoService(
                context=self.browser.context
            )
        )
        self.descargas = DescargasRepository()
        self.gmail = (
            gmail_service
            if gmail_service is not None
            else GmailPlaywrightService(
                context=self.browser.context
            )
        ) 
        self.certificados = certificados_service if certificados_service is not None else CertificadosService()
        self.logs = logs_repository if logs_repository is not None else LogRepository()
        self.recibos = recibos_service if recibos_service is not None else RecibosService()
    
    def ejecutar_certificados(self):        

        pendientes = self.certificados.obtener_pendientes()

        print(
            f"Pendientes: {len(pendientes)}"
        )     

        page = self.supernotariado.abrir_certificados()        

        for row in pendientes:

            escritura = row["escritura"]

            try:

                self.logs.registrar(
                    escritura=escritura,
                    proceso="CERTIFICADO",
                    estado="INICIO",
                    mensaje="Inicia proceso"
                )
                    
                archivos = self.supernotariado.descargar_certificados(
                    page=page,
                    escritura=escritura,
                    nir=str(row["nir"]),
                    )
                    
                if archivos:
                    self.certificados.marcar_procesando(escritura)

                    self.logs.registrar(
                        escritura=escritura,
                        proceso="CERTIFICADO",
                        estado="PROCESANDO",
                        mensaje="Procesando certificado"
                    )                    

                    self.logs.registrar(
                        escritura=escritura,
                        proceso="CERTIFICADO",
                        estado="FINALIZADO",
                        mensaje=f"{len(archivos)} archivo(s) procesado(s)"
                    )
                        
                else:
                        self.logs.registrar(
                            escritura=escritura,
                            proceso="CERTIFICADO",
                            estado="SIN_ARCHIVOS",
                            mensaje="No se generaron archivos para este certificado"
                        )                 

            except Exception as e:

                self.certificados.marcar_error(
                    escritura
                )
                try:
                    page.keyboard.press("Escape")
                except:
                    pass

                self.logs.registrar(
                    escritura=escritura,
                    proceso="CERTIFICADO",
                    estado="ERROR",
                    mensaje=str(e)
                )

                print(
                    f"ERROR {escritura} -> {e}"
                )

        self.browser.close()   

    def ejecutar_recibos(self):
        pendientes = self.recibos.pendientes()

        print(f"recibos pendientes: {len(pendientes)}")

        for row in pendientes:
            escritura = row['escritura']
            nir = row['nir']
            try:
                self.logs.registrar(
                    escritura=escritura,
                    proceso="RECIBO",
                    estado="INICIO",
                    mensaje="Inicia proceso"
                )          

                archivos = self.recibos.buscar_archivos_recibo(escritura)
                if not archivos:
                    self.logs.registrar(
                        escritura=escritura,
                        proceso="RECIBO",
                        estado="ERROR",
                        mensaje="No se encontraron recibos"
                    )
                    continue                

                self.gmail.crear_borrador(
                    correo=row['correo'],
                    asunto=asunto_recibo(escritura, nir),
                    cuerpo=cargar_cuerpo_recibo(escritura),
                    adjuntos=archivos
                )
                print(f"Correo enviado: {escritura}")
                self.recibos.marcar_enviado(escritura)
                self.logs.registrar(
                    escritura=escritura,
                    proceso="RECIBO",
                    estado="FINALIZADO",
                    mensaje=f"Recibo Enviado con {len(archivos)} archivo(s) adjunto(s)"
                )

            except Exception as e:
                self.recibos.marcar_error(escritura)
                self.logs.registrar(
                    escritura=escritura,
                    proceso="RECIBO",
                    estado="ERROR",
                    mensaje=str(e)
                )
                print(f"ERROR {row['escritura']} -> {e}")
    
    def ejecutar_envio_certificados(self):
        pendientes = self.certificados.obtener_procesando()
        
        print(f"Pendientes de envio: {len(pendientes)}")     
    
        for row in pendientes:
            escritura = row["escritura"]
            
            try:               
                archivos = self.certificados.buscar_archivos_certificado(escritura)
                if not archivos:
                    self.logs.registrar(
                        escritura=escritura,
                        proceso="Envio_Certificado",
                        estado="ERROR",
                        mensaje="No hay archivos"
                    )
                    continue                
                print(f"Intentando crear borrador para {escritura}")
                print(f"Correo: {row['correo']}")
                print(f"Asunto: {asunto_certificado(escritura)}")
                print(f"Adjuntos: {len(archivos)}")
                self.gmail.crear_borrador(
                    correo=row["correo"],
                    asunto=asunto_certificado(escritura),
                    cuerpo=cargar_cuerpo_certificado(escritura),
                    adjuntos=archivos
                )
                print("Borrador Creado")
                for archivo in archivos:
                    print(f"{archivo}")
                    self.descargas.marcar_enviado(
                        escritura
                )
                self.certificados.marcar_enviado(escritura)
                
            except Exception as e:
                self.logs.registrar(
                    escritura=escritura,
                    proceso="ENVIO_CERTIFICADO",
                    estado="ERROR",
                    mensaje=str(e)
                )
                print(f"Error envio {escritura} ->{e}")
        print("ENVIO CERTIFICADOS EJECUTADO")
    
    def run_workflow(mode: str = "certificados"):

        print(f"MODE: {mode}")