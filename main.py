import os
import time
from dotenv import load_dotenv
from crewai import Crew, Process
from agents.trading_agents import TradingAgents
from tasks.trading_tasks import TradingTasks
from tools.strategy_tools import check_rsi_extreme
from utils.statistics import SessionStats

load_dotenv()

class TradingAutomation:
    WATCHLIST_FILE = "watchlist.txt"
    MAX_WATCHLIST_SIZE = 10

    def __init__(self):
        self.agents = TradingAgents()
        self.tasks = TradingTasks()
        self.stats = SessionStats()
        self.watchlist = self._load_watchlist()

    def _load_watchlist(self):
        if not os.path.exists(self.WATCHLIST_FILE):
            return set()
        with open(self.WATCHLIST_FILE, "r") as f:
            symbols = {line.strip().upper() for line in f if line.strip()}
        return symbols

    def _save_watchlist(self):
        with open(self.WATCHLIST_FILE, "w") as f:
            for symbol in self.watchlist:
                f.write(f"{symbol}\n")
        print("Watchlist guardada.")

    def _get_user_input(self):
        # This function will now only handle language and fundamental analysis choice
        while True:
            lang_choice = input("Seleccione idioma de logs:\n1. Español\n2. Inglés\nIngrese 1 o 2: ")
            if lang_choice == "1": language = "Español"; break
            elif lang_choice == "2": language = "Inglés"; break
            print("Opción no válida.")

        while True:
            funda_choice = input("Incluir Análisis Fundamental (más seguro):\n1. Sí\n2. No\nIngrese 1 o 2: ")
            if funda_choice in ["1", "2"]:
                include_fundamental = (funda_choice == "1")
                break
            print("Opción no válida.")
        
        return language, include_fundamental

    def _run_analysis_crew(self, symbols_to_analyze, language, include_fundamental):
        if not symbols_to_analyze: return

        print(f"\n--- Iniciando análisis profundo para: {symbols_to_analyze} ---")
        for symbol in symbols_to_analyze:
            print(f"\n--- Analizando {symbol} ---")
            
            technical_analyst = self.agents.analista_tecnico()
            operations_director = self.agents.directora_operaciones()
            
            agents_list = [technical_analyst]
            tasks_list = []

            tech_task = self.tasks.technical_analysis_task(technical_analyst, symbol, language)
            tasks_list.append(tech_task)
            
            context_tasks = [tech_task]

            if include_fundamental:
                fundamental_analyst = self.agents.analista_fundamental()
                agents_list.append(fundamental_analyst)
                fund_task = self.tasks.fundamental_analysis_task(fundamental_analyst, symbol, language)
                tasks_list.append(fund_task)
                context_tasks.append(fund_task)

            agents_list.append(operations_director)
            
            if include_fundamental:
                exec_task = self.tasks.strategy_and_execution_task(operations_director, symbol, language, context_tasks)
            else:
                exec_task = self.tasks.strategy_and_execution_task_no_fundamental(operations_director, symbol, language, context_tasks)
            
            tasks_list.append(exec_task)

            analysis_crew = Crew(agents=agents_list, tasks=tasks_list, process=Process.sequential, verbose=2)
            result = analysis_crew.kickoff()
            print(f"Resultado para {symbol}: {result}")

            decision = {"symbol": symbol, "use_fundamental": "Sí" if include_fundamental else "No"}
            if "ÉXITO" in result:
                decision["decision"] = "EJECUTADA"
            else:
                decision["decision"] = "RECHAZADA"
                decision["reason"] = result
            
            self.stats.record_decision(decision)
            if decision["decision"] == "RECHAZADA":
                self.watchlist.add(symbol)

    def _refresh_watchlist(self, language):
        print("\n--- Refrescando Watchlist ---")
        if len(self.watchlist) >= self.MAX_WATCHLIST_SIZE:
            print(f"La watchlist ya está llena ({len(self.watchlist)}/{self.MAX_WATCHLIST_SIZE}). No se añadirán nuevos símbolos.")
            return
            
        scanner_agent = self.agents.explorador_mercado()
        scan_task = self.tasks.market_scan_task(scanner_agent, language)
        scanner_crew = Crew(agents=[scanner_agent], tasks=[scan_task], verbose=False)
        top_symbols_str = scanner_crew.kickoff()
        
        if top_symbols_str and "Error" not in top_symbols_str:
            new_symbols = {s.strip() for s in top_symbols_str.split(',')}
            available_slots = self.MAX_WATCHLIST_SIZE - len(self.watchlist)
            symbols_to_add = list(new_symbols)[:available_slots]
            self.watchlist.update(symbols_to_add)
            print(f"Símbolos añadidos a la watchlist: {symbols_to_add}")
            self._save_watchlist()
        else:
            print(f"Error al refrescar la watchlist.")

    def _edit_watchlist(self):
        while True:
            print("\n--- Editar Watchlist ---")
            print(f"Actual: {list(self.watchlist)}")
            choice = input("1. Añadir símbolo\n2. Eliminar símbolo\n3. Volver al menú principal\nIngrese su opción: ")
            if choice == '1':
                if len(self.watchlist) >= self.MAX_WATCHLIST_SIZE:
                    print("La watchlist está llena. Elimine un símbolo antes de añadir otro.")
                    continue
                symbol = input("Ingrese el símbolo a añadir (ej. BTCUSDT): ").strip().upper()
                self.watchlist.add(symbol)
                print(f"'{symbol}' añadido.")
            elif choice == '2':
                symbol = input("Ingrese el símbolo a eliminar: ").strip().upper()
                self.watchlist.discard(symbol)
                print(f"'{symbol}' eliminado.")
            elif choice == '3':
                break
            else:
                print("Opción no válida.")
            self._save_watchlist()

    def run(self):
        print("## Iniciando Sistema de Trading Autónomo v2.0 ##")
        language, include_fundamental = self._get_user_input()

        while True:
            print("\n" + "="*50)
            print("MENU PRINCIPAL")
            print("="*50)
            print(f"Watchlist actual ({len(self.watchlist)}/{self.MAX_WATCHLIST_SIZE}): {list(self.watchlist)}")
            
            menu_choice = input("1. Monitorear símbolos de la Watchlist\n2. Escanear para añadir nuevos símbolos\n3. Editar Watchlist\n4. Salir\nIngrese su opción: ")

            if menu_choice == '1':
                if not self.watchlist:
                    print("La watchlist está vacía. Por favor, añada símbolos primero.")
                    continue
                print(f"\n--- Iniciando Modo Monitoreo (Idioma: {language}, Análisis Fundamental: {'Sí' if include_fundamental else 'No'}) ---")
                # This is a simplified loop for demonstration. A real implementation would use threading.
                print(f"Monitoreando {list(self.watchlist)}...")
                symbols_with_signals = {s for s in list(self.watchlist) if check_rsi_extreme(s) != "NEUTRAL"}
                self._run_analysis_crew(list(symbols_with_signals), language, include_fundamental)
                print("Ciclo de monitoreo completado. Volviendo al menú.")

            elif menu_choice == '2':
                self._refresh_watchlist(language)

            elif menu_choice == '3':
                self._edit_watchlist()

            elif menu_choice == '4':
                print("Cerrando sistema...")
                break
            else:
                print("Opción no válida.")
        
        self.stats.display_report()

if __name__ == "__main__":
    automation = TradingAutomation()
    automation.run()
