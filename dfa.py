# dfa.py
from typing import Dict, Set, Any

class DFA:
    def __init__(self, states: Set[Any], alphabet: Set[str],
                 start_state: Any, accept_states: Set[Any]):
        """
        states: conjunto de estados (ej. {'q0','q1'})
        alphabet: conjunto de símbolos (ej. {'0','1'})
        start_state: estado inicial (ej. 'q0')
        accept_states: conjunto de estados de aceptación
        """
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.start_state = start_state
        self.accept_states = set(accept_states)
        # transiciones: mapa state -> (symbol -> next_state)
        self.transitions: Dict[Any, Dict[str, Any]] = {}
        # Inicializar entradas vacías para cada estado
        for s in self.states:
            self.transitions[s] = {}

        # Validaciones básicas
        if start_state not in self.states:
            raise ValueError("start_state no está en states")
        if not self.accept_states.issubset(self.states):
            raise ValueError("accept_states debe ser subconjunto de states")

    def add_transition(self, from_state: Any, symbol: str, to_state: Any):
        """Agrega/transiciona δ(from_state, symbol) = to_state"""
        if from_state not in self.states:
            raise ValueError(f"{from_state} no está en states")
        if to_state not in self.states:
            raise ValueError(f"{to_state} no está en states")
        if symbol not in self.alphabet:
            raise ValueError(f"símbolo '{symbol}' no está en el alfabeto")
        # Determinista: sobrescribimos si ya existiera
        self.transitions[from_state][symbol] = to_state

    def recognize(self, word: str) -> bool:
        """
        Reconoce si la palabra pertenece al lenguaje del DFA.
        word: string con símbolos del alfabeto (cada carácter tratado como símbolo).
        """
        current = self.start_state
        for i, ch in enumerate(word):
            if ch not in self.alphabet:
                # símbolo inválido -> rechazo inmediato (podrías lanzar excepción si prefieres)
                print(f"Símbolo inválido en posición {i}: '{ch}'")
                return False
            # obtener transición
            if ch not in self.transitions[current]:
                # transición no definida -> rechazo
                # (si se quisiera AFD completo, se podría definir estado trap)
                print(f"No hay transición desde {current} con '{ch}' (posición {i})")
                return False
            current = self.transitions[current][ch]
        return current in self.accept_states

    def __repr__(self):
        return (f"DFA(states={self.states}, alphabet={self.alphabet}, "
                f"start_state={self.start_state}, accept_states={self.accept_states})")


# Ejemplos de uso y pruebas
def example_even_zeros():
    """
    AFD que acepta cadenas sobre {0,1} con número par de ceros.
    Estados: q0 (par), q1 (impar). q0 es inicial y de aceptación.
    δ:
      q0 --0--> q1
      q0 --1--> q0
      q1 --0--> q0
      q1 --1--> q1
    """
    states = {'q0','q1'}
    alphabet = {'0','1'}
    dfa = DFA(states, alphabet, start_state='q0', accept_states={'q0'})
    dfa.add_transition('q0','0','q1')
    dfa.add_transition('q0','1','q0')
    dfa.add_transition('q1','0','q0')
    dfa.add_transition('q1','1','q1')

    tests = ["", "0", "1", "00", "0101", "1010", "000", "111"]
    for t in tests:
        print(f"'{t}':", "ACEPTADA" if dfa.recognize(t) else "RECHAZADA")

def example_a_star_b():
    """
    AFD que acepta a*b (cadenas de cero o más 'a' seguidas de un solo 'b'):
    lenguaje: { b, ab, aab, aaab, ... }
    Estados: q0 (inicial, no acept), q1 (acept), q2 (trap)
    δ:
      q0 --a--> q0
      q0 --b--> q1
      q1 --a--> q2
      q1 --b--> q2
      q2 --a--> q2
      q2 --b--> q2
    """
    states = {'q0','q1','q2'}
    alphabet = {'a','b'}
    dfa = DFA(states, alphabet, start_state='q0', accept_states={'q1'})
    dfa.add_transition('q0','a','q0')
    dfa.add_transition('q0','b','q1')
    dfa.add_transition('q1','a','q2')
    dfa.add_transition('q1','b','q2')
    dfa.add_transition('q2','a','q2')
    dfa.add_transition('q2','b','q2')

    tests = ["", "b", "ab", "aab", "aaab", "aba", "bb", "a"]
    for t in tests:
        print(f"'{t}':", "ACEPTADA" if dfa.recognize(t) else "RECHAZADA")

if __name__ == "__main__":
    print("Ejemplo: número par de ceros")
    example_even_zeros()
    print("\nEjemplo: a*b (un solo b al final, opcionalmente a's antes)")
    example_a_star_b()
