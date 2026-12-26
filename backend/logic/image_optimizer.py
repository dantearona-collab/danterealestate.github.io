"""
Image Optimizer - Servicio de optimización de imágenes para Dante Propiedades
Compresión, conversión WebP, redimensionamiento responsivo
"""

import os
import io
from pathlib import Path
from typing import Dict, Tuple, Optional
from PIL import Image
import hashlib

class ImageOptimizer:
    """Optimiza imágenes: compresión, WebP, thumbnails responsivos"""
    
    # Configuración de tamaños responsivos (breakpoints web comunes)
    SIZES = {
        'thumbnail': 150,      # Para miniaturas
        'small': 400,          # Móvil vertical
        'medium': 800,         # Móvil horizontal / Tablet
        'large': 1200,         # Desktop
        'xlarge': 1600         # Desktop grande
    }
    
    # Configuración de calidad JPEG
    QUALITY = {
        'thumbnail': 70,
        'small': 80,
        'medium': 85,
        'large': 90,
        'xlarge': 92
    }
    
    # Configuración WebP
    WEBP_QUALITY = {
        'thumbnail': 75,
        'small': 80,
        'medium': 85,
        'large': 88,
        'xlarge': 90
    }
    
    def __init__(self, cache_dir: str = 'imgs/cache'):
        """Inicializa el optimizador"""
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_image_hash(self, file_path: str) -> str:
        """Genera hash del archivo para caché"""
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()[:8]
    
    def optimize_image(self, image_path: str, size: str = 'large') -> Optional[str]:
        """
        Optimiza una imagen a tamaño específico
        
        Args:
            image_path: Ruta de la imagen original
            size: 'thumbnail', 'small', 'medium', 'large', 'xlarge'
        
        Returns:
            Ruta relativa de la imagen optimizada
        """
        try:
            if not os.path.exists(image_path):
                return None
            
            # Abrir imagen
            img = Image.open(image_path)
            
            # Convertir RGBA a RGB si es necesario
            if img.mode in ('RGBA', 'LA', 'P'):
                bg = Image.new('RGB', img.size, (255, 255, 255))
                bg.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = bg
            
            # Redimensionar manteniendo aspecto
            target_width = self.SIZES[size]
            ratio = target_width / img.width
            new_height = int(img.height * ratio)
            img.thumbnail((target_width, new_height), Image.Resampling.LANCZOS)
            
            # Generar nombre de archivo optimizado
            file_hash = self.get_image_hash(image_path)
            base_name = Path(image_path).stem
            
            # Guardar versión JPEG optimizada
            jpeg_path = self.cache_dir / f"{base_name}_{size}_{file_hash}.jpg"
            img.save(
                jpeg_path,
                'JPEG',
                quality=self.QUALITY[size],
                optimize=True
            )
            
            # Guardar versión WebP
            webp_path = self.cache_dir / f"{base_name}_{size}_{file_hash}.webp"
            img.save(
                webp_path,
                'WEBP',
                quality=self.WEBP_QUALITY[size],
                method=6  # Máxima compresión
            )
            
            return str(jpeg_path)
        
        except Exception as e:
            print(f"❌ Error optimizando imagen {image_path}: {e}")
            return None
    
    def get_responsive_srcset(self, image_path: str) -> Dict[str, str]:
        """
        Genera srcset con múltiples resoluciones
        
        Returns:
            Dict con rutas WebP y JPEG para cada tamaño
        """
        srcset = {}
        file_hash = self.get_image_hash(image_path)
        base_name = Path(image_path).stem
        
        for size_name, width in self.SIZES.items():
            # Optimizar si no existe
            self.optimize_image(image_path, size_name)
            
            jpeg_file = f"{base_name}_{size_name}_{file_hash}.jpg"
            webp_file = f"{base_name}_{size_name}_{file_hash}.webp"
            
            srcset[size_name] = {
                'jpeg': f"imgs/cache/{jpeg_file}",
                'webp': f"imgs/cache/{webp_file}",
                'width': width
            }
        
        return srcset
    
    def get_picture_html(
        self,
        image_path: str,
        alt_text: str = "",
        fallback_size: str = 'medium'
    ) -> str:
        """
        Genera HTML <picture> optimizado con WebP y fallback
        
        Returns:
            HTML con <picture>, <source> y <img>
        """
        srcset = self.get_responsive_srcset(image_path)
        
        # Generar HTML
        html = f'''
<picture>
    <!-- WebP srcset para navegadores modernos -->
    <source type="image/webp" srcset="
        {srcset['small']['webp']} 400w,
        {srcset['medium']['webp']} 800w,
        {srcset['large']['webp']} 1200w,
        {srcset['xlarge']['webp']} 1600w
    " />
    
    <!-- JPEG srcset fallback -->
    <source type="image/jpeg" srcset="
        {srcset['small']['jpeg']} 400w,
        {srcset['medium']['jpeg']} 800w,
        {srcset['large']['jpeg']} 1200w,
        {srcset['xlarge']['jpeg']} 1600w
    " />
    
    <!-- Imagen fallback para navegadores antiguos -->
    <img src="{srcset[fallback_size]['jpeg']}"
         alt="{alt_text}"
         loading="lazy"
         decoding="async"
         style="width: 100%; height: auto; display: block;">
</picture>
        '''
        return html.strip()
    
    def get_base64_blur(self, image_path: str, size: int = 20) -> str:
        """
        Genera blur placeholder en base64 para carga progresiva
        
        Returns:
            Data URI de imagen blur pequeña
        """
        try:
            img = Image.open(image_path)
            img.thumbnail((size, size))
            
            # Convertir a buffer
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=30, optimize=True)
            buffer.seek(0)
            
            # Convertir a base64
            import base64
            b64 = base64.b64encode(buffer.getvalue()).decode()
            return f"data:image/jpeg;base64,{b64}"
        
        except Exception as e:
            print(f"❌ Error generando blur: {e}")
            return ""


