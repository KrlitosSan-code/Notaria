from playwright.sync_api import sync_playwright
from database import settings
print(f"Using Edge user data directory: {settings.EDGE_USER_DATA}")
class PlaywrightManager:

    def __init__(self):
        self.playwright = sync_playwright().start()
        print("CONTEXTO CREADO")

        args = []

        if settings.EDGE_PROFILE:
            args.append(f"--profile-directory={settings.EDGE_PROFILE}")

        download_dir = str(settings.DOWNLOADS_DIR.resolve())
        args.append(f"--download.default_directory={download_dir}")

        self.context = (
            self.playwright
            .chromium
            .launch_persistent_context(
                user_data_dir=str(settings.EDGE_USER_DATA),
                channel="msedge",
                headless=False,
                args=args,
            )
        )
        # El portal de la Supernotariado tarda en generar el PDF; el default de
        # Playwright (30s) no alcanza y download.save_as() revienta con timeout
        # mientras espera a que la descarga termine. Se sube a 2 minutos.
        self.context.set_default_timeout(12000)

    def new_page(self):
        return self.context.new_page()

    def close(self):
        self.context.close()
        self.playwright.stop()