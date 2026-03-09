"""Agente de autenticación SSO Microsoft"""
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
from typing import Dict, Optional
import time
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class LoginAgent:
    def __init__(self, email: str, password: str, headless: bool = False):
        self.email = email
        self.password = password
        self.headless = headless
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.context: Optional[BrowserContext] = None
        
    def authenticate(self, signin_url: str = "https://pre-intranet.2bcore.com.mx/signin") -> Dict:
        """Realiza autenticación SSO con Microsoft"""
        logger.info(f"Iniciando autenticación en {signin_url}")
        
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=['--start-maximized']
        )
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        self.page = self.context.new_page()
        
        try:
            # Paso 1: Navegar a la página de signin
            logger.info("Navegando a página de signin...")
            self.page.goto(signin_url, wait_until='networkidle', timeout=60000)
            time.sleep(2)
            
            # Paso 2: Buscar y hacer clic en el botón de Microsoft
            logger.info("Buscando botón de inicio de sesión con Microsoft...")
            login_button = self._find_microsoft_button()
            
            if login_button:
                logger.info("Botón encontrado, haciendo clic...")
                login_button.click()
                time.sleep(3)
            else:
                # Si no hay botón, puede que ya esté en la página de Microsoft
                logger.info("No se encontró botón, verificando si ya está en Microsoft login...")
            
            # Paso 3: Manejar el flujo de autenticación de Microsoft
            self._handle_microsoft_login()
            
            # Paso 4: Esperar redirección al home
            logger.info("Esperando redirección al home...")
            self.page.wait_for_load_state('networkidle', timeout=30000)
            time.sleep(3)
            
            # Paso 5: Capturar estado de autenticación
            cookies = self.context.cookies()
            storage_state = self.context.storage_state()
            current_url = self.page.url
            
            logger.info(f"Autenticación completada. URL actual: {current_url}")
            logger.info(f"Cookies capturadas: {len(cookies)}")
            
            return {
                'success': True,
                'cookies': cookies,
                'storage_state': storage_state,
                'url': current_url,
                'page': self.page,
                'context': self.context,
                'browser': self.browser,
                'playwright': self.playwright
            }
            
        except Exception as e:
            logger.error(f"Error en autenticación: {str(e)}")
            self._cleanup()
            return {
                'success': False,
                'error': str(e)
            }
    
    def _find_microsoft_button(self):
        """Busca el botón de inicio de sesión con Microsoft"""
        selectors = [
            'button:has-text("Microsoft")',
            'button:has-text("Iniciar sesión")',
            'button:has-text("Sign in")',
            'a:has-text("Microsoft")',
            '[class*="microsoft"]',
            '[id*="microsoft"]',
            'button[type="submit"]',
            'button',
            'a[href*="microsoft"]'
        ]
        
        for selector in selectors:
            try:
                button = self.page.wait_for_selector(selector, timeout=3000)
                if button and button.is_visible():
                    logger.info(f"Botón encontrado con selector: {selector}")
                    return button
            except:
                continue
        
        return None
    
    def _handle_microsoft_login(self):
        """Maneja el flujo de login de Microsoft (login.microsoftonline.com)"""
        try:
            logger.info("Iniciando flujo de autenticación Microsoft...")
            
            # Esperar a que cargue la página de Microsoft
            time.sleep(2)
            
            # Paso 1: Ingresar email
            logger.info(f"Ingresando email: {self.email}")
            email_input = self.page.wait_for_selector(
                'input[type="email"], input[name="loginfmt"]',
                timeout=15000
            )
            email_input.fill(self.email)
            time.sleep(1)
            
            # Hacer clic en "Siguiente" o "Submit"
            next_button = self.page.wait_for_selector(
                'input[type="submit"], button[type="submit"]',
                timeout=5000
            )
            next_button.click()
            logger.info("Email enviado, esperando página de password...")
            time.sleep(3)
            
            # Paso 2: Ingresar password
            logger.info("Ingresando password...")
            password_input = self.page.wait_for_selector(
                'input[type="password"], input[name="passwd"]',
                timeout=15000
            )
            password_input.fill(self.password)
            time.sleep(1)
            
            # Hacer clic en "Iniciar sesión" o "Sign in"
            signin_button = self.page.wait_for_selector(
                'input[type="submit"], button[type="submit"]',
                timeout=5000
            )
            signin_button.click()
            logger.info("Password enviado, esperando respuesta...")
            time.sleep(4)
            
            # Paso 3: Manejar "Stay signed in?" / "¿Mantener la sesión iniciada?"
            try:
                logger.info("Buscando prompt 'Stay signed in'...")
                stay_button = self.page.wait_for_selector(
                    'input[type="submit"], button[type="submit"]',
                    timeout=5000
                )
                if stay_button:
                    logger.info("Haciendo clic en 'Yes' para mantener sesión...")
                    stay_button.click()
                    time.sleep(2)
            except:
                logger.info("No se encontró prompt 'Stay signed in', continuando...")
            
            logger.info("Flujo de Microsoft SSO completado exitosamente")
            
        except Exception as e:
            logger.error(f"Error en flujo de Microsoft: {str(e)}")
            raise
    
    def _cleanup(self):
        """Limpia recursos"""
        try:
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
        except:
            pass
    
    def get_authenticated_context(self):
        """Retorna el contexto autenticado"""
        return self.context
