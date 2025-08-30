# tasks/trading_tasks.py
from crewai import Task

class TradingTasks:
    def market_scan_task(self, agent, language):
        return Task(
            description=f"Escanea el mercado de futuros para identificar los 10 símbolos USDT con mayor potencial de movimiento (volatilidad y volumen). Tu respuesta final debe ser una única cadena de texto con los símbolos separados por comas. Razona y responde en {language}.",
            expected_output="Una cadena de texto con 10 símbolos, separados por comas.",
            agent=agent
        )

    def technical_analysis_task(self, agent, symbol, language):
        return Task(
            description=f"""
                Realiza un análisis técnico exhaustivo y robusto para '{symbol}'. Sigue este protocolo:

                1.  **Análisis Principal:** Usa la herramienta 'Analizador Técnico Detallado' para obtener los datos.
                2.  **Validación de Calidad:** Revisa el JSON de respuesta. Si contiene un campo 'error', significa que los datos no son fiables.
                3.  **Acción:**
                    - **Si hay un error o el ATR es 0:** Tu análisis ha concluido. Tu respuesta final DEBE ser un JSON con `trade_bias` como 'NEUTRAL', `confidence` como 0.0, y un campo `error` explicando el problema.
                    - **Si los datos son fiables:** Procede a formular tu plan de trading (sesgo, confianza, ratio RR sugerido) basado en el RSI, ATR y la proximidad a los Puntos Pivote.
                
                Tu respuesta final siempre debe ser un único bloque de código JSON.
                **IMPORTANTE:** Realiza todo tu razonamiento y tu respuesta final en {language}.
            """,
            expected_output="Un único bloque de código JSON con tu análisis técnico, que debe incluir un campo 'error' si los datos no son fiables.",
            agent=agent
        )

    def fundamental_analysis_task(self, agent, symbol, language):
        return Task(
            description=f"""
                Realiza un análisis de inteligencia de mercado para '{symbol}'.
                1.  Busca noticias relevantes de las últimas 48 horas.
                2.  Investiga el sentimiento general del mercado.
                3.  Escribe un resumen conciso (máximo 4 frases) respondiendo: '¿Existe alguna narrativa fundamental que apoye o contradiga una operación a corto plazo para {symbol}?'
                **IMPORTANTE:** Realiza todo tu razonamiento y tu respuesta final en {language}.
            """,
            expected_output="Un párrafo de síntesis sobre el contexto fundamental del mercado.",
            agent=agent
        )

    def strategy_and_execution_task(self, agent, symbol, language, context_tasks):
        return Task(
            description=f"""
                Tu misión como estratega de riesgo es tomar la decisión final para '{symbol}', utilizando el contexto de los análisis previos.

                1.  **Analiza Confluencia:** Evalúa si el análisis fundamental (si está disponible) apoya la señal del análisis técnico. Un análisis técnico con un campo 'error' debe ser tratado con extrema precaución.
                2.  **Toma una Decisión:** Establece tu confianza final (0.0-10.0) y tu sesgo ('BUY'/'SELL').
                3.  **Actúa:**
                    - **SI DECIDES OPERAR (confianza >= 6.0 y hay confluencia):** Extrae los 6 valores necesarios del contexto (`symbol`, tu `confianza`, tu `sesgo`, `current_price`, `atr_15m`, `suggested_rr_ratio`) y úsalos con la herramienta 'Motor de Cálculo de Riesgo Determinista'. Si es 'APROBADO', extrae los 5 valores de la orden y úsalos con la herramienta 'Ejecutor de Órdenes de Trading'.
                    - **SI DECIDES NO OPERAR:** Usa la herramienta 'Finalizar sin Operar' con una razón clara.
                
                **IMPORTANTE:** Realiza todo tu razonamiento y tu respuesta final en {language}.
            """,
            expected_output="Una confirmación de la ejecución de la orden simulada con SL/TP, o un mensaje justificado de no operar.",
            agent=agent,
            context=context_tasks
        )

    def strategy_and_execution_task_no_fundamental(self, agent, symbol, language, context_tasks):
        return Task(
            description=f"""
                Tu misión como estratega de riesgo es tomar la decisión final para '{symbol}', basándote únicamente en la calidad del análisis técnico proporcionado en el contexto.

                1.  **Analiza la Señal Técnica:** Revisa el JSON del análisis técnico. Si contiene un campo 'error' o si la confianza es demasiado baja (menor a 6.0), decide no operar.
                2.  **Actúa:**
                    - **SI DECIDES OPERAR:** Extrae los 6 valores necesarios del contexto (`symbol`, `confidence`, `trade_bias`, `current_price`, `atr_15m`, `suggested_rr_ratio`) y úsalos con la herramienta 'Motor de Cálculo de Riesgo Determinista'. Si es 'APROBADO', ejecuta la operación.
                    - **SI DECIDES NO OPERAR:** Usa la herramienta 'Finalizar sin Operar' con una razón clara.
                
                **IMPORTANTE:** Realiza todo tu razonamiento y tu respuesta final en {language}.
            """,
            expected_output="Una confirmación de la ejecución de la orden simulada con SL/TP, o un mensaje justificado de no operar.",
            agent=agent,
            context=context_tasks
        )
