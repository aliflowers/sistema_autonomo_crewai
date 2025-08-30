# 📘 GUÍA COMPLETA DE CONFIGURACIÓN DE CREWAI

## 📋 ÍNDICE

1. [Introducción](#introducción)
2. [Requisitos del Sistema](#requisitos-del-sistema)
3. [Configuración del Entorno Virtual](#configuración-del-entorno-virtual)
4. [Instalación de Dependencias](#instalación-de-dependencias)
5. [Configuración de Variables de Entorno](#configuración-de-variables-de-entorno)
6. [Estructura del Proyecto](#estructura-del-proyecto)
7. [Configuración de Agentes](#configuración-de-agentes)
8. [Configuración de Tareas](#configuración-de-tareas)
9. [Configuración de Herramientas](#configuración-de-herramientas)
10. [Resolución de Problemas Comunes](#resolución-de-problemas-comunes)
11. [Buenas Prácticas](#buenas-prácticas)
12. [Ejemplo Completo de Implementación](#ejemplo-completo-de-implementación)

---

## 🎯 INTRODUCCIÓN

Esta guía proporciona instrucciones detalladas para configurar un entorno de desarrollo funcional con **CrewAI**, un framework avanzado para crear sistemas multi-agente de inteligencia artificial. La configuración descrita aquí es aplicable a cualquier proyecto CrewAI, no solo a sistemas de trading.

### **¿Qué es CrewAI?**
CrewAI es un framework que permite crear equipos de agentes de IA que colaboran para resolver tareas complejas. Cada agente tiene roles específicos, habilidades y herramientas para realizar su trabajo.

### **Componentes Principales:**
- **Agentes**: Entidades con roles y habilidades específicas
- **Tareas**: Trabajo que los agentes deben realizar
- **Herramientas**: Funcionalidades que los agentes pueden usar
- **Crew**: Equipo que orquesta agentes y tareas

---

## 💻 REQUISITOS DEL SISTEMA

### **Versiones de Python Recomendadas:**
```bash
# Python 3.11 (más estable y compatible)
Python 3.11.0 o superior

# Verificar versión instalada
python --version
# o
py -3.11 --version
```

### **Sistema Operativo:**
- **Windows 10/11** (con PowerShell recomendado)
- **macOS** (10.15 o superior)
- **Linux** (Ubuntu 20.04+, CentOS 8+, etc.)

### **Dependencias del Sistema:**
- **Compilador C/C++** (para librerías como TA-Lib)
- **Git** (opcional, para control de versiones)
- **Visual Studio Code** o editor similar (recomendado)

---

## 🛠️ CONFIGURACIÓN DEL ENTORNO VIRTUAL

### **Paso 1: Crear la Estructura del Proyecto**
```bash
# Crear directorio del proyecto
mkdir mi_proyecto_crewai
cd mi_proyecto_crewai

# Crear estructura de directorios
mkdir agents tasks tools utils
touch agents/__init__.py tasks/__init__.py tools/__init__.py utils/__init__.py

# Crear archivos principales
touch main.py requirements.txt .env

# Crear entorno virtual
python -m venv .venv
# o para Python 3.11 específicamente
py -3.11 -m venv .venv
```

### **Paso 2: Activar el Entorno Virtual**
```bash
# Windows (PowerShell recomendado)
.venv\Scripts\Activate.ps1
# o en CMD
.venv\Scripts\activate.bat

# macOS/Linux
source .venv/bin/activate

# Verificar activación (debe mostrar .venv al inicio)
```

---

## 📦 INSTALACIÓN DE DEPENDENCIAS

### **Paso 1: Definir Dependencias Básicas**
Editar `requirements.txt`:
```ini
# Core de CrewAI
crewai==0.35.8
crewai-tools==0.3.0

# Manejo de variables de entorno
python-dotenv==1.0.0

# LLMs (ejemplo con Google Gemini)
google-generativeai==0.3.2
langchain-google-genai==0.1.0

# Análisis de datos (opcional pero común)
pandas==2.1.4
numpy==1.24.3

# Logging avanzado
loguru==0.7.2

# Librerías específicas según necesidades
# python-binance==1.0.17  # Para trading
# tradingview-ta==3.2.10  # Para análisis técnico
# TA-Lib==0.4.28         # Para indicadores técnicos
```

### **Paso 2: Instalar Dependencias**
```bash
# Asegurarse de que el entorno virtual está activo
pip install --upgrade pip
pip install -r requirements.txt
```

### **Paso 3: Instalación de Librerías Especiales**

#### **Instalación de TA-Lib (Windows):**
```bash
# 1. Descargar desde: https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib
# 2. Buscar archivo para Python 3.11 y arquitectura amd64
# 3. Instalar con pip:
pip install TA_Lib‑0.4.28‑cp311‑cp311‑win_amd64.whl
```

#### **Instalación de TA-Lib (macOS/Linux):**
```bash
# macOS con Homebrew
brew install ta-lib

# Ubuntu/Debian
sudo apt-get update
sudo apt-get install build-essential wget
wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
tar -xzf ta-lib-0.4.0-src.tar.gz
cd ta-lib/
./configure --prefix=/usr
make
sudo make install
pip install TA-Lib
```

---

## ⚙️ CONFIGURACIÓN DE VARIABLES DE ENTORNO

### **Estructura del Archivo .env**
```env
# === CONFIGURACIÓN DE LLMs ===
# Google Gemini API Keys (uno por agente para mejor control)
GEMINI_API_KEY="tu_api_key_aqui"
# o separados por agente:
# DIRECTOR_GOOGLE_API_KEY="api_key_director"
# TECHNICAL_ANALYST_GOOGLE_API_KEY="api_key_analista_tecnico"

# === HERRAMIENTAS EXTERNAS ===
# API Keys para herramientas de búsqueda
SERPER_API_KEY="tu_serper_api_key_aqui"

# === CONFIGURACIÓN DE SERVICIOS EXTERNOS ===
# Ejemplo para Binance (si se usa)
BINANCE_API_KEY="tu_binance_api_key_aqui"
BINANCE_SECRET_KEY="tu_binance_secret_key_aqui"

# === CONFIGURACIÓN DEL SISTEMA ===
# Desactivar telemetría de CrewAI
CREWAI_TELEMETRY_ENABLED=false

# Configuración de logging
LOG_LEVEL=INFO
```

### **Cargar Variables en Python:**
```python
# main.py o archivo principal
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Acceder a las variables
api_key = os.getenv("GEMINI_API_KEY")
```

---

## 📁 ESTRUCTURA DEL PROYECTO

### **Organización Recomendada:**
```
mi_proyecto_crewai/
├── 📁 agents/                 # Definición de agentes
│   ├── __init__.py
│   └── trading_agents.py      # Ejemplo específico
├── 📁 tasks/                  # Definición de tareas
│   ├── __init__.py
│   └── trading_tasks.py       # Ejemplo específico
├── 📁 tools/                  # Herramientas personalizadas
│   ├── __init__.py
│   ├── binance_tools.py       # Ejemplo específico
│   ├── web_search_tools.py    # Herramientas web
│   └── strategy_tools.py      # Herramientas de estrategia
├── 📁 utils/                  # Utilidades y helpers
│   ├── __init__.py
│   └── statistics.py          # Ejemplo de utilidades
├── 📁 logs/                   # Directorio para logs (opcional)
├── 📁 data/                   # Datos persistentes (opcional)
├── main.py                    # Punto de entrada principal
├── requirements.txt           # Dependencias del proyecto
├── .env                       # Variables de entorno
├── .gitignore                 # Archivos a ignorar en Git
└── README.md                  # Documentación del proyecto
```

### **Patrones de Nomenclatura:**
- **Archivos**: `snake_case.py`
- **Clases**: `PascalCase`
- **Funciones**: `snake_case`
- **Variables**: `snake_case`
- **Constantes**: `UPPER_SNAKE_CASE`

---

## 🤖 CONFIGURACIÓN DE AGENTES

### **Estructura Básica de un Agente:**
```python
# agents/trading_agents.py
import os
from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.binance_tools import scan_market_tool, market_analysis_tool

# Configurar LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash-latest",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

class TradingAgents:
    def explorador_mercado(self):
        return Agent(
            role='Explorador del Mercado',
            goal="Identificar oportunidades en el mercado",
            backstory="""Eres un experto en análisis de mercado...""",
            tools=[scan_market_tool],
            llm=llm,
            verbose=True,
            allow_delegation=False
        )
    
    def analista_tecnico(self):
        return Agent(
            role='Analista Técnico',
            goal="Realizar análisis técnico detallado",
            backstory="""Eres un analista cuantitativo...""",
            tools=[market_analysis_tool],
            llm=llm,
            verbose=True,
            allow_delegation=False
        )
```

### **Parámetros Importantes de Agentes:**
- **`role`**: Rol específico del agente
- **`goal`**: Objetivo claro y medible
- **`backstory`**: Contexto y personalidad del agente
- **`tools`**: Lista de herramientas disponibles
- **`llm`**: Modelo de lenguaje a usar
- **`verbose`**: Mostrar logs detallados
- **`allow_delegation`**: Permitir delegar tareas a otros agentes

---

## 📋 CONFIGURACIÓN DE TAREAS

### **Estructura Básica de una Tarea:**
```python
# tasks/trading_tasks.py
from crewai import Task

class TradingTasks:
    def market_scan_task(self, agent, language="Español"):
        return Task(
            description=f"Escanea el mercado y devuelve 10 símbolos. Razona en {language}.",
            expected_output="Lista de 10 símbolos separados por comas",
            agent=agent
        )

    def technical_analysis_task(self, agent, symbol, language="Español"):
        return Task(
            description=f"""
                Analiza {symbol} usando herramientas técnicas.
                Devuelve un JSON con análisis técnico.
                Razona en {language}.
            """,
            expected_output="JSON con análisis técnico",
            agent=agent
        )
```

### **Parámetros Importantes de Tareas:**
- **`description`**: Descripción detallada de la tarea
- **`expected_output`**: Formato esperado del resultado
- **`agent`**: Agente responsable de la tarea
- **`context`**: Tareas previas que proporcionan contexto
- **`async_execution`**: Ejecución asíncrona (opcional)

---

## 🔧 CONFIGURACIÓN DE HERRAMIENTAS

### **Herramientas Personalizadas con BaseTool:**
```python
# tools/binance_tools.py
from crewai_tools import BaseTool
import json

class MarketAnalysisTool(BaseTool):
    name: str = "Analizador Técnico Detallado"
    description: str = "Proporciona datos técnicos para un símbolo"
    
    def _run(self, symbol_string: str) -> str:
        symbol = symbol_string.strip()
        try:
            # Lógica de análisis
            data = self._analyze_market(symbol)
            return json.dumps(data)
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _analyze_market(self, symbol):
        # Implementación del análisis
        return {
            "symbol": symbol,
            "price": 100.0,
            "rsi": 50.0
        }

# Instancia para exportar
market_analysis_tool = MarketAnalysisTool()
```

### **Herramientas de Terceros:**
```python
# tools/web_search_tools.py
import os
from crewai_tools import SerperDevTool

# Configurar API key
os.environ["SERPER_API_KEY"] = os.getenv("SERPER_API_KEY", "")
web_search_tool = SerperDevTool()
```

### **Buenas Prácticas para Herramientas:**
- Usar entrada de texto simple para evitar problemas de validación
- Manejar errores de forma robusta
- Devolver resultados en formatos estándar (JSON)
- Documentar claramente la descripción y uso

---

## 🚨 RESOLUCIÓN DE PROBLEMAS COMUNES

### **1. Conflictos de Dependencias**
```bash
# Problema común: Pydantic v1 vs v2
# Solución: Usar versiones específicas compatibles
crewai==0.35.8
crewai-tools==0.3.0
pydantic==2.5.2
```

### **2. Errores de Autenticación**
```python
# Verificar que las API keys están correctamente configuradas
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key or "tu_clave" in api_key:
    raise ValueError("API key no configurada correctamente")
```

### **3. Problemas con TA-Lib**
```bash
# Error: "TA-Lib not installed"
# Solución: Instalar librería C++ subyacente + paquete Python
# En Windows: Descargar .whl y pip install
# En macOS/Linux: Instalar desde source
```

### **4. Import Errors**
```python
# Usar try/except para dependencias opcionales
try:
    import talib
except ImportError:
    talib = None

if not talib:
    return "Error: TA-Lib no instalado"
```

### **5. Problemas de Rate Limiting**
```python
# Implementar retry logic con backoff
import time
from functools import wraps

def retry_with_backoff(max_retries=3, backoff_factor=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    wait_time = backoff_factor * (2 ** attempt)
                    time.sleep(wait_time)
        return wrapper
    return decorator
```

---

## ✅ BUENAS PRÁCTICAS

### **1. Manejo de Errores Robusto**
```python
class SafeMarketAnalysisTool(BaseTool):
    def _run(self, symbol_string: str) -> str:
        try:
            symbol = symbol_string.strip().upper()
            if not symbol:
                return json.dumps({"error": "Símbolo vacío"})
            
            result = self._analyze_market(symbol)
            return json.dumps(result)
        except ValueError as e:
            return json.dumps({"error": f"Valor inválido: {str(e)}"})
        except ConnectionError as e:
            return json.dumps({"error": f"Error de conexión: {str(e)}"})
        except Exception as e:
            return json.dumps({"error": f"Error desconocido: {str(e)}"})
```

### **2. Logging y Monitoreo**
```python
from loguru import logger

# Configurar logging
logger.add("logs/trading.log", rotation="1 day", retention="30 days")
logger.add("logs/errors.log", level="ERROR", rotation="1 week")

class TradingAgents:
    def explorador_mercado(self):
        logger.info("Creando agente Explorador del Mercado")
        return Agent(
            # ... configuración
        )
```

### **3. Configuración Segura**
```python
# .env.example (para compartir sin keys reales)
# GEMINI_API_KEY="tu_api_key_aqui"
# SERPER_API_KEY="tu_serper_api_key_aqui"
# CREWAI_TELEMETRY_ENABLED=false

# .gitignore
.env
*.log
__pycache__/
*.pyc
```

### **4. Validación de Entradas**
```python
def validate_symbol(symbol: str) -> bool:
    """Validar que el símbolo tenga formato correcto"""
    if not symbol or not isinstance(symbol, str):
        return False
    # Añadir validaciones específicas según necesidades
    return True
```

### **5. Gestión de Recursos**
```python
# Singleton pattern para clientes API
class BinanceClient:
    _client = None
    @classmethod
    def get_client(cls):
        if cls._client is None:
            # Crear cliente solo una vez
            cls._client = Client(api_key, api_secret)
        return cls._client
```

---

## 🚀 EJEMPLO COMPLETO DE IMPLEMENTACIÓN

### **main.py - Punto de Entrada:**
```python
import os
import time
from dotenv import load_dotenv
from crewai import Crew, Process
from agents.trading_agents import TradingAgents
from tasks.trading_tasks import TradingTasks

load_dotenv()

class TradingAutomation:
    def __init__(self):
        self.agents = TradingAgents()
        self.tasks = TradingTasks()

    def run(self):
        print("## Iniciando Sistema de Trading Autónomo ##")
        
        # Crear agentes
        explorador = self.agents.explorador_mercado()
        analista_tecnico = self.agents.analista_tecnico()
        
        # Crear tareas
        scan_task = self.tasks.market_scan_task(explorador, "Español")
        tech_task = self.tasks.technical_analysis_task(
            analista_tecnico, "BTCUSDT", "Español"
        )
        
        # Crear crew
        analysis_crew = Crew(
            agents=[explorador, analista_tecnico],
            tasks=[scan_task, tech_task],
            process=Process.sequential,
            verbose=2
        )
        
        # Ejecutar
        result = analysis_crew.kickoff()
        print(f"Resultado: {result}")

if __name__ == "__main__":
    automation = TradingAutomation()
    automation.run()
```

### **Ejecución del Sistema:**
```bash
# Asegurarse de que el entorno está activo
source .venv/bin/activate  # o .venv\Scripts\activate en Windows

# Ejecutar el sistema
python main.py
```

---

## 📚 CONCLUSIÓN

Esta guía proporciona una base sólida para configurar cualquier proyecto CrewAI. Los puntos clave son:

1. **Entorno aislado**: Usar entornos virtuales
2. **Dependencias controladas**: Versiones específicas compatibles
3. **Configuración segura**: Variables de entorno y .gitignore
4. **Estructura modular**: Organización clara de agentes, tareas y herramientas
5. **Manejo robusto de errores**: Validación y logging apropiados
6. **Buenas prácticas**: Código mantenible y escalable

Con esta configuración, puedes crear sistemas multi-agente potentes y confiables que aprovechen al máximo las capacidades de CrewAI.

---

**© 2025 Guía de Configuración CrewAI - Documentación Técnica**
