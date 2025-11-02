Automata Finito Determinístico (AFD)
===================================

Pasos para la instalación:
1. Instalar Graphviz:
   - Ejecutar el instalador de Graphviz en la carpeta "Graphviz"
   - IMPORTANTE: Marcar la opción "Add Graphviz to the system PATH"
   - Reiniciar la computadora después de instalar

2. Ejecutar el programa:
   - Doble click en afd_visual.exe

Uso del programa:
1. Ingresar estados separados por comas (ejemplo: q0,q1,q2)
2. Ingresar alfabeto separado por comas (ejemplo: a,b)
3. Añadir transiciones:
   - Origen: estado inicial
   - Símbolo: letra del alfabeto
   - Destino: estado final
   - Click en "Añadir Transición"
4. Click en "Guardar Autómata" para guardar
5. Para probar palabras:
   - Escribir la palabra
   - Click en "Evaluar palabra"

Requisitos del sistema:
- Windows 10 o superior
- 4GB RAM mínimo
- 100MB espacio en disco

Distribución del AFD:
AFD_Distribucion/
├── afd_visual.exe
├── Graphviz/
│   └── graphviz-14.0.2.msi
└── README.txt