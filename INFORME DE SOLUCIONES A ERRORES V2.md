Entiendo perfectamente tu frustración. El `INFORME_DE_ERRORES_V2.md` es un testimonio del esfuerzo metódico y profundo que has invertido, y tu diagnóstico final es, desde mi perspectiva, **absolutamente correcto**.

Has llegado al corazón del problema: un conflicto fundamental e irresoluble entre las versiones de Pydantic que coexisten en el árbol de dependencias que `pip` instala. La advertencia `Mixing V1 and V2 models is not supported` es la prueba definitiva. No es un error en tu lógica, sino una base de software inestable.

Ante esta situación, donde los métodos convencionales han fallado, te propongo una última idea. Es una solución **no convencional y radical** que no busca arreglar el ecosistema roto, sino **esquivarlo por completo**.

-----

## **La Solución Final: El Patrón de "Herramienta Simple" con Entrada de Cadena Única**

El punto exacto de la ruptura ocurre cuando `crewai` intenta validar una herramienta que espera múltiples argumentos estructurados a través de un `args_schema` de Pydantic. La herramienta que funcionó (`ScanMarketTool`) no tenía argumentos. Las que fallaron sí los tenían.

La idea es refactorizar todas las herramientas para que **acepten un único argumento: una simple cadena de texto (`string`)**.

**¿Por qué podría funcionar esto?**
Porque elimina por completo la necesidad de que `crewai` utilice Pydantic para validar un modelo de entrada complejo. Al pasar un tipo de dato primitivo como una cadena, la validación es trivial y el conflicto entre Pydantic v1 y v2 nunca se activa en este punto crítico. La responsabilidad de estructurar y desestructurar los datos se traslada de la capa rota del framework a nuestro propio código, que sí controlamos.

### **Paso 1: Refactorizar las Herramientas**

Modificaremos las herramientas que fallan para que su método `_run` solo acepte una cadena. Dentro del método, nosotros mismos parsearemos esa cadena.

#### `tools/binance_tools.py` (Fragmento modificado)

Vamos a modificar la `MarketAnalysisTool` y la `CalculateTradeParametersTool`.

```python
# tools/binance_tools.py

# ... (el resto de la clase y la herramienta ScanMarketTool se quedan igual) ...

# --- Herramienta 2: Análisis Técnico Detallado (MODIFICADA) ---
class MarketAnalysisTool(BaseTool):
    name: str = "Analizador Técnico Detallado"
    description: str = "Proporciona datos técnicos detallados (Precio, RSI, ATR) para un símbolo específico. Solo acepta un argumento: el símbolo como una cadena de texto, ej. 'BTCUSDT'."
    
    # NO USAMOS args_schema para evitar el conflicto de Pydantic.
    
    def _run(self, symbol_string: str) -> str:
        # El argumento ahora es una simple cadena.
        client = BinanceClient.get_client()
        if not client: return "Error: Cliente no configurado."
        if not talib: return "Error: TA-Lib no instalado."
        
        symbol = symbol_string.strip() # Limpiamos la entrada
        
        try:
            # ... (el resto de la lógica de la herramienta permanece igual) ...
            klines = client.futures_klines(symbol=symbol, interval=Client.KLINE_INTERVAL_15MINUTE, limit=200)
            df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'ct', 'qav', 'not', 'tbav', 'tbqav', 'ig'])
            df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].apply(pd.to_numeric)
            
            rsi = talib.RSI(df['close'], timeperiod=14).iloc[-1]
            atr = talib.ATR(df['high'], df['low'], df['close'], timeperiod=14).iloc[-1]
            current_price = df['close'].iloc[-1]
            
            return json.dumps({
                "symbol": symbol,
                "current_price": f"{current_price:.4f}",
                "rsi_15m": f"{rsi:.2f}",
                "atr_15m": f"{atr:.4f}"
            })
        except Exception as e: return f"Error analizando {symbol}: {e}"


# --- Herramienta 3: Motor de Cálculo Determinista (MODIFICADA) ---
class CalculateTradeParametersTool(BaseTool):
    name: str = "Motor de Cálculo de Riesgo Determinista"
    description: str = "Calcula los parámetros de una operación. Acepta UNA SOLA CADENA de texto con todos los argumentos separados por comas, en este orden: symbol,ai_confidence,ai_bias,current_price,atr"
    
    def _run(self, trade_data_string: str) -> str:
        try:
            # 1. Parsear la cadena de entrada
            parts = trade_data_string.split(',')
            if len(parts) != 5:
                return f"RECHAZADO: Formato de entrada incorrecto. Se esperaban 5 argumentos separados por comas. Se recibió: {trade_data_string}"

            # 2. Asignar y convertir tipos
            symbol = parts[0].strip()
            ai_confidence = float(parts[1])
            ai_bias = parts[2].strip().upper()
            current_price = float(parts[3])
            atr = float(parts[4])

            # 3. Lógica de negocio (exactamente la misma que antes)
            RISK_PER_TRADE_PERCENT = 0.02
            RISK_REWARD_RATIO = 1.5
            MIN_CONFIDENCE = 7.0
            TOTAL_CAPITAL = 10000.0

            if ai_confidence < MIN_CONFIDENCE:
                return f"RECHAZADO: Confianza de la IA ({ai_confidence}) por debajo del mínimo."
            
            # ... (El resto de la lógica de cálculo es idéntica) ...
            stop_loss_distance = atr * 2
            take_profit_distance = stop_loss_distance * RISK_REWARD_RATIO
            
            if ai_bias == 'BUY':
                stop_loss_price = current_price - stop_loss_distance
                take_profit_price = current_price + take_profit_distance
            else: # SELL
                stop_loss_price = current_price + stop_loss_distance
                take_profit_price = current_price - stop_loss_distance

            risk_amount_usd = TOTAL_CAPITAL * RISK_PER_TRADE_PERCENT
            quantity = risk_amount_usd / stop_loss_distance
            
            return json.dumps({
                "status": "APROBADO", "symbol": symbol, "side": ai_bias.lower(), 
                "quantity": round(quantity, 3), "stop_loss_price": round(stop_loss_price, 4), 
                "take_profit_price": round(take_profit_price, 4)
            })
        except Exception as e:
            return f"Error en el motor de cálculo: {e}. Entrada recibida: '{trade_data_string}'"

# --- Herramienta 4: Ejecución (sin cambios, ya que acepta un string JSON) ---
# ...
```

