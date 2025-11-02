# -*- coding: utf-8 -*-
# Reconocimiento de palabras mediante un Autómata Finito Determinístico (AFD)
# Versión interactiva y mejorada

class DFA:
    def __init__(self, states, alphabet, start_state, accept_states):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.transitions = {state: {} for state in self.states}

    def add_transition(self, from_state, symbol, to_state):
        if from_state not in self.states or to_state not in self.states:
            raise ValueError("Estado no válido en la transición.")
        if symbol not in self.alphabet:
            raise ValueError("Símbolo fuera del alfabeto.")
        self.transitions[from_state][symbol] = to_state

    def recognize(self, word, show_path=False):
        current = self.start_state
        if show_path:
            print(f"Estado inicial: {current}")
        for i, symbol in enumerate(word):
            if symbol not in self.alphabet:
                print(f"❌ Símbolo '{symbol}' fuera del alfabeto en posición {i}")
                return False
            if symbol not in self.transitions[current]:
                print(f"❌ No hay transición desde {current} con '{symbol}'")
                return False
            next_state = self.transitions[current][symbol]
            if show_path:
                print(f"δ({current}, '{symbol}') -> {next_state}")
            current = next_state
        if show_path:
            print(f"Estado final: {current}")
        return current in self.accept_states

    def __str__(self):
        s = f"Estados: {self.states}\nAlfabeto: {self.alphabet}\n"
        s += f"Inicial: {self.start_state}\nFinales: {self.accept_states}\n"
        s += "Transiciones:\n"
        for st, rules in self.transitions.items():
            for sym, to in rules.items():
                s += f"  δ({st}, {sym}) -> {to}\n"
        return s


def construir_dfa():
    print("=== CONSTRUCCIÓN DEL AFD ===")
    estados = input("Ingresa los estados separados por comas (ej: q0,q1,q2): ").split(",")
    alfabeto = input("Ingresa el alfabeto (ej: a,b): ").split(",")
    inicial = input("Ingresa el estado inicial: ").strip()
    finales = input("Ingresa los estados finales separados por comas: ").split(",")

    dfa = DFA(estados, alfabeto, inicial, finales)

    print("\n--- Definición de transiciones ---")
    print("Ejemplo de entrada: q0,a,q1 (significa δ(q0,a)=q1)")
    print("Escribe 'fin' cuando termines.\n")

    while True:
        linea = input("Transición: ").strip()
        if linea.lower() == "fin":
            break
        try:
            de, simbolo, a = [x.strip() for x in linea.split(",")]
            dfa.add_transition(de, simbolo, a)
        except Exception as e:
            print("⚠️  Error en la transición:", e)

    print("\n✅ AFD construido correctamente:")
    print(dfa)
    return dfa


def probar_dfa(dfa):
    print("\n=== PRUEBA DE PALABRAS ===")
    while True:
        palabra = input("Palabra a evaluar ('salir' para terminar): ").strip()
        if palabra.lower() == "salir":
            break
        aceptada = dfa.recognize(palabra, show_path=True)
        if aceptada:
            print("✅ Palabra ACEPTADA por el AFD.\n")
        else:
            print("❌ Palabra RECHAZADA por el AFD.\n")


# ---- PROGRAMA PRINCIPAL ----
if __name__ == "__main__":
    print("=== RECONOCIMIENTO DE PALABRAS CON AFD ===")
    dfa = construir_dfa()
    probar_dfa(dfa)
