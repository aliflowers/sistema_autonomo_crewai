# 🚀 Sistema de Trading Autónomo con IA Multi-Agente v2.0

**Autor:** Cline, IA de Asistencia en Software
**Versión:** 2.0 (Agosto 2025)

## 📋 ÍNDICE

1.  [Filosofía del Sistema](#filosofía-del-sistema)
2.  [Arquitectura Híbrida](#arquitectura-híbrida)
3.  [El Equipo de Agentes de IA](#el-equipo-de-agentes-de-ia)
4.  [Flujo de Operación Detallado](#flujo-de-operación-detallado)
5.  [Características Avanzadas](#características-avanzadas)
6.  [Stack Tecnológico](#stack-tecnológico)
7.  [Hoja de Ruta Futura: Machine Learning](#hoja-de-ruta-futura-machine-learning)

---

## 1. Filosofía del Sistema

Este sistema está diseñado bajo una filosofía de **separación estricta de responsabilidades** para maximizar la seguridad y la eficiencia, combinando la inteligencia adaptativa de la IA con la robustez del código determinista.

-   **Inteligencia (La IA):** Propone y analiza. Es el "qué" y el "porqué".
-   **Lógica (El Código):** Valida y ejecuta. Es el "cómo" y el "cuánto".

La IA nunca tiene control directo sobre el riesgo o la ejecución final. Actúa como un equipo de analistas de élite cuyo consejo es evaluado por un gestor de riesgo de hierro (el código).

---

## 2. Arquitectura Híbrida

El sistema opera bajo una arquitectura de dos capas principales:

**Capa 1: Detector Algorítmico (Bajo Costo, Alta Frecuencia)**
-   Un bucle de monitoreo constante, escrito en Python, que vigila una `watchlist` de símbolos.
-   Utiliza funciones de análisis técnico ligeras (`TA-Lib`) para detectar señales de entrada predefinidas (triggers), como condiciones de RSI extremo.
-   **No utiliza la API de Gemini.** Su función es ser un filtro eficiente para no desperdiciar recursos de IA.

**Capa 2: Crew de Análisis Profundo (Alto Costo, Baja Frecuencia)**
-   Solo se activa cuando el detector algorítmico encuentra una señal prometedora.
-   Despliega un equipo de agentes de IA (`crewai`) para realizar un análisis 360° de la oportunidad.
-   **Utiliza intensivamente la API de Gemini** para el razonamiento complejo.

---

## 3. El Equipo de Agentes de IA

El corazón del sistema es un `Crew` compuesto por cuatro agentes especializados, cada uno con una personalidad y un conjunto de herramientas definidos.

### **1. 🕵️‍♂️ Kairos, el Vigía del Mercado**
-   **Rol:** Radar del sistema.
-   **Objetivo:** Escanear el mercado para encontrar los activos más "calientes" (alta volatilidad y volumen) y que estén confirmados como "TRADING".
-   **Personalidad:** Un veterano que detecta dónde está la acción, sin entrar en detalles.

### **2. 📈 Orion, el Cartógrafo Cuántico**
-   **Rol:** Analista Técnico Principal.
-   **Objetivo:** Producir un análisis técnico completo y accionable en formato JSON.
-   **Personalidad:** Un analista cuantitativo puro. Su mundo son los datos (RSI, ATR, Puntos Pivote). Ignora las noticias y se comunica a través de datos estructurados.

### **3. 🌍 Vesper, la Oráculo de Noticias**
-   **Rol:** Analista Fundamental y de Sentimiento.
-   **Objetivo:** Proveer el contexto narrativo detrás de los movimientos de precio.
-   **Personalidad:** Una ex-periodista de investigación que conecta noticias, sentimiento en redes y eventos macroeconómicos para responder: "¿Por qué se está moviendo el precio?".

### **4. 👑 Nyx, la Estratega del Riesgo**
-   **Rol:** Directora de Operaciones y Decisión Final.
-   **Objetivo:** Sintetizar los informes de Orion y Vesper, buscar confluencia y tomar la decisión final de operar o no, siempre priorizando el riesgo.
-   **Personalidad:** La guardiana del capital. Pragmática, disciplinada y decisiva. No realiza análisis propios, sino que juzga la calidad de los análisis de su equipo.

---

## 4. Flujo de Operación Detallado

1.  **Inicio:** El usuario elige el modo (Manual o Automático), el idioma de los logs y si desea incluir el análisis fundamental.
2.  **Población de Watchlist (Modo Auto):** El sistema realiza un escaneo inicial con `Kairos` para crear una `watchlist` de hasta 10 símbolos.
3.  **Bucle de Monitoreo (Modo Auto):** El sistema entra en un bucle. Cada 60 segundos, el **detector algorítmico** revisa todos los símbolos de la `watchlist` en busca de una señal de RSI extremo.
4.  **Activación del Crew:** Si se detecta una señal, se activa el `Crew` de análisis profundo para ese símbolo.
5.  **Análisis Técnico (Orion):** Calcula RSI, ATR, Puntos Pivote Diarios y sugiere un `trade_bias` y un `suggested_rr_ratio`.
6.  **Análisis Fundamental (Vesper - Opcional):** Investiga noticias y sentimiento.
7.  **Decisión Estratégica (Nyx):** Recibe los informes. Evalúa la confluencia. Si la confianza es >= 6.0 y la señal es clara, procede. Si no, usa la `NoOpTool` para descartar la operación de forma segura.
8.  **Cálculo de Riesgo:** Nyx pasa los 6 parámetros clave a la `CalculateTradeParametersTool`. Esta herramienta valida el `suggested_rr_ratio` contra los límites (1.5-3.0) y calcula la cantidad, Stop Loss y Take Profit.
9.  **Ejecución:** Nyx pasa los parámetros finales a la `ExecuteTradeTool`, que envía el lote de órdenes a Binance.
10. **Registro:** La decisión se registra en el módulo de estadísticas.
11. **Refresco de Watchlist (Modo Auto):** Cada 30 minutos, `Kairos` se activa de nuevo para añadir nuevos símbolos prometedores a la `watchlist`.

---

## 5. Características Avanzadas

-   **Gestión de Órdenes Profesional:** Las operaciones se envían como un lote que incluye la entrada, el Stop Loss y el Take Profit, asegurando que ninguna posición quede desprotegida.
-   **Take Profit Dinámico:** El sistema adapta sus objetivos de ganancia a la volatilidad del mercado, sugeridos por la IA pero siempre dentro de límites de riesgo seguros (RR Ratio 1.5-3.0).
-   **Análisis de Soportes y Resistencias:** El uso de Puntos Pivote Diarios le da a los agentes un mapa de los niveles clave del día para tomar decisiones más informadas.
-   **Control del Usuario:** Menús interactivos para controlar el modo de operación, la `watchlist` y la profundidad del análisis (con o sin análisis fundamental).
-   **Reportes de Sesión:** Al finalizar, se genera un informe estadístico detallado con métricas de rendimiento para evaluar la eficacia del sistema.

---

## 6. Stack Tecnológico

-   **Lenguaje:** Python 3.11
-   **Framework de Agentes:** `crewai`, `crewai-tools`
-   **IA Generativa:** `google-generativeai` (para Gemini 1.5 Flash)
-   **Conectividad de Exchange:** `python-binance`
-   **Análisis Técnico:** `TA-Lib`, `pandas`, `numpy`
-   **Utilidades:** `python-dotenv`, `loguru`

---

## 7. Hoja de Ruta Futura: Machine Learning

La siguiente gran evolución del sistema es la integración de un **Agente Cuantitativo** basado en Machine Learning, siguiendo una arquitectura híbrida.

### **7.1. Etapa 1: Filtro Predictivo (XGBoost)**
-   **Objetivo:** Reemplazar el simple detector de RSI por un modelo predictivo mucho más potente.
-   **Proceso:** Se entrenará un modelo **XGBoost** con años de datos históricos de Binance. Su función no será operar, sino predecir la **probabilidad** de que un activo realice un movimiento rentable en un corto período. Solo las señales que superen un alto umbral de probabilidad (ej. >75%) activarán al `Crew` de agentes.

### **7.2. Etapa 2: Agente de Ejecución (Aprendizaje por Refuerzo)**
-   **Objetivo:** Crear un agente especializado en la microgestión óptima de las operaciones.
-   **Proceso:** Se entrenará un agente de **Aprendizaje por Refuerzo (RL)** en un entorno de mercado simulado. Este agente aprenderá, a través de millones de operaciones de prueba y error, la política ideal para gestionar un trade una vez abierto: cuándo mover el Stop Loss, cuándo tomar ganancias parciales, etc.

### **7.3. Requisitos y Viabilidad**
-   **Datos:** Los datos históricos se obtendrán y procesarán usando la API de Binance.
-   **Infraestructura:** El entrenamiento, aunque intensivo, es **viable en una PC de gama alta**, gracias a la eficiencia de XGBoost en CPU y a la capacidad de **"checkpointing"** para pausar y reanudar los largos entrenamientos de RL.