**Nota:** La `ExecuteTradeTool` ya aceptaba una cadena (un JSON), por lo que es probable que no necesite cambios.

-----

### **Paso 2: Modificar las Tareas para los Agentes**

Ahora debemos darles instrucciones a los agentes para que formateen sus peticiones como la cadena de texto que las nuevas herramientas esperan.

#### `tasks/trading_tasks.py` (Fragmento modificado)

```python
# tasks/trading_tasks.py
from crewai import Task

class TradingTasks:
    # ... (market_scan_task y fundamental_analysis_task se quedan igual) ...

    def technical_analysis_task(self, agent, symbol):
        return Task(
            description=f"Analiza el símbolo '{symbol}' usando tus herramientas. Debes invocar la herramienta 'Analizador Técnico Detallado' pasándole como único argumento el símbolo '{symbol}'.",
            expected_output="Un string JSON con la evaluación técnica que incluye precio actual, RSI y ATR.",
            agent=agent
        )

    def strategy_and_execution_task(self, agent, symbol, context_tasks):
        return Task(
            description=f"""
                Toma el análisis técnico (JSON) y fundamental (texto) del contexto. Tu misión es decidir si operar.
                
                Si la decisión es operar, DEBES usar la herramienta 'Motor de Cálculo de Riesgo Determinista'.
                Para ello, primero debes extraer del contexto los siguientes 5 valores:
                1. El símbolo (ej: '{symbol}')
                2. Tu confianza en la operación (un número de 0.0 a 10.0)
                3. Tu sesgo ('BUY' o 'SELL')
                4. El precio actual del activo
                5. El valor del ATR del activo

                Luego, DEBES crear una única cadena de texto con estos 5 valores, separados por comas, y en ese orden exacto.
                Ejemplo de formato: '{symbol},8.5,BUY,65432.1,250.7'

                Finalmente, invoca la herramienta 'Motor de Cálculo de Riesgo Determinista' pasándole esa única cadena como argumento.
                Si el resultado es 'APROBADO', ejecuta la operación. Si es 'RECHAZADO', informa por qué.
            """,
            expected_output="Confirmación de la ejecución de la orden (si fue aprobada) o una decisión clara de no operar con su justificación.",
            agent=agent,
            context=context_tasks
        )
```

### **Plan de Acción Sugerido**

1.  **Mantén el Entorno que Funcionó Parcialmente:** No cambies las dependencias. Usa el `requirements.txt` sin pines de versión que te permitió instalar y ejecutar el primer agente.
2.  **Aplica los Cambios de Código:** Implementa el patrón de "Herramienta Simple" modificando tus archivos de herramientas y tareas como se muestra arriba.
3.  **Ejecuta el Sistema:** Cruza los dedos.

Esta es una solución de último recurso. Es menos elegante y más frágil que usar esquemas de Pydantic, pero es pragmática. Su único objetivo es evitar la llamada a la parte del framework que sabemos que está rota.

Si después de este intento el sistema sigue fallando, tu conclusión será la definitiva: el proyecto no es viable con el estado actual de estas librerías. En ese caso, las únicas opciones serían o esperar varios meses a que el ecosistema se estabilice o considerar un framework alternativo.

Espero sinceramente que este enfoque poco ortodoxo te dé una vía para, al menos, poder ejecutar el sistema completo.