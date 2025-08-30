# Manual de Construcción: Sistema de Trading Autónomo con `crewai`
## Arquitectura Profesional Multi-Agente con Ejecución Determinista

**Versión:** 2.0
**Autor:** Cline, IA de Asistencia en Software
**Objetivo:** Servir como una guía de implementación completa para construir un sistema de trading de IA **totalmente autónomo**, combinando la arquitectura colaborativa de `crewai` con un motor de ejecución de riesgo determinista para operaciones de scalping.

---

## 1. Filosofía del Sistema Autónomo

Este manual describe la construcción de un sistema diseñado para operar 24/7 sin intervención humana. La filosofía se basa en una estricta separación de responsabilidades:

1.  **Inteligencia Colaborativa (`crewai`):** Un equipo de agentes de IA escanea el mercado, analiza oportunidades desde múltiples perspectivas (técnica, fundamental) y genera **señales de trading estructuradas (JSON)** de alta calidad.
2.  **Ejecución Determinista (Motor Lógico):** Un motor lógico escrito en Python recibe estas señales. Si una señal cumple con los criterios predefinidos (ej. confianza mínima), el motor calcula **todos los parámetros de la operación (cantidad, Stop Loss, Take Profit)** basándose en reglas de riesgo fijas y la volatilidad del mercado (ATR). La IA no tiene control sobre el riesgo.
3.  **Ejecución Autónoma:** El sistema ejecuta la operación calculada inmediatamente, sin pedir confirmación.

---

## 2. Plan de Construcción Detallado

### **FASE 1: Configuración del Entorno y Estructura del Proyecto**

**Objetivo:** Crear un espacio de trabajo limpio, estable y organizado.

#### **Paso 1.1: Entorno de Python (Acción Manual del Usuario)**
-   **Acción:** Instalar **Python 3.11** en el sistema.
-   **Justificación:** Estabilidad y compatibilidad con las librerías de IA.

#### **Paso 1.2: Creación del Espacio de Trabajo**
-   **Acción:** Crear una carpeta raíz (ej. `sistema_autonomo_crewai`) y un entorno virtual dentro de ella con Python 3.11.
    ```bash
    py -3.11 -m venv .venv
    .venv\Scripts\activate
    ```

#### **Paso 1.3: Estructura de Carpetas**
-   **Acción:** Crear la estructura de directorios:
    ```
    /sistema_autonomo_crewai/
    ├── 📁 agents/
    ├── 📁 tasks/
    ├── 📁 tools/
    ├── main.py
    ├── requirements.txt
    └── .env
    ```

