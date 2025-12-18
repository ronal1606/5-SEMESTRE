# agente_viajes_cli.py
# Versión CLI (consola) del agente de viajes con LangChain + Gemini

# ============================================================================
# IMPORTS
# ============================================================================

# Librerías estándar de Python
import os
import sys
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Literal

# Librerías externas - LangChain
try:
    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
    print("Faltan dependencias. Instala con:")
    print("python3.13 -m pip install langchain==1.0.7 langchain-google-genai --trusted-host pypi.org --trusted-host files.pythonhosted.org")
    sys.exit(1)

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

# API Key de Google Gemini (hardcodeada para el demo)
os.environ["GOOGLE_API_KEY"] = "AIzaSyDXN_6YJQHr2srRyvbz5ulw1EHi0VquA-A"

# Modelo de IA: Gemini 2.5 Flash
model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2,
)

# Prompt del sistema para el agente
SYSTEM_PROMPT = (
    "Eres un asistente de viajes en español. Decide de forma autónoma si "
    "necesitas usar las herramientas disponibles. Usa 'buscar_viajes_bus' "
    "para opciones terrestres y 'buscar_viajes_avion' para opciones aéreas. "
    "Muestra fecha/hora, precio en COP, duración y proveedor. Si no puedes "
    "resolver algo con las tools disponibles, indícalo claramente. Resume "
    "qué hiciste y qué herramientas usaste."
)


# ============================================================================
# MODELOS DE DATOS
# ============================================================================

TransportType = Literal["bus", "avion"]

@dataclass
class TripOption:
    """Representa una opción de viaje con todos sus datos."""
    origen: str
    destino: str
    fecha: str              # "YYYY-MM-DD HH:MM"
    medio: str              # "bus" | "avion"
    precio: float           # COP (pesos colombianos)
    duracion_horas: float
    proveedor: str


# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def formatear_opciones(opciones: List[TripOption]) -> str:
    """
    Formatea una lista de opciones de viaje en texto legible.
    
    Args:
        opciones: Lista de objetos TripOption
        
    Returns:
        String con las opciones formateadas, una por línea
    """
    if not opciones:
        return "No se encontraron opciones de viaje."
    lineas = []
    for i, o in enumerate(opciones, start=1):
        lineas.append(
            f"{i}. {o.medio.upper()} - {o.proveedor}: "
            f"{o.origen} -> {o.destino} el {o.fecha}, "
            f"{o.duracion_horas:.1f} h, COP ${o.precio:,.0f}"
        )
    return "\n".join(lineas)


# ============================================================================
# TOOLS (HERRAMIENTAS PARA EL AGENTE)
# ============================================================================

@tool
def buscar_viajes_bus(origen: str, destino: str) -> str:
    """
    Busca viajes DINÁMICOS en BUS entre dos ciudades (precios en COP).
    
    Los precios varían según:
    - Día de la semana (fin de semana +15%)
    - Horario (nocturno +10%)
    - Demanda simulada (±20%)
    
    Args:
        origen: Ciudad de origen
        destino: Ciudad de destino
        
    Returns:
        String con opciones formateadas
    """
    opciones: List[TripOption] = []
    hoy = datetime.now()
    for dia_offset in range(3):
        fecha = hoy + timedelta(days=dia_offset)
        horarios = ["08:00", "14:00", "18:00", "22:00"]
        disponibles = random.sample(horarios, k=random.randint(2, 4))
        for hora in disponibles:
            proveedores = [
                ("BusExpress", 130000),
                ("BusPremium", 170000),
                ("BusEconómico", 90000),
            ]
            proveedor, precio_base = random.choice(proveedores)
            mult = 1.0
            if fecha.weekday() >= 5:
                mult *= 1.15  # fin de semana
            if hora in ["22:00", "23:00"]:
                mult *= 1.10  # nocturno
            mult *= random.uniform(0.80, 1.20)  # demanda
            precio_final = precio_base * mult
            dur_base = 7.5 if proveedor == "BusPremium" else (8.5 if proveedor == "BusExpress" else 9.5)
            dur = dur_base + random.uniform(-0.5, 1.0)
            fecha_hora = fecha.strftime("%Y-%m-%d") + f" {hora}"
            opciones.append(TripOption(origen, destino, fecha_hora, "bus", precio_final, dur, proveedor))
    return formatear_opciones(opciones)


