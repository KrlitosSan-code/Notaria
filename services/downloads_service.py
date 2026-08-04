import re
import shutil
import time
from pathlib import Path
from typing import List

from database import settings


class DownloadsService:
    """Utilidades centralizadas para localizar y guardar archivos descargados."""

    @staticmethod
    def _sanitize_name(value: str) -> str:
        safe_value = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value)).strip("._-")
        return safe_value or "archivo"

    @staticmethod
    def resolve_directory(tipo: str) -> Path:
        if tipo == "recibo":
            base_dir = settings.DOWNLOADS_RECIBOS
        else:
            base_dir = settings.DOWNLOADS_DIR
        base_dir.mkdir(parents=True, exist_ok=True)
        return base_dir

    @staticmethod
    def candidate_directories(tipo: str) -> List[Path]:
        directories = [DownloadsService.resolve_directory(tipo)]
        if tipo == "recibo":
            directories.append(DownloadsService.resolve_directory("certificado"))
        else:
            directories.append(DownloadsService.resolve_directory("recibo"))

        unique_directories = []
        for directory in directories:
            if directory not in unique_directories:
                unique_directories.append(directory)
        return unique_directories

    @staticmethod
    def build_destination_path(escritura, matricula, tipo: str = "certificado") -> Path:
        safe_escritura = DownloadsService._sanitize_name(escritura)
        safe_matricula = DownloadsService._sanitize_name(matricula)
        destination = DownloadsService.resolve_directory(tipo) / f"{safe_escritura} Matricula {safe_matricula}.pdf"

        counter = 1
        while destination.exists():
            destination = destination.with_name(f"{destination.stem}_{counter}{destination.suffix}")
            counter += 1
        return destination

    @staticmethod
    def guardar_descarga(download, escritura, matricula, tipo: str = "certificado") -> Path:
        destination = DownloadsService.build_destination_path(escritura, matricula, tipo=tipo)
        download.save_as(str(destination))
        return destination

    @staticmethod
    def mover_archivo_a_destino(source_path: Path, escritura, matricula, tipo: str = "certificado") -> Path:
        destination = DownloadsService.build_destination_path(escritura, matricula, tipo=tipo)
        if source_path.exists():
            if destination.exists():
                destination.unlink()
            shutil.move(str(source_path), str(destination))
        return destination

    @staticmethod
    def buscar_archivos_recientes(desde_momento: float, tipo: str = "certificado") -> List[Path]:
        archivos: List[Path] = []
        for carpeta in DownloadsService.candidate_directories(tipo):
            if not carpeta.exists():
                continue
            for path in carpeta.glob("*.pdf"):
                if path.is_file() and path.stat().st_mtime >= desde_momento - 300:
                    archivos.append(path)
        return sorted(archivos, key=lambda item: item.stat().st_mtime, reverse=True)

    @staticmethod
    def buscar_archivos(escritura, tipo: str = "certificado") -> List[Path]:
        escritura_str = str(escritura)
        pattern = re.compile(rf"(?<!\d){re.escape(escritura_str)}(?!\d)")
        archivos: List[Path] = []

        for carpeta in DownloadsService.candidate_directories(tipo):
            if not carpeta.exists():
                continue
            for path in carpeta.rglob("*"):
                if path.is_file() and pattern.search(path.name):
                    archivos.append(path)

        archivos = sorted(
            archivos,
            key=lambda item: (item.stat().st_mtime if item.exists() else 0, item.name),
            reverse=True,
        )
        return archivos
