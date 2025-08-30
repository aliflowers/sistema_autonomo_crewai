# Informe de Errores y Diagnóstico: Sistema de Trading Autónomo con `crewai`

**Fecha:** 2025-08-07
**Objetivo:** Documentar los problemas encontrados durante la construcción de un sistema de trading autónomo siguiendo los manuales `MANUAL_CONSTRUCCION_SISTEMA_HIBRIDO_AUTONOMO.md` y `MANUAL_IMPLEMENTACION_SISTEMA_AUTONOMO.md`.

---

## 1. Resumen del Problema

El sistema no puede ejecutarse debido a un conflicto fundamental e irresoluble entre las versiones de las librerías principales (`crewai`, `langchain-google-genai`, `pydantic`). A pesar de múltiples intentos de depuración y reconfiguración, la aplicación falla al intentar inicializar los agentes de `crewai` con un modelo de Gemini.

---

## 2. Configuración Inicial

El proyecto se construyó siguiendo el manual, con el archivo `requirements.txt` inicial conteniendo las últimas versiones de las siguientes librerías:
```ini
crewai
crewai_tools
python-dotenv
google-generativeai
langchain-google-genai
python-binance
tradingview-ta
pandas
numpy
TA-Lib
loguru
```

---

## 3. Secuencia de Errores y Soluciones Intentadas

A continuación se detalla la cadena de errores encontrados y los pasos tomados para solucionarlos.

### Error #1: `litellm.BadRequestError: LLM Provider NOT provided`
- **Descripción:** Al ejecutar `main.py`, el sistema fallaba porque la capa de `litellm` (usada por `crewai`) no podía identificar a "gemini" como el proveedor a partir del nombre del modelo (`gemini-pro`). La librería `langchain-google-genai` parecía anteponer un prefijo `models/`, resultando en una cadena inválida (`models/gemini-pro`) que `litellm` no podía procesar.
- **Intentos de Solución:**
    1.  **Cambiar nombre del modelo:** Se modificó `gemini-pro` a `gemini/gemini-pro`. El error persistió, pero la cadena inválida cambió a `models/gemini/gemini-pro`.
    2.  **Cambiar a otros modelos:** Se probaron `gemini-1.5-flash-latest` y `gemini-2.5-flash`. El error fue idéntico.
    3.  **Añadir `safety_settings`:** Se añadió configuración de seguridad a la inicialización del LLM, sospechando que un bloqueo de seguridad podría estar emitiendo un error engañoso. Esto derivó en errores de validación de Pydantic, pero no resolvió el problema de fondo.

### Error #2: `litellm.AuthenticationError` (tras refactorización)
- **Descripción:** Para aislar el problema, se refactorizó el código para centralizar la creación del LLM en `main.py`. Esto resolvió el `BadRequestError`, pero causó un nuevo error. El sistema ahora identificaba correctamente a Gemini pero intentaba autenticarse usando un flujo de OpenAI, pidiendo la variable de entorno `OPENAI_API_KEY`.
- **Intentos de Solución:**
    1.  **"Engañar" a `litellm`:** Se estableció la variable de entorno `OPENAI_API_KEY` con el valor de la clave de Google. Esto superó el chequeo inicial, pero resultó en un error `401 Incorrect API key` de los servidores de OpenAI, confirmando que la solicitud se estaba enviando al endpoint incorrecto.

### Error #3: `ImportError` y Ciclo de Errores de Pydantic (tras downgrade)
- **Descripción:** Ante la sospecha de una incompatibilidad de versiones, se fijaron versiones más antiguas en `requirements.txt` (`crewai==0.28.8`, `crewai_tools==0.1.5`).
- **Nuevos Errores:**
    1.  **`ImportError`:** La nueva versión no encontraba `BaseTool` en `crewai.tools`. Se corrigió el `import` a `from crewai_tools import BaseTool`.
    2.  **Ciclo de Errores de Pydantic:** Una vez corregido el `ImportError`, comenzó un ciclo de errores de validación de `pydantic` al definir el `args_schema` de las herramientas personalizadas. Cada solución a un error provocaba el error contrario:
        - Se requería una anotación de tipo.
        - Al añadirla, se quejaba de que el tipo era incorrecto.
        - Al quitarla, se quejaba de que no estaba anotado.
        - Al instanciar la clase, se quejaba de que faltaban campos.
        - Al dar valores por defecto, se quejaba de que el tipo `None` no era válido.

### Error #4: `ResolutionImpossible`
- **Descripción:** Como último recurso, se intentó forzar la instalación de Pydantic v1 (`pydantic<2.0`).
- **Resultado:** `pip` falló con un error `ResolutionImpossible`, confirmando que `crewai` y sus dependencias directas **requieren Pydantic v2 o superior**, haciendo imposible forzar la v1.

---

## 4. Diagnóstico Final

La causa raíz del problema es un **conflicto de dependencias irresoluble** entre las librerías del ecosistema.

-   **`crewai`** (incluso versiones más antiguas como la `0.28.8`) tiene una dependencia estricta de **Pydantic v2.x**.
-   La librería **`langchain-google-genai`** (o una de sus sub-dependencias) en las versiones probadas, exhibe un comportamiento anómalo al interactuar con `crewai`, provocando errores de Pydantic o de identificación del proveedor del LLM.
-   El ciclo de errores de Pydantic sugiere que la forma en que `crewai` valida las herramientas personalizadas choca con la versión de Pydantic que `langchain-google-genai` (o alguna otra dependencia) espera.

En resumen, el conjunto de librerías especificado en el manual de implementación es actualmente inestable y no permite una construcción funcional del proyecto.

## 5. Próximos Pasos Sugeridos

1.  **Buscar un "set" de versiones compatibles:** Investigar en foros o repositorios de `crewai` para encontrar una combinación de versiones de `crewai`, `crewai_tools`, `langchain-google-genai` y `pydantic` que esté confirmada como estable y funcional.
2.  **Alternativa de LLM:** Considerar reemplazar `langchain-google-genai` por otra forma de integrar Gemini, quizás una más directa si `crewai` lo permite, para evitar la capa de LangChain que parece ser una fuente de conflicto.
