# -*- coding: utf-8 -*-
# Reconocimiento visual de palabras con AFD / AFN
# Incluye: dibujo con graphviz + lectura desde JSON + conversión AFN→AFD + interfaz gráfica

import json
import os
from graphviz import Digraph
from tkinter import Tk, filedialog, Button, Label, Entry, StringVar, Text, END, messagebox, Frame

# Agregar la ruta de Graphviz al PATH (modifica esta ruta si instalaste en otro lugar)
graphviz_path = r"D:\Graphviz\bin"
os.environ["PATH"] = graphviz_path + os.pathsep + os.environ["PATH"]


class Automata:
    def __init__(self, states, alphabet, start_state, accept_states, transitions, is_dfa=True):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.transitions = transitions  # dict[state][symbol] = next_state(s)
        self.is_dfa = is_dfa

    def recognize(self, word, show_path=False):
        """Reconocimiento de palabra (solo si es DFA)."""
        current = self.start_state
        if not self.is_dfa:
            raise ValueError("Este método solo aplica a AFD. Usa to_dfa() antes.")

        if show_path:
            print(f"Estado inicial: {current}")
        for i, symbol in enumerate(word):
            if symbol not in self.alphabet:
                print(f"❌ Símbolo inválido '{symbol}' en posición {i}")
                return False
            if symbol not in self.transitions.get(current, {}):
                print(f"❌ No hay transición desde {current} con '{symbol}'")
                return False
            current = self.transitions[current][symbol]
            if show_path:
                print(f"δ({current}, '{symbol}') -> {self.transitions[current]}")
        if show_path:
            print(f"Estado final: {current}")
        return current in self.accept_states

    def draw(self, filename="automata", show=True):
        """Dibuja el autómata con Graphviz."""
        dot = Digraph(name="Automata", format="png")
        dot.attr(rankdir="LR")

        # Estados
        for state in self.states:
            if state in self.accept_states:
                dot.node(state, shape="doublecircle", color="green")
            else:
                dot.node(state, shape="circle")

        # Flecha de inicio
        dot.node("", shape="none", width="0")
        dot.edge("", self.start_state, label="Inicio")

        # Transiciones
        for src, rules in self.transitions.items():
            for sym, dst in rules.items():
                if isinstance(dst, set):
                    dst_label = ",".join(sorted(dst))
                else:
                    dst_label = dst
                dot.edge(src, dst_label, label=sym)

        dot.render(filename, view=show, cleanup=True)
        print(f"✅ Autómata dibujado en {filename}.png")

    @staticmethod
    def from_json(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return Automata(
            data["states"],
            data["alphabet"],
            data["start_state"],
            data["accept_states"],
            data["transitions"],
            data.get("is_dfa", True)
        )


# --- Interfaz gráfica mínima ---
class AutomataApp:
    def __init__(self):
        self.window = Tk()
        self.window.title("Reconocimiento de Palabras con AFD / AFN")
        self.window.geometry("650x600")
        self.automata = None
        
        # Crear directorio para automatas si no existe
        self.automatas_dir = "automatas_usuario"
        self.graficos_dir = "automatas_graficos"
        
        # Crear directorios si no existen
        os.makedirs(self.automatas_dir, exist_ok=True)
        os.makedirs(self.graficos_dir, exist_ok=True)

        # Eliminar los elementos de ruta que ya no necesitamos
        Label(self.window, text="Estados (separados por coma):").pack(pady=5)
        self.states_entry = Entry(self.window, width=60)
        self.states_entry.pack()

        Label(self.window, text="Alfabeto (separados por coma):").pack(pady=5)
        self.alphabet_entry = Entry(self.window, width=60)
        self.alphabet_entry.pack()

        # Eliminar el Entry para la ruta y su Label
        # Label(self.window, text="Ruta del archivo JSON:").pack()
        # self.path_var = StringVar()
        # Entry(self.window, textvariable=self.path_var, width=60).pack()

        Button(self.window, text="Crear Autómata", command=self.create_new_automata).pack(pady=5)
        Button(self.window, text="Cargar autómata existente", command=self.load_automata).pack(pady=5)
        Button(self.window, text="Dibujar autómata", command=self.draw_automata).pack(pady=5)

        Label(self.window, text="Palabra a evaluar:").pack()
        self.word_var = StringVar()
        Entry(self.window, textvariable=self.word_var, width=30).pack()

        Button(self.window, text="Evaluar palabra", command=self.test_word).pack(pady=5)

        # Frame para transiciones
        Label(self.window, text="Transiciones", font=('Arial', 12, 'bold')).pack(pady=5)
        self.transitions_frame = Frame(self.window)
        self.transitions_frame.pack(pady=5)
        
        # Frames para origen, símbolo y destino
        Label(self.transitions_frame, text="Origen:").grid(row=0, column=0, padx=5)
        self.from_state = Entry(self.transitions_frame, width=10)
        self.from_state.grid(row=0, column=1, padx=5)
        
        Label(self.transitions_frame, text="Símbolo:").grid(row=0, column=2, padx=5)
        self.symbol = Entry(self.transitions_frame, width=10)
        self.symbol.grid(row=0, column=3, padx=5)
        
        Label(self.transitions_frame, text="Destino:").grid(row=0, column=4, padx=5)
        self.to_state = Entry(self.transitions_frame, width=10)
        self.to_state.grid(row=0, column=5, padx=5)
        
        Button(self.transitions_frame, text="Añadir Transición", 
               command=self.add_transition).grid(row=0, column=6, padx=5)

        # Botón para guardar autómata
        Button(self.window, text="Guardar Autómata", 
               command=self.save_automata).pack(pady=5)

        # Botón para limpiar salida
        Button(self.window, text="Limpiar Salida", 
               command=self.clear_output).pack(pady=5)

        # Añadir área de texto para salida (después de todos los botones)
        Label(self.window, text="Salida:").pack(pady=5)
        self.output = Text(self.window, height=10, width=60)
        self.output.pack(pady=5)

        self.transitions_dict = {}

    def load_automata(self):
        """Cargar automata desde la carpeta automatas_usuario"""
        try:
            # Mostrar solo archivos de la carpeta automatas_usuario
            path = filedialog.askopenfilename(
                title="Seleccionar archivo JSON",
                initialdir=self.automatas_dir,
                filetypes=[("JSON files", "*.json")]
            )
            if path:
                self.automata = Automata.from_json(path)
                messagebox.showinfo("Éxito", "Autómata cargado correctamente.")
                self.output.insert(END, f"Autómata cargado desde: {path}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def draw_automata(self):
        """Dibuja el autómata usando Graphviz"""
        if self.automata:
            try:
                # Generar nombre único para la imagen
                num_graficos = len([f for f in os.listdir(self.graficos_dir) 
                                  if f.startswith("grafica_automata_usuario")])
                filename = os.path.join(self.graficos_dir, f"grafica_automata_usuario{num_graficos + 1}")
                
                self.automata.draw(filename, show=True)
                self.output.insert(END, f"Gráfica guardada como: {filename}.png\n")
            except Exception as e:
                messagebox.showerror("Error", f"Error al dibujar el autómata: {str(e)}")
        else:
            messagebox.showwarning("Advertencia", "No hay autómata cargado")

    def test_word(self):
        if not self.automata:
            messagebox.showwarning("Advertencia", "Primero carga un autómata.")
            return
        palabra = self.word_var.get().strip()
        if not palabra:
            messagebox.showwarning("Advertencia", "Ingrese una palabra.")
            return
        resultado = self.automata.recognize(palabra)
        msg = f"'{palabra}' → {'ACEPTADA ✅' if resultado else 'RECHAZADA ❌'}\n"
        self.output.insert(END, msg)

    def add_transition(self):
        """Añade una transición al autómata temporal"""
        from_state = self.from_state.get().strip()
        symbol = self.symbol.get().strip()
        to_state = self.to_state.get().strip()

        if not all([from_state, symbol, to_state]):
            messagebox.showwarning("Advertencia", "Completa todos los campos")
            return

        if from_state not in self.transitions_dict:
            self.transitions_dict[from_state] = {}
        
        self.transitions_dict[from_state][symbol] = to_state
        
        # Actualizar salida
        self.output.insert(END, f"Transición añadida: {from_state} --{symbol}--> {to_state}\n")
        
        # Limpiar campos
        self.from_state.delete(0, END)
        self.symbol.delete(0, END)
        self.to_state.delete(0, END)

    def save_automata(self):
        """Guarda el autómata en la carpeta automatas_usuario"""
        try:
            states = [s.strip() for s in self.states_entry.get().split(',')]
            alphabet = [a.strip() for a in self.alphabet_entry.get().split(',')]
            
            if not states or not alphabet or not self.transitions_dict:
                messagebox.showwarning("Advertencia", "Completa todos los datos del autómata")
                return

            automata_data = {
                "states": states,
                "alphabet": alphabet,
                "start_state": states[0],
                "accept_states": [states[-1]],
                "transitions": self.transitions_dict
            }
            
            # Generar nombre único para el archivo
            filename = os.path.join(self.automatas_dir, f"automata_{len(os.listdir(self.automatas_dir))}.json")
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(automata_data, f, indent=4)
            
            messagebox.showinfo("Éxito", f"Autómata guardado en {filename}")
            self.output.insert(END, f"Autómata guardado en: {filename}\n")
            
            # Cargar el autómata recién creado
            self.automata = Automata(**automata_data)

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar el autómata: {str(e)}")

    def clear_output(self):
        """Limpia el área de texto de salida"""
        self.output.delete(1.0, END)

    def create_new_automata(self):
        """Crea un nuevo autómata basado en la entrada del usuario"""
        try:
            states = [s.strip() for s in self.states_entry.get().split(',')]
            alphabet = [a.strip() for a in self.alphabet_entry.get().split(',')]
            
            if not self.transitions_dict:
                messagebox.showwarning("Advertencia", 
                                     "Añade al menos una transición antes de crear el autómata")
                return

            new_automata = Automata(
                states=states,
                alphabet=alphabet,
                start_state=states[0],
                accept_states={states[-1]},
                transitions=self.transitions_dict
            )

            self.automata = new_automata
            self.show_regex_pattern()
            messagebox.showinfo("Éxito", "Nuevo autómata creado")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear el autómata: {str(e)}")

    def run(self):
        self.window.mainloop()


# ---- MAIN ----
if __name__ == "__main__":
    app = AutomataApp()
    app.run()
