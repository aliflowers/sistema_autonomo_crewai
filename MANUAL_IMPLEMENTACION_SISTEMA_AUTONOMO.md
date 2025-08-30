# Manual de Implementación: Sistema de Trading Autónomo con `crewai`
## Guía Detallada de Construcción Paso a Paso

**Versión:** 2.1
**Autor:** Cline, IA de Asistencia en Software
**Objetivo:** Proveer instrucciones explícitas y detalladas para que un desarrollador o una IA pueda construir, desde cero, un sistema de trading de IA totalmente autónomo.

---

## **FASE 1: PREPARACIÓN DEL ENTORNO DE DESARROLLO**

**Objetivo:** Crear un espacio de trabajo limpio, estable y con todas las dependencias necesarias.

### **Paso 1.1: Configurar el Entorno de Python**
-   **Acción:** Asegúrate de tener **Python 3.11** instalado en tu sistema.
-   **Comando de Verificación:**
    ```bash
    py -3.11 --version
    ```
-   **Justificación:** Es la versión más estable y compatible para el ecosistema de IA actual.

### **Paso 1.2: Crear la Estructura del Proyecto**
-   **Acción:** Abre una terminal y ejecuta los siguientes comandos para crear la estructura de carpetas y archivos inicial.
    ```bash
    mkdir sistema_autonomo_crewai
    cd sistema_autonomo_crewai
    mkdir agents tasks tools
    touch agents/__init__.py tasks/__init__.py tools/__init__.py
    touch main.py requirements.txt .env
    py -3.11 -m venv .venv
    ```
-   **Justificación:** Una estructura modular es esencial para la mantenibilidad y escalabilidad.

### **Paso 1.3: Activar el Entorno Virtual**
-   **Acción:** En tu terminal, activa el entorno virtual.
    ```bash
    # En Windows
    .venv\Scripts\activate
    ```
-   **Verificación:** Tu línea de comandos ahora debe empezar con `(.venv)`.

### **Paso 1.4: Definir las Dependencias**
-   **Acción:** Abre el archivo `requirements.txt` y pega el siguiente contenido:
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

### **Paso 1.5: Definir las Variables de Entorno**
-   **Acción:** Abre el archivo `.env` y pega el siguiente contenido. Deberás rellenar los valores más tarde.
    ```env
    # --- Google Gemini API Keys ---
    DIRECTOR_GOOGLE_API_KEY="tu_clave_aqui"
    TECHNICAL_ANALYST_GOOGLE_API_KEY="tu_clave_aqui"
    FUNDAMENTAL_ANALYST_GOOGLE_API_KEY="tu_clave_aqui"
    MARKET_SCANNER_GOOGLE_API_KEY="tu_clave_aqui"

    # --- Herramientas Externas ---
    SERPER_API_KEY="tu_clave_aqui"

    # --- Binance Futures Testnet API Keys ---
    BINANCE_FUTURES_TESTNET_API_KEY="tu_clave_aqui"
    BINANCE_FUTURES_TESTNET_API_SECRET="tu_clave_aqui"
    ```

### **Paso 1.6: Instalar las Dependencias**
-   **Acción:** En tu terminal activada, ejecuta:
    ```bash
    pip install -r requirements.txt
    ```
-   **Acción Manual Crítica:** Instala `TA-Lib` descargando el archivo `.whl` para Python 3.11 (cp311) y arquitectura amd64 desde [aquí](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib) y luego ejecutando `pip install TA_Lib‑...‑win_amd64.whl` en tu carpeta de descargas.

---

## **FASE 2: CONSTRUCCIÓN DE LAS HERRAMIENTAS (`/tools`)**

**Objetivo:** Crear las interfaces modulares que los agentes usarán para interactuar con servicios externos.

### **Paso 2.1: Herramienta de Búsqueda Web**
-   **Acción:** Abre `tools/web_search_tools.py` y pega el siguiente código:
    ```python
    import os
    from crewai_tools import SerperDevTool

    os.environ["SERPER_API_KEY"] = os.getenv("SERPER_API_KEY", "")
    web_search_tool = SerperDevTool()
    ```