class ResponsiveImageHelper:
    """Helper para generar HTML de imágenes responsivas en app.js"""
    
    def __init__(self, optimizer: ImageOptimizer):
        self.optimizer = optimizer
    
    def get_slider_image(self, image_path: str, title: str) -> Dict:
        """Info para imagen en slider"""
        return {
            'src': self.optimizer.get_responsive_srcset(image_path),
            'blur': self.optimizer.get_base64_blur(image_path),
            'alt': title
        }
    
    def get_modal_image(self, image_path: str, title: str) -> Dict:
        """Info para imagen en modal (máxima calidad)"""
        srcset = self.optimizer.get_responsive_srcset(image_path)
        return {
            'src': srcset,
            'alt': title,
            'full': {
                'jpeg': self.optimizer.optimize_image(image_path, 'xlarge'),
                'webp': f"imgs/cache/{Path(image_path).stem}_xlarge.webp"
            }
        }
    
    def get_gallery_image(self, image_path: str) -> str:
        """HTML <picture> optimizado para galería"""
        return self.optimizer.get_picture_html(image_path)


# Exportar funciones globales para uso en app.py
_optimizer = None

def init_image_optimizer(cache_dir: str = 'imgs/cache') -> ImageOptimizer:
    """Inicializa el optimizador global"""
    global _optimizer
    _optimizer = ImageOptimizer(cache_dir)
    return _optimizer

def optimize_property_images(property_data: Dict) -> Dict:
    """Optimiza todas las imágenes de una propiedad"""
    if not _optimizer:
        init_image_optimizer()
    
    optimized = property_data.copy()
    
    # Optimizar fotos principales
    if 'fotos' in optimized:
        optimized['fotos_optimized'] = [
            _optimizer.get_responsive_srcset(foto) for foto in optimized['fotos']
        ]
    
    # Optimizar imágenes 360
    if 'imagenes_360' in optimized:
        optimized['imagenes_360_optimized'] = [
            _optimizer.optimize_image(img, 'large') for img in optimized['imagenes_360']
        ]
    
    return optimized
