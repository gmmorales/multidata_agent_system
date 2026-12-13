# MultiData Agent System (MDAS)

MDAS es un MVP de una interfaz web para coordinar agentes especializados de análisis de datos mediante Google Gemini. El proyecto usa Python y Streamlit; la API de Gemini genera las respuestas a partir de prompts definidos dentro de la aplicación.

Este MVP no utiliza Google Gems ni integra actualmente un agente de modelado real. Los agentes disponibles se registran en `config/agents_registry.json`.

## Qué ofrece el MVP

- Acceso mediante usuario y contraseña.
- Selección dinámica de agentes especializados.
- Chat con el agente activo.
- Carga de datasets desde la barra lateral.
- Carga de reportes del Inspector para el Data Wrangler.
- Visualización del flujo operativo en una ventana emergente.
- Descarga de reportes, logs, notebooks y scripts generados por los agentes.

## Tecnologías principales

- Python 3.12.
- Streamlit.
- Google Gemini SDK (`google-genai`).
- Pandas, OpenPyXL y PyArrow para leer formatos de datos.
- python-dotenv para cargar variables de entorno.

## Requisitos previos

- Windows con PowerShell o una terminal compatible.
- Python 3.12 o una versión compatible con las dependencias.
- Una API key de Google Gemini con acceso al modelo configurado.

## Instalación y ejecución

Desde PowerShell, ubicarse en la raíz del proyecto:

```powershell
cd C:\repos\mdas
```

Crear y activar un entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación, ejecutar una vez:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Actualizar pip e instalar las dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Crear el archivo local de configuración:

```powershell
Copy-Item .env.example .env
```

Editar `.env` y configurar la API key:

```dotenv
GOOGLE_API_KEY=tu_api_key_real
```

Iniciar la interfaz web:

```powershell
python -m streamlit run app.py
```

Abrir en el navegador:

```text
http://localhost:8501
```

Para detener el servidor, usar `Ctrl+C` en la terminal.

## Configuración de Gemini

El servicio usa `DEFAULT_MODEL` definido en `config/settings.py`. Por defecto está configurado como `gemini-3.6-flash`.

También puede indicarse mediante una variable de entorno:

```dotenv
DEFAULT_MODEL=nombre_del_modelo
GOOGLE_API_KEY=tu_api_key_real
```

## Acceso a la interfaz web

La pantalla de inicio solicita usuario y contraseña. Estas credenciales están disponibles únicamente como datos de prueba:

| Usuario | Contraseña |
|---|---|
| `administrador` | `administrador123` |
| `gmorales` | `gmorales123` |
| `lprado` | `lprado123` |

Las credenciales están escritas en `auth/authenticator.py`. Este mecanismo corresponde al MVP y debe reemplazarse por autenticación segura antes de un despliegue en producción.

## Uso básico del MVP

### Flujo recomendado

1. Seleccionar `Data Scaffolder Agent`.
2. Indicar el sistema operativo, el nombre del proyecto y el operador.
3. Presionar `Iniciar Proceso` para generar instrucciones, el log y el script de automatización.
4. Seleccionar `Data Inspector Agent` y subir el dataset crudo.
5. Solicitar la inspección y descargar o copiar el reporte generado.
6. Seleccionar `Data Wrangler Agent`.
7. Pegar el reporte del Inspector en el chat o subirlo desde la barra lateral en formato Markdown o TXT.
8. Obtener el reporte de curaduría y el notebook de transformación.
9. Seleccionar `Data Explorer Agent`.
10. Subir el dataset limpio y solicitar el análisis exploratorio.

### Esquema operativo

```text
Solicitud de Proyecto / Cliente
            |
            v
Data Scaffolder Agent
Genera estructura y entorno virtual
            |
            v
Data Inspector Agent
Audita el dataset crudo
            |
            v
Data Wrangler Agent
Limpia y transforma el dataset
            |
            v
Data Explorer Agent
Realiza EDA y genera insights
```

El botón `Ver Flujo de Trabajo`, ubicado en la barra lateral, muestra el esquema completo dentro de una ventana emergente disponible desde cualquier agente.

## Agentes activos

| Agente | Responsabilidad | Ingreso principal |
|---|---|---|
| `data-scaffolder-agent` | Genera estructura, documentación y scripts de inicialización | Parámetros del proyecto |
| `data-inspector-agent` | Audita calidad, tipos, nulos, duplicados y anomalías | Dataset crudo |
| `data-wrangler-agent` | Limpia, normaliza y genera el pipeline de curaduría | Reporte del Inspector |
| `data-explorer-agent` | Realiza EDA, estadísticas y visualizaciones | Dataset limpio |

El `data-modeler-agent` aparece en documentación conceptual, pero todavía no está registrado en `config/agents_registry.json`.

## Estructura del proyecto

```text
mdas/
├── app.py                         Punto de entrada de Streamlit
├── main.py                        Orquestador de navegación y sesiones
├── requirements.txt               Dependencias Python
├── .env.example                   Plantilla de variables de entorno
├── auth/
│   └── authenticator.py           Autenticación local del MVP
├── config/
│   ├── agents_registry.json       Registro de agentes activos
│   └── settings.py                Rutas, modelo y configuración global
├── core/
│   ├── agent_manager.py           Carga dinámica de agentes
│   ├── base_agent.py              Modelo base de un agente
│   ├── gemini_service.py          Comunicación con Gemini
│   └── response_parser.py         Lectura de bloques Markdown
├── prompts/
│   ├── scaffolder.py              Instrucciones del Scaffolder
│   ├── inspector.py               Instrucciones del Inspector
│   ├── wrangler.py                Instrucciones del Wrangler
│   └── explorer.py                Instrucciones del Explorer
├── ui/
│   ├── login_page.py              Pantalla de acceso
│   ├── dashboard_page.py          Panel principal y chat
│   └── components/
│       ├── sidebar.py             Selector de agente y cargadores
│       ├── tabs_renderer.py       Pestañas de resultados
│       └── workflow_modal.py      Pop-up del flujo operativo
└── REPORTE_TECNOLOGIAS_FRONTEND.md
```

## Formato de cargas

- Inspector: CSV, JSON, TXT, XLSX, XLS y Parquet.
- Wrangler: MD, Markdown y TXT con el reporte del Inspector.
- Explorer: CSV, JSON, TXT, XLSX, XLS y Parquet con el dataset limpio.
- Scaffolder: no requiere cargar datos.

## Alcance actual

El MVP usa vistas previas de hasta 20 filas o fragmentos de texto para proporcionar contexto a Gemini. No ejecuta automáticamente transformaciones locales ni realiza todavía el almacenamiento físico de los datasets generados. Los artefactos se presentan y pueden descargarse desde la interfaz.

## Seguridad

Antes de un despliegue real:

- No publicar el archivo `.env` ni la API key.
- Reemplazar las credenciales locales por autenticación segura.
- Agregar validación y límites a las cargas.
- Evitar enviar datasets sensibles a servicios externos sin autorización.