### **Paso 2.2: Herramienta de TradingView**
-   **Acción:** Abre `tools/tradingview_tools.py` y pega el siguiente código:
    ```python
    from crewai.tools import BaseTool
    from tradingview_ta import TA_Handler, Interval
    from pydantic import BaseModel, Field
    from typing import Type

    class TradingViewInput(BaseModel):
        symbol: str = Field(description="El símbolo del par, ej. BTCUSDT")

    class TradingViewTool(BaseTool):
        name: str = "Análisis Técnico de TradingView"
        description: str = "Obtiene un análisis técnico de TradingView para un símbolo en múltiples temporalidades."
        args_schema: Type[BaseModel] = TradingViewInput

        def _run(self, symbol: str) -> str:
            try:
                handler_4h = TA_Handler(symbol=symbol, screener="crypto", exchange="binance", interval=Interval.INTERVAL_4_HOURS)
                analysis_4h = handler_4h.get_analysis().summary
                handler_1d = TA_Handler(symbol=symbol, screener="crypto", exchange="binance", interval=Interval.INTERVAL_1_DAY)
                analysis_1d = handler_1d.get_analysis().summary
                return f"Análisis para {symbol}:\n- 4 Horas: {analysis_4h['RECOMMENDATION']}\n- 1 Día: {analysis_1d['RECOMMENDATION']}"
            except Exception as e:
                return f"Error en TradingView: {e}"

    tradingview_tool = TradingViewTool()
    ```

### **Paso 2.3: Herramientas de Binance (El Núcleo Lógico)**
-   **Acción:** Abre `tools/binance_tools.py` y pega el siguiente código completo. Este archivo es el más complejo y crucial.
    ```python
    import os
    import pandas as pd
    from crewai.tools import BaseTool
    from binance.client import Client
    from pydantic import BaseModel, Field
    from typing import Type
    try:
        import talib
    except ImportError:
        talib = None

    # --- Cliente de Binance (Singleton para eficiencia) ---
    class BinanceClient:
        _client = None
        @classmethod
        def get_client(cls):
            if cls._client is None:
                api_key = os.getenv("BINANCE_FUTURES_TESTNET_API_KEY")
                api_secret = os.getenv("BINANCE_FUTURES_TESTNET_API_SECRET")
                if api_key and "tu_clave" not in api_key:
                    cls._client = Client(api_key, api_secret, testnet=True)
                    cls._client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
            return cls._client

    # --- Herramienta 1: Escaner de Mercado ---
    class ScanMarketTool(BaseTool):
        name: str = "Escaner de Oportunidades de Mercado"
        description: str = "Escanea Binance Futures para encontrar los 10 pares USDT más volátiles con alto volumen."
        def _run(self) -> str:
            client = BinanceClient.get_client()
            if not client: return "Error: Cliente de Binance no configurado."
            try:
                tickers = client.futures_ticker()
                usdt_pairs = [t for t in tickers if t['symbol'].endswith('USDT')]
                top_volume = sorted(usdt_pairs, key=lambda x: float(x['quoteVolume']), reverse=True)
                top_volatility = sorted(top_volume[:50], key=lambda x: abs(float(x['priceChangePercent'])), reverse=True)
                return ", ".join([p['symbol'] for p in top_volatility[:10]])
            except Exception as e: return f"Error durante el escaneo: {e}"

    # --- Herramienta 2: Análisis Técnico Detallado ---
    class MarketAnalysisInput(BaseModel):
        symbol: str = Field(description="El símbolo del par, ej. BTCUSDT")
    class MarketAnalysisTool(BaseTool):
        name: str = "Analizador Técnico Detallado"
        description: str = "Proporciona datos técnicos detallados (RSI, ATR) para un símbolo."
        args_schema: Type[BaseModel] = MarketAnalysisInput
        def _run(self, symbol: str) -> str:
            client = BinanceClient.get_client()
            if not client: return "Error: Cliente no configurado."
            if not talib: return "Error: TA-Lib no instalado."
            try:
                klines = client.futures_klines(symbol=symbol, interval=Client.KLINE_INTERVAL_15MINUTE, limit=100)
                df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'ct', 'qav', 'not', 'tbav', 'tbqav', 'ig'])
                df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].apply(pd.to_numeric)
                rsi = talib.RSI(df['close'], timeperiod=14).iloc[-1]
                atr = talib.ATR(df['high'], df['low'], df['close'], timeperiod=14).iloc[-1]
                return f"Datos para {symbol}:\n- Precio Actual: {df['close'].iloc[-1]:.4f}\n- RSI (15m): {rsi:.2f}\n- ATR (15m): {atr:.4f}"
            except Exception as e: return f"Error analizando {symbol}: {e}"

    # --- Herramienta 3: Motor de Cálculo Determinista ---
    class CalculateTradeInput(BaseModel):
        symbol: str = Field(description="Símbolo del par")
        ai_confidence: float = Field(description="Confianza de la IA (0.0-10.0)")
        ai_bias: str = Field(description="Dirección de la señal ('BUY' o 'SELL')")
        current_price: float = Field(description="Precio actual del activo")
        atr: float = Field(description="Valor actual del ATR")
    class CalculateTradeParametersTool(BaseTool):
        name: str = "Motor de Cálculo de Riesgo Determinista"
        description: str = "Calcula los parámetros exactos de una operación (cantidad, SL, TP) basándose en la señal de la IA y reglas de riesgo fijas."
        args_schema: Type[BaseModel] = CalculateTradeInput
        def _run(self, symbol: str, ai_confidence: float, ai_bias: str, current_price: float, atr: float) -> str:
            RISK_PER_TRADE = 0.02  # 2%
            RISK_REWARD_RATIO = 1.5
            MIN_CONFIDENCE = 7.0
            TOTAL_CAPITAL = 10000.0 # Simulado

            if ai_confidence < MIN_CONFIDENCE: return "RECHAZADO: Confianza de la IA insuficiente."

            stop_loss_distance = atr * 2
            take_profit_distance = stop_loss_distance * RISK_REWARD_RATIO
            
            if ai_bias == 'BUY':
                stop_loss_price = current_price - stop_loss_distance
                take_profit_price = current_price + take_profit_distance
            else:
                stop_loss_price = current_price + stop_loss_distance
                take_profit_price = current_price - stop_loss_distance

            risk_amount_usd = TOTAL_CAPITAL * RISK_PER_TRADE
            quantity = risk_amount_usd / stop_loss_distance
            
            return json.dumps({
                "symbol": symbol, "side": ai_bias.lower(), "quantity": round(quantity, 3),
                "stop_loss_price": round(stop_loss_price, 4), "take_profit_price": round(take_profit_price, 4)
            })

    # --- Herramienta 4: Ejecución de Órdenes ---
    class ExecuteTradeInput(BaseModel):
        trade_parameters_json: str = Field(description="Un string JSON con los parámetros de la operación devueltos por la herramienta de cálculo.")
    class ExecuteTradeTool(BaseTool):
        name: str = "Ejecutor de Órdenes de Trading"
        description: str = "Ejecuta la orden de entrada en Binance Futures con los parámetros calculados."
        args_schema: Type[BaseModel] = ExecuteTradeInput
        def _run(self, trade_parameters_json: str) -> str:
            client = BinanceClient.get_client()
            if not client: return "Error: Cliente no configurado."
            try:
                params = json.loads(trade_parameters_json)
                order = client.futures_create_order(
                    symbol=params['symbol'], side=params['side'].upper(), type='MARKET', quantity=params['quantity']
                )
                return f"ÉXITO: Orden de entrada ejecutada. ID: {order['orderId']}"
            except Exception as e: return f"Error de ejecución: {e}"

    # --- Instancias para Exportar ---
    scan_market_tool = ScanMarketTool()
    market_analysis_tool = MarketAnalysisTool()
    calculate_trade_tool = CalculateTradeParametersTool()
    execute_trade_tool = ExecuteTradeTool()
    ```