@tool
def buscar_viajes_avion(origen: str, destino: str) -> str:
    """
    Busca viajes DINÁMICOS en AVIÓN entre dos ciudades (precios en COP).
    
    Los precios varían según:
    - Anticipación (último momento +40%, anticipado -15%)
    - Día de la semana (fin de semana +20%)
    - Horario (madrugada +5%)
    - Demanda simulada (±25%)
    
    Args:
        origen: Ciudad de origen
        destino: Ciudad de destino
        
    Returns:
        String con opciones formateadas
    """
    opciones: List[TripOption] = []
    hoy = datetime.now()
    for dia_offset in range(4):
        fecha = hoy + timedelta(days=dia_offset)
        horarios = ["06:00", "10:00", "14:00", "18:00"]
        disponibles = random.sample(horarios, k=random.randint(1, 3))
        for hora in disponibles:
            aerolineas = [
                ("Avianca", 550000),
                ("LATAM", 520000),
                ("Wingo", 380000),
                ("EasyFly", 420000),
            ]
            aerolinea, precio_base = random.choice(aerolineas)
            mult = 1.0
            if dia_offset == 0:
                mult *= 1.40  # última hora
            elif dia_offset >= 3:
                mult *= 0.85  # anticipado
            if fecha.weekday() >= 5:
                mult *= 1.20  # fin de semana
            if hora in ["06:00", "07:00"]:
                mult *= 1.05  # madrugada
            mult *= random.uniform(0.75, 1.25)  # demanda
            precio_final = precio_base * mult
            dur = 1.5 + random.uniform(-0.2, 0.3)
            fecha_hora = fecha.strftime("%Y-%m-%d") + f" {hora}"
            opciones.append(TripOption(origen, destino, fecha_hora, "avion", precio_final, dur, aerolinea))
    if random.random() < 0.15:
        opciones = random.sample(opciones, k=max(1, len(opciones) // 2))
    return formatear_opciones(opciones)


# Lista de herramientas disponibles para el agente
tools = [buscar_viajes_bus, buscar_viajes_avion]


# ============================================================================
# CONSTRUCCIÓN DEL AGENTE
# ============================================================================

def build_agent(system_prompt_text: str):
    """
    Construye un agente de LangChain con el modelo Gemini y las tools.
    
    Args:
        system_prompt_text: Instrucciones del sistema para el agente
        
    Returns:
        Agente de LangChain configurado
    """
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=system_prompt_text,
    )

# Crear el agente con el prompt del sistema
agent = build_agent(SYSTEM_PROMPT)


# ============================================================================
# INTERFAZ CLI (CONSOLA)
# ============================================================================
def main():
    print("=" * 60)
    print("🚌 ✈️  AGENTE DE VIAJES CON IA (LangChain + Gemini)")
    print("=" * 60)
    print()
    
    while True:
        solicitud = input("Tu solicitud (o 'salir' para terminar): ").strip()
        
        if solicitud.lower() in ["salir", "exit", "quit"]:
            print("\n👋 ¡Hasta luego!")
            break
        
        if not solicitud:
            print("⚠️  Por favor escribe una solicitud.\n")
            continue
        
        print("\n🔄 Procesando con el agente de IA...\n")
        
        try:
            result = agent.invoke({"messages": [{"role": "user", "content": solicitud}]})
            mensajes = result.get("messages", [])
            
            if not mensajes:
                print("❌ El agente no devolvió mensajes.\n")
            else:
                ultimo = mensajes[-1]
                contenido = getattr(ultimo, "content", str(ultimo))
                print("=" * 60)
                print("📋 RESPUESTA DEL AGENTE:")
                print("=" * 60)
                print(contenido)
                print("=" * 60)
                print()
        
        except Exception as e:
            print(f"❌ Error al invocar el agente: {e}\n")


if __name__ == "__main__":
    main()