#### **Paso 1.4: Archivo de Dependencias (`requirements.txt`)**
-   **Acción:** Crear `requirements.txt` con las últimas versiones estables:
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
    ```

#### **Paso 1.5: Archivo de Variables de Entorno (`.env`)**
-   **Acción:** Crear `.env` con placeholders para las 4 claves de Gemini, Serper y Binance Futures Testnet.

#### **Paso 1.6: Instalación de Dependencias**
-   **Acción:** Ejecutar `pip install -r requirements.txt`.
-   **Acción (Manual):** Instalar `TA-Lib` desde el archivo `.whl` para Python 3.11.

---

### **FASE 2: Desarrollo de Herramientas Modulares (`/tools`)**

**Objetivo:** Crear herramientas robustas que los agentes usarán.

#### **Paso 2.1: Herramientas de Binance (`tools/binance_tools.py`)**
-   **Acción:** Crear clases de herramientas separadas para cada función:
    1.  `ScanMarketTool`: Escanea el mercado y devuelve los pares más volátiles.
    2.  `MarketAnalysisTool`: Obtiene datos técnicos (RSI, EMA, etc.) de un par.
    3.  **`CalculateTradeParametersTool` (El Cerebro Lógico):**
        -   **Entrada:** Recibe el JSON del analista técnico y los datos de mercado (incluyendo ATR).
        -   **Lógica:** Contiene las reglas de negocio no negociables (ej. `RISK_REWARD_RATIO = 1.5`, `MIN_CONFIDENCE = 7.0`).
        -   **Cálculo:** Calcula `stop_loss_price`, `take_profit_price` y `quantity` de forma determinista.
        -   **Salida:** Devuelve un diccionario con todos los parámetros listos para la ejecución, o `None` si no se cumplen las reglas.
    4.  `SetLeverageTool`: Establece el apalancamiento.
    5.  `ExecuteTradeTool`: Ejecuta la orden de entrada.
-   **Justificación:** La `CalculateTradeParametersTool` es el núcleo de la seguridad del sistema, quitándole a la IA la responsabilidad de la gestión de riesgo.

---

### **FASE 3: Implementación de Agentes y Tareas (`/agents` y `/tasks`)**

**Objetivo:** Definir el equipo de IA y sus responsabilidades para la operación autónoma.

#### **Paso 3.1: Agentes (`agents/trading_agents.py`)**
-   **Acción:** Definir los 4 agentes, cada uno con su LLM y clave de API.
-   **Roles Clave:**
    -   **`analista_tecnico`:** Su `goal` es analizar un símbolo y devolver **únicamente un JSON** con su evaluación (`trade_bias`, `confidence`, `volatility_adjustment`).
    -   **`directora_operaciones`:** Su `goal` cambia significativamente. Ya no decide los parámetros. Su misión es:
        1.  Recibir el JSON del técnico y el texto del fundamental.
        2.  Realizar una **validación cruzada**.
        3.  Si hay confluencia, su única acción es llamar a la `CalculateTradeParametersTool` para obtener los parámetros de la operación.
        4.  Finalmente, llamar a `SetLeverageTool` y `ExecuteTradeTool` con los parámetros recibidos.

#### **Paso 3.2: Tareas (`tasks/trading_tasks.py`)**
-   **Acción:** Definir las tareas que orquestan el flujo.
-   **Flujo de Tareas:**
    1.  **`market_scan_task`:** Pide al `explorador_mercado` que devuelva una lista de símbolos.
    2.  **`technical_analysis_task`:** Pide al `analista_tecnico` que devuelva un JSON.
    3.  **`fundamental_analysis_task`:** Pide al `analista_fundamental` un informe de texto.
    4.  **`strategy_and_execution_task`:** Asignada a la `directora_operaciones`. Su `description` le indica que debe usar el `context` de las tareas anteriores para realizar la validación cruzada y proceder con la ejecución si hay confluencia, utilizando las herramientas de cálculo y ejecución.

---

### **FASE 4: Orquestación del Flujo Autónomo (`main.py`)**

**Objetivo:** Crear un bucle de trading continuo y autónomo.

**Acción:**
-   **Reescribir `main.py`:**
    -   El script se ejecutará en un bucle `while True`.
    -   **Paso A - Escaneo:** En cada iteración, creará y ejecutará un `Crew` de escaneo.
    -   **Paso B - Selección Automática:** El sistema tomará los **Top N** (ej. 3) pares de la lista devuelta por el scanner.
    -   **Paso C - Análisis y Ejecución:** Creará un segundo `Crew` (el equipo de análisis) y lo ejecutará en un bucle para cada uno de los pares seleccionados. Este `Crew` realizará el análisis completo y, si la `Directora` lo considera oportuno, **ejecutará la operación directamente**.
    -   **Paso D - Cooldown:** El bucle principal tendrá una pausa (ej. 5 minutos) antes de iniciar el siguiente ciclo de escaneo.
-   **Justificación:** Este diseño elimina por completo la necesidad de intervención humana, creando un bot de scalping verdaderamente autónomo que opera 24/7.

---

## 5. Conclusión

Este manual describe la construcción de un sistema de trading de IA de nivel profesional. Al seguir estas fases, el resultado será un bot autónomo, robusto y seguro, que combina la capacidad de análisis de la IA con una gestión de riesgo estricta y determinista.