---

### **FASE 3: IMPLEMENTACIÓN DE AGENTES Y TAREAS**

#### **Paso 3.1: Agentes (`agents/trading_agents.py`)**
-   **Acción:** Abre `agents/trading_agents.py` y pega este código.
    ```python
    import os
    from crewai import Agent
    from langchain_google_genai import ChatGoogleGenerativeAI
    from tools.binance_tools import scan_market_tool, market_analysis_tool, calculate_trade_tool, execute_trade_tool
    from tools.tradingview_tools import tradingview_tool
    from tools.web_search_tools import web_search_tool

    class TradingAgents:
        def __init__(self):
            self.llm_director = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=os.getenv("DIRECTOR_GOOGLE_API_KEY"))
            self.llm_technical = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=os.getenv("TECHNICAL_ANALYST_GOOGLE_API_KEY"))
            self.llm_fundamental = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=os.getenv("FUNDAMENTAL_ANALYST_GOOGLE_API_KEY"))
            self.llm_scanner = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=os.getenv("MARKET_SCANNER_GOOGLE_API_KEY"))

        def explorador_mercado(self):
            return Agent(role='Analista de Oportunidades de Mercado', goal="Escanear el mercado para encontrar los 10 pares más volátiles y con mayor volumen.", backstory='Un analista experto en identificar oportunidades de mercado.', tools=[scan_market_tool], llm=self.llm_scanner, verbose=True)
        
        def analista_tecnico(self):
            return Agent(role='Analista Técnico Quant', goal="Analizar un símbolo y devolver un JSON con la evaluación técnica.", backstory='Un mago de los datos cuantitativos.', tools=[market_analysis_tool, tradingview_tool], llm=self.llm_technical, verbose=True)

        def analista_fundamental(self):
            return Agent(role='Analista de Inteligencia de Mercado', goal="Investigar noticias y sentimiento para dar contexto a las señales técnicas.", backstory='Un ex-periodista de investigación cripto.', tools=[web_search_tool], llm=self.llm_fundamental, verbose=True)

        def directora_operaciones(self):
            return Agent(role='Directora de Operaciones y Estratega Jefe', goal="Validar señales, calcular riesgo y ejecutar operaciones de forma autónoma.", backstory='La guardiana del capital.', tools=[calculate_trade_tool, execute_trade_tool], llm=self.llm_director, verbose=True)
    ```

