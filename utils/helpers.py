"""Utilidades comunes del sistema"""
import logging
import json
from datetime import datetime
from pathlib import Path

def setup_logger(name: str, log_file: str = None) -> logging.Logger:
    """Configura logger para el sistema"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.stream.reconfigure(encoding='utf-8', errors='replace')
    logger.addHandler(console_handler)
    
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def save_json(data: dict, filepath: str):
    """Guarda datos en formato JSON"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_json(filepath: str) -> dict:
    """Carga datos desde JSON"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def create_evidence_folder(base_path: str, target_url: str) -> str:
    """Crea carpeta de evidencias con timestamp"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    try:
        parts = target_url.split('/')
        domain = parts[2] if len(parts) > 2 else 'unknown'
        domain = domain.replace(':', '_')
    except:
        domain = 'unknown'
    
    folder_name = f"{domain}_{timestamp}"
    folder_path = Path(base_path) / folder_name
    folder_path.mkdir(parents=True, exist_ok=True)
    
    (folder_path / 'screenshots').mkdir(exist_ok=True)
    (folder_path / 'requests').mkdir(exist_ok=True)
    (folder_path / 'responses').mkdir(exist_ok=True)
    
    return str(folder_path)

def sanitize_filename(filename: str) -> str:
    """Sanitiza nombre de archivo"""
    return "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).rstrip()
