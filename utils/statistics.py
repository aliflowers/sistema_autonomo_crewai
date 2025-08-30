# utils/statistics.py
import time
import pandas as pd

class SessionStats:
    def __init__(self):
        self.start_time = time.time()
        self.decisions_log = []
        self.trades_executed = 0
        self.trades_rejected = 0
        self.pnl_history = [0] # Start with 0 initial PNL

    def record_decision(self, decision_data):
        """Records a single trading decision."""
        self.decisions_log.append(decision_data)
        if decision_data.get("decision") == "EJECUTADA":
            self.trades_executed += 1
            # En un sistema real, el PNL se actualizaría con datos de mercado.
            # Aquí simulamos un resultado aleatorio para la demostración.
            import random
            pnl = (random.random() - 0.45) * 100 # PNL simulado entre -45 y +55 USD
            self.pnl_history.append(self.pnl_history[-1] + pnl)
            decision_data['pnl'] = pnl
        else:
            self.trades_rejected += 1

    def display_report(self):
        """Displays a comprehensive performance report at the end of the session."""
        end_time = time.time()
        duration_minutes = (end_time - self.start_time) / 60
        
        print("\n\n--- INFORME DE SESIÓN DE TRADING ---")
        print("="*40)
        print(f"Duración de la Sesión: {duration_minutes:.2f} minutos")
        
        if not self.decisions_log:
            print("No se tomaron decisiones en esta sesión.")
            return

        df = pd.DataFrame(self.decisions_log)
        
        print("\n--- RESUMEN DE ACTIVIDAD ---")
        print(f"Símbolos Analizados: {df['symbol'].nunique()}")
        print(f"Decisiones Totales: {len(df)}")
        print(f"  - Operaciones Ejecutadas: {self.trades_executed}")
        print(f"  - Operaciones Rechazadas: {self.trades_rejected}")

        executed_trades = df[df['decision'] == 'EJECUTADA']
        if not executed_trades.empty:
            pnl_total = executed_trades['pnl'].sum()
            ganadoras = executed_trades[executed_trades['pnl'] > 0]
            perdedoras = executed_trades[executed_trades['pnl'] < 0]
            
            win_rate = (len(ganadoras) / len(executed_trades)) * 100 if len(executed_trades) > 0 else 0
            ganancia_bruta = ganadoras['pnl'].sum()
            perdida_bruta = abs(perdedoras['pnl'].sum())
            profit_factor = ganancia_bruta / perdida_bruta if perdida_bruta > 0 else float('inf')
            
            print("\n--- MÉTRICAS DE RENDIMIENTO (PNL SIMULADO) ---")
            print(f"PNL Total: ${pnl_total:.2f}")
            print(f"Tasa de Acierto (Win Rate): {win_rate:.2f}%")
            print(f"Factor de Beneficio (Profit Factor): {profit_factor:.2f}")
            print(f"Operación Ganadora Promedio: ${ganadoras['pnl'].mean():.2f}" if not ganadoras.empty else "N/A")
            print(f"Operación Perdedora Promedio: ${perdedoras['pnl'].mean():.2f}" if not perdedoras.empty else "N/A")

        print("\n--- REGISTRO DETALLADO DE DECISIONES ---")
        pd.set_option('display.max_rows', None)
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 1000)
        print(df.to_string(index=False))
        
        print("\n" + "="*40)
        print("--- FIN DEL INFORME ---")