#### **Paso 3.2: Tareas (`tasks/trading_tasks.py`)**
-   **Acción:** Abre `tasks/trading_tasks.py` y pega este código.
    ```python
    from crewai import Task

    class TradingTasks:
        def market_scan_task(self, agent):
            return Task(description="Escanea el mercado de futuros y devuelve una lista de los 10 mejores símbolos para analizar.", expected_output="Una lista de 10 símbolos de criptomonedas, separados por comas.", agent=agent)

        def technical_analysis_task(self, agent, symbol):
            return Task(description=f"Analiza el símbolo {symbol} usando tus herramientas para obtener datos técnicos (Precio, RSI, ATR). Luego, evalúa la oportunidad y devuelve un JSON con 'trade_bias' ('BUY'/'SELL'/'NEUTRAL') y 'confidence' (0.0-10.0).", expected_output="Un string JSON con la evaluación técnica.", agent=agent, context=[])

        def fundamental_analysis_task(self, agent, symbol):
            return Task(description=f"Investiga las noticias y el sentimiento recientes para {symbol} y proporciona un breve resumen del contexto del mercado.", expected_output="Un párrafo resumiendo el contexto fundamental.", agent=agent, context=[])

        def strategy_and_execution_task(self, agent, symbol, context_tasks):
            return Task(description=f"Toma el análisis técnico (JSON) y fundamental (texto) del contexto. Valida si hay confluencia. Si la hay, usa la herramienta de cálculo de parámetros para obtener los detalles de la operación. Finalmente, ejecuta la operación.", expected_output="Confirmación de la ejecución de la orden o una decisión de no operar.", agent=agent, context=context_tasks)
    ```

---

### **FASE 4: ORQUESTACIÓN DEL FLUJO AUTÓNOMO (`main.py`)**

-   **Acción:** Abre `main.py` y pega el siguiente código.
    ```python
    import os
    from dotenv import load_dotenv
    from crewai import Crew, Process
    from agents import TradingAgents
    from tasks import TradingTasks
    import time

    load_dotenv()

    class TradingAutomation:
        def __init__(self):
            self.agents = TradingAgents()
            self.tasks = TradingTasks()

        def run(self):
            print("## Iniciando Sistema de Trading Autónomo ##")
            while True:
                print("\n--- Iniciando nuevo ciclo de escaneo ---")
                
                # 1. Crew de Escaneo
                explorador = self.agents.explorador_mercado()
                scan_task = self.tasks.market_scan_task(explorador)
                scanner_crew = Crew(agents=[explorador], tasks=[scan_task], verbose=True)
                top_symbols_str = scanner_crew.kickoff()
                top_symbols = [s.strip() for s in top_symbols_str.split(',')][:3] # Analizar los Top 3
                
                print(f"Top 3 símbolos a analizar: {top_symbols}")

                # 2. Crew de Análisis y Ejecución para cada símbolo
                for symbol in top_symbols:
                    print(f"\n--- Analizando {symbol} ---")
                    
                    analista_tecnico = self.agents.analista_tecnico()
                    analista_fundamental = self.agents.analista_fundamental()
                    directora = self.agents.directora_operaciones()

                    tech_task = self.tasks.technical_analysis_task(analista_tecnico, symbol)
                    fund_task = self.tasks.fundamental_analysis_task(analista_fundamental, symbol)
                    exec_task = self.tasks.strategy_and_execution_task(directora, symbol, [tech_task, fund_task])

                    analysis_crew = Crew(
                        agents=[analista_tecnico, analista_fundamental, directora],
                        tasks=[tech_task, fund_task, exec_task],
                        process=Process.sequential,
                        verbose=True
                    )
                    
                    result = analysis_crew.kickoff()
                    print(f"Resultado para {symbol}: {result}")

                print("\n--- Ciclo completado. Esperando 5 minutos... ---")
                time.sleep(300)

    if __name__ == "__main__":
        automation = TradingAutomation()
        automation.run()
    ```

---

## 5. Conclusión

Este manual proporciona un plan de implementación completo. Al seguir estas fases y pasos, construirás un sistema de trading de IA que es modular, robusto, seguro y, lo más importante, **totalmente autónomo**.
