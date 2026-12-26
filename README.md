# Dante Propiedades — Versión Limpia

Sitio web de **www.dantepropiedades.com.ar** (dominio registrado en Nic.Ar) con arquitectura híbrida:

- **Frontend estático (GitHub Pages):** archivos en la raíz (`index.html`, `app.js`, `css/`, `js/`, `imgs/`, `propiedades.json`, `CNAME`).
- **Backend Python / FastAPI (Render.com):** carpeta `backend/` (`uvicorn backend.main_ai:app`), desplegado en `https://danterealestate-github-io-ewlg.onrender.com`.

## Estructura

```text
version_limpia/
├── index.html, admin.html, formulario.html, info.html, ...
├── app.js, app.css, auto-filter.css, gallery.css, sistema_formulario.js
├── propiedades.json, entorno.json, robots.txt, CNAME, llave.png
├── css/                 # Estilos (incluye js/config.js como URL central)
├── js/
├── imgs/                # Única copia de imágenes (servida por GitHub Pages y FastAPI)
├── detalles/, fichas/, INSTITUCIONALES/
├── backend/
│   ├── main_ai.py       # App FastAPI principal
│   ├── api_barrios.py
│   ├── config.py
│   ├── logic/           # Módulos Python de negocio, IA y base de datos
│   └── ...
├── docs/                # Documentación técnica de referencia
├── render.yaml          # Configuración para Render.com
├── requirements.txt     # Dependencias limpias de Python
├── .env.example         # Plantilla de variables de entorno (sin secretos)
└── .gitignore           # Excluye .env, .venv, *.db, *.log, node_modules, etc.
```

## Desarrollo local

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn backend.main_ai:app --reload --port 8000
```

## Publicar en GitHub y Render

1. Inicializá el repo dentro de esta carpeta (una vez que reemplaces la vieja):
   ```bash
   git init
   git branch -M main
   git remote add origin https://github.com/dantearona-collab/danterealestate.github.io.git
   git add .
   git commit -m "Version limpia del sitio y backend"
   git push -u origin main
   ```
2. En **GitHub → Settings → Pages**: fuente `main` / `/ (root)` y dominio `www.dantepropiedades.com.ar`.
3. En **Render.com**: conectá el mismo repo; `render.yaml` define el build y arranque (`uvicorn backend.main_ai:app --host 0.0.0.0 --port $PORT`). Cargá las variables de `.env.example` en **Environment**.
