#!/usr/bin/env python3
"""
AGENTE MULTIAGENTE PARA ANÁLISIS DE INVENTARIO - FERRETERÍA

Sistema con 4 agentes especializados:
1. INVESTIGADOR: Analiza datos históricos de ventas e inventario
2. ANALISTA: Crea reportes de stock y recomendaciones
3. OPTIMIZADOR: Sugiere mejoras en gestión de inventario
4. FORMATEADOR: Genera PDF con reporte ejecutivo

USO:
  python agente_multiagente_inventario.py

DEPENDENCIAS:
  pip install langchain langchain-google-genai requests reportlab langgraph
"""

import os
import sys
import json
import requests
from typing import TypedDict, Dict, Any, List
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN INICIAL
# ============================================================================

os.environ["GOOGLE_API_KEY"] = "AIzaSyDXN_6YJQHr2srRyvbz5ulw1EHi0VquA-A"

try:
    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langgraph.graph import StateGraph, END
    from langchain_core.messages import HumanMessage
except ImportError:
    print("Faltan dependencias. Instala con:")
    print("pip install langchain langchain-google-genai requests reportlab langgraph")
    sys.exit(1)

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
except ImportError:
    print("Falta reportlab. Instala con: pip install reportlab")
    sys.exit(1)

DEFAULT_BASE = "http://localhost:3000"


# ============================================================================
# FUNCIONES AUXILIARES DE API
# ============================================================================

def api_request(method: str, path: str, **kwargs) -> Dict[str, Any]:
    """Realiza una petición HTTP a la API."""
    url = f"{DEFAULT_BASE}{path}"
    try:
        r = requests.request(method, url, timeout=15, **kwargs)
        if not r.ok:
            try:
                return {"error": r.json(), "status": r.status_code}
            except Exception:
                return {"error": r.text, "status": r.status_code}
        if r.status_code == 204 or r.text.strip() == "":
            return {}
        return r.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def pretty_str(obj: Any) -> str:
    """Convierte objetos a JSON formateado."""
    try:
        return json.dumps(obj, ensure_ascii=False, indent=2)
    except Exception:
        return str(obj)


def extraer_contenido(msg: Any) -> str:
    """Extrae contenido de un mensaje, manejando strings y listas."""
    if isinstance(msg, str):
        return msg
    
    if hasattr(msg, 'content'):
        content = msg.content
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            partes = []
            for parte in content:
                if isinstance(parte, dict):
                    partes.append(parte.get('text', ''))
                else:
                    partes.append(str(parte))
            return '\n'.join(partes)
    
    return str(msg)


# ============================================================================
# DEFINICIÓN DEL STATE
# ============================================================================

class InventoryState(TypedDict, total=False):
    """Estado compartido entre agentes."""
    solicitud: str
    investigacion: str
    analisis: str
    optimizacion: str
    pdf_path: str
    error: str


# ============================================================================
# TOOLS PARA INVESTIGADOR
# ============================================================================

@tool
def obtener_productos() -> str:
    """Obtiene la lista completa de productos del inventario."""
    res = api_request('GET', '/productos')
    return pretty_str(res)


@tool
def obtener_ventas() -> str:
    """Obtiene todas las ventas registradas."""
    res = api_request('GET', '/ventas')
    return pretty_str(res)


@tool
def obtener_detalles_ventas() -> str:
    """Obtiene los detalles de todas las ventas (línea por línea)."""
    res = api_request('GET', '/detalleVentas')
    return pretty_str(res)


@tool
def obtener_categorias() -> str:
    """Obtiene todas las categorías de productos."""
    res = api_request('GET', '/categorias')
    return pretty_str(res)


# ============================================================================
# TOOLS PARA ANALISTA
# ============================================================================

@tool
def contar_productos_por_categoria(datos_json: str) -> str:
    """Analiza datos JSON y cuenta productos por categoría."""
    try:
        data = json.loads(datos_json)
        if isinstance(data, list):
            categories = {}
            for item in data:
                cat = item.get('idcategoria', 'SIN_CATEGORÍA')
                categories[str(cat)] = categories.get(str(cat), 0) + 1
            return pretty_str({"productos_por_categoria": categories})
        return "Datos inválidos"
    except Exception as e:
        return f"Error: {e}"


@tool
def calcular_ingresos_por_producto(detalles_json: str) -> str:
    """Calcula ingresos totales agrupados por producto."""
    try:
        data = json.loads(detalles_json)
        if isinstance(data, list):
            ingresos = {}
            for item in data:
                prod_id = item.get('idproducto', 'DESCONOCIDO')
                cantidad = item.get('cantidad', 0)
                precio = item.get('precioVenta', 0)
                total = cantidad * precio
                ingresos[str(prod_id)] = ingresos.get(str(prod_id), 0) + total
            return pretty_str({"ingresos_por_producto": ingresos})
        return "Datos inválidos"
    except Exception as e:
        return f"Error: {e}"


# ============================================================================
# TOOLS PARA OPTIMIZADOR
# ============================================================================

@tool
def identificar_productos_bajo_movimiento(detalles_json: str) -> str:
    """Identifica productos con baja frecuencia de venta."""
    try:
        data = json.loads(detalles_json)
        if isinstance(data, list):
            frecuencia = {}
            for item in data:
                prod_id = item.get('idproducto', 'DESCONOCIDO')
                frecuencia[str(prod_id)] = frecuencia.get(str(prod_id), 0) + 1
            
            # Productos con menos de 3 ventas
            bajo_movimiento = {k: v for k, v in frecuencia.items() if v < 3}
            return pretty_str({
                "productos_bajo_movimiento": bajo_movimiento,
                "recomendacion": "Considere promover estos productos o revisar su obsolescencia"
            })
        return "Datos inválidos"
    except Exception as e:
        return f"Error: {e}"


@tool
def sugerir_nivel_stock(productos_json: str, detalles_json: str) -> str:
    """Sugiere niveles de stock óptimos basado en demanda."""
    try:
        productos = json.loads(productos_json)
        detalles = json.loads(detalles_json)
        
        if isinstance(detalles, list):
            demanda = {}
            for item in detalles:
                prod_id = item.get('idproducto', 'DESCONOCIDO')
                demanda[str(prod_id)] = demanda.get(str(prod_id), 0) + item.get('cantidad', 0)
            
            sugerencias = {}
            for prod_id, total_demanda in demanda.items():
                stock_sugerido = int(total_demanda * 1.2)  # 20% de margen
                sugerencias[str(prod_id)] = {
                    "demanda_total": total_demanda,
                    "stock_recomendado": stock_sugerido
                }
            
            return pretty_str({"sugerencias_stock": sugerencias})
        return "Datos inválidos"
    except Exception as e:
        return f"Error: {e}"


# ============================================================================
# TOOLS PARA FORMATEADOR (PDF)
# ============================================================================

@tool
def generar_pdf_reporte(titulo: str, contenido: str, filename: str = "reporte_inventario.pdf") -> str:
    """Genera un PDF con el reporte completo de inventario."""
    try:
        doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )
        
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name="TitleCenter",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=18,
            spaceAfter=12
        ))
        styles.add(ParagraphStyle(
            name="BodyJustify",
            parent=styles["BodyText"],
            alignment=TA_JUSTIFY,
            spaceAfter=8
        ))
        styles.add(ParagraphStyle(
            name="Heading2Custom",
            parent=styles["Heading2"],
            spaceBefore=10,
            spaceAfter=6
        ))
        
        flow = []
        flow.append(Paragraph(titulo, styles["TitleCenter"]))
        flow.append(Spacer(1, 0.5 * cm))
        flow.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
        flow.append(Spacer(1, 0.7 * cm))
        
        # Procesar contenido
        lineas = contenido.splitlines()
        for line in lineas:
            stripped = line.strip()
            if not stripped:
                flow.append(Spacer(1, 0.2 * cm))
            elif stripped.startswith("## "):
                heading = stripped.lstrip("# ").strip()
                flow.append(Paragraph(heading, styles["Heading2Custom"]))
            else:
                flow.append(Paragraph(stripped, styles["BodyJustify"]))
        
        doc.build(flow)
        abs_path = os.path.abspath(filename)
        return abs_path
    except Exception as e:
        return f"Error generando PDF: {e}"


# ============================================================================
# CREACIÓN DEL LLM Y AGENTES
# ============================================================================

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.5,
)


# --- AGENTE INVESTIGADOR ---
investigador_prompt = """
Eres un ANALISTA DE DATOS especializado en inventario de ferreterías.

Tu misión: Analizar datos históricos de ventas e inventario para obtener insights.

Debes usar las herramientas disponibles para:
1. Obtener la lista de productos
2. Obtener el historial de ventas
3. Obtener detalles de cada venta
4. Obtener categorías de productos

Genera un RESUMEN ESTRUCTURADO con:
- Número total de productos
- Número total de ventas
- Categorías principales
- Productos más vendidos (top 5)
- Rango de precios

Responde en ESPAÑOL, usando Markdown para mejor legibilidad.
"""

investigador_agent = create_agent(
    model=llm,
    tools=[obtener_productos, obtener_ventas, obtener_detalles_ventas, obtener_categorias],
    system_prompt=investigador_prompt,
)


# --- AGENTE ANALISTA ---
analista_prompt = """
Eres un ANALISTA DE REPORTES para ferretería.

Recibirás datos JSON del investigador.

Tu misión: Procesar esos datos usando las herramientas para:
1. Contar productos por categoría
2. Calcular ingresos por producto
3. Identificar tendencias

Genera un REPORTE COMPLETO con:
- Análisis de distribución de productos
- Productos más rentables
- Distribución de ingresos
- Recomendaciones de mejora

Responde en ESPAÑOL y estructura clara.
"""

analista_agent = create_agent(
    model=llm,
    tools=[contar_productos_por_categoria, calcular_ingresos_por_producto],
    system_prompt=analista_prompt,
)


# --- AGENTE OPTIMIZADOR ---
optimizador_prompt = """
Eres un EXPERTO EN OPTIMIZACIÓN DE INVENTARIO.

Tu misión: Sugerir mejoras estratégicas en la gestión del inventario.

Debes usar las herramientas para:
1. Identificar productos de bajo movimiento
2. Sugerir niveles de stock óptimos
3. Proponer estrategias de mejora

Genera RECOMENDACIONES DETALLADAS con:
- Productos candidatos a descontinuar o promocionar
- Niveles de stock recomendados
- Acciones estratégicas concretas
- Estimación de impacto (reducción de costos, mejora de rotación)

Responde en ESPAÑOL con tonalidad profesional.
"""

optimizador_agent = create_agent(
    model=llm,
    tools=[identificar_productos_bajo_movimiento, sugerir_nivel_stock],
    system_prompt=optimizador_prompt,
)


# --- AGENTE FORMATEADOR ---
formateador_prompt = """
Eres un FORMATEADOR PROFESIONAL de reportes ejecutivos.

Tu misión: Tomar el análisis y optimizaciones y estructurar un documento final.

Formato esperado:
# Reporte Ejecutivo de Inventario

## Resumen Ejecutivo
[Párrafo de 5-8 líneas resumiendo los hallazgos clave]

## Hallazgos Principales
[Puntos clave numerados]

## Análisis Detallado
[Secciones con subtítulos]

## Recomendaciones
[Acciones concretas numeradas]

## Conclusiones
[Síntesis final]

Luego genera el PDF usando la herramienta build_q1_pdf.

Responde en ESPAÑOL, formato profesional.
"""

formateador_agent = create_agent(
    model=llm,
    tools=[generar_pdf_reporte],
    system_prompt=formateador_prompt,
)


# ============================================================================
# NODOS DEL GRAFO
# ============================================================================

def nodo_investigador(state: InventoryState) -> Dict[str, Any]:
    """Ejecuta el agente investigador."""
    print("\n[1/4] 🔬 INVESTIGADOR: Recopilando datos...")
    
    solicitud = state.get("solicitud", "Analiza el inventario actual de la ferretería")
    msg = HumanMessage(content=solicitud)
    
    result = investigador_agent.invoke({"messages": [msg]})
    
    # Extraer último mensaje
    mensajes = result.get("messages", [])
    if mensajes:
        content = extraer_contenido(mensajes[-1])
    else:
        content = str(result)
    
    print(f"[Investigador] {len(content.split())} palabras recopiladas.")
    return {"investigacion": content}


def nodo_analista(state: InventoryState) -> Dict[str, Any]:
    """Ejecuta el agente analista."""
    print("\n[2/4] 📊 ANALISTA: Procesando datos...")
    
    investigacion = state.get("investigacion", "")
    prompt = f"""
    Aquí está el resumen de investigación:
    
    {investigacion}
    
    Ahora analiza estos datos usando tus herramientas para generar un reporte completo.
    """
    
    msg = HumanMessage(content=prompt)
    result = analista_agent.invoke({"messages": [msg]})
    
    mensajes = result.get("messages", [])
    if mensajes:
        content = extraer_contenido(mensajes[-1])
    else:
        content = str(result)
    
    print(f"[Analista] {len(content.split())} palabras en análisis.")
    return {"analisis": content}


def nodo_optimizador(state: InventoryState) -> Dict[str, Any]:
    """Ejecuta el agente optimizador."""
    print("\n[3/4] ⚙️  OPTIMIZADOR: Sugiriendo mejoras...")
    
    investigacion = state.get("investigacion", "")
    analisis = state.get("analisis", "")
    
    prompt = f"""
    Resumen de investigación:
    {investigacion}
    
    Análisis realizado:
    {analisis}
    
    Ahora propón mejoras de optimización usando tus herramientas.
    """
    
    msg = HumanMessage(content=prompt)
    result = optimizador_agent.invoke({"messages": [msg]})
    
    mensajes = result.get("messages", [])
    if mensajes:
        content = extraer_contenido(mensajes[-1])
    else:
        content = str(result)
    
    print(f"[Optimizador] {len(content.split())} palabras en recomendaciones.")
    return {"optimizacion": content}


def nodo_formateador(state: InventoryState) -> Dict[str, Any]:
    """Ejecuta el agente formateador (PDF) y genera el PDF directamente."""
    print("\n[4/4] 📄 FORMATEADOR: Generando PDF...")
    
    investigacion = state.get("investigacion", "")
    analisis = state.get("analisis", "")
    optimizacion = state.get("optimizacion", "")
    
    # Generar contenido markdown limpio
    contenido_markdown = f"""# Reporte Ejecutivo de Inventario - Ferretería

## Investigación Inicial
{investigacion}

## Análisis de Datos
{analisis}

## Optimizaciones Sugeridas
{optimizacion}

## Fecha de Generación
{datetime.now().strftime('%d de %B de %Y a las %H:%M')}
"""
    
    # Generar PDF directamente sin usar el agente
    try:
        pdf_filename = "reporte_inventario.pdf"
        pdf_path = os.path.abspath(pdf_filename)
        
        doc = SimpleDocTemplate(
            pdf_filename,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )
        
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name="TitleCenter",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=18,
            spaceAfter=12
        ))
        styles.add(ParagraphStyle(
            name="BodyJustify",
            parent=styles["BodyText"],
            alignment=TA_JUSTIFY,
            spaceAfter=8
        ))
        styles.add(ParagraphStyle(
            name="Heading2Custom",
            parent=styles["Heading2"],
            spaceBefore=10,
            spaceAfter=6,
            fontSize=14
        ))
        
        flow = []
        flow.append(Paragraph("Reporte Ejecutivo de Inventario - Ferretería", styles["TitleCenter"]))
        flow.append(Spacer(1, 0.5 * cm))
        flow.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
        flow.append(Spacer(1, 0.7 * cm))
        
        # Procesar contenido markdown línea por línea
        for line in contenido_markdown.splitlines():
            stripped = line.strip()
            if not stripped:
                flow.append(Spacer(1, 0.2 * cm))
            elif stripped.startswith("## "):
                heading = stripped.lstrip("# ").strip()
                flow.append(Paragraph(heading, styles["Heading2Custom"]))
            elif stripped.startswith("# "):
                # Saltar título principal (ya lo pusimos arriba)
                continue
            else:
                # Párrafo normal
                flow.append(Paragraph(stripped, styles["BodyJustify"]))
        
        doc.build(flow)
        
        print(f"[Formateador] ✅ PDF generado exitosamente en: {pdf_path}")
        return {"pdf_path": pdf_path}
        
    except Exception as e:
        print(f"[Formateador] ❌ Error generando PDF: {e}")
        return {"pdf_path": "", "error": str(e)}


# ============================================================================
# CONSTRUCCIÓN DEL GRAFO
# ============================================================================

workflow = StateGraph(InventoryState)
workflow.add_node("investigador", nodo_investigador)
workflow.add_node("analista", nodo_analista)
workflow.add_node("optimizador", nodo_optimizador)
workflow.add_node("formateador", nodo_formateador)

workflow.set_entry_point("investigador")
workflow.add_edge("investigador", "analista")
workflow.add_edge("analista", "optimizador")
workflow.add_edge("optimizador", "formateador")
workflow.add_edge("formateador", END)

multiagent_app = workflow.compile()

print("✅ Sistema multiagente compilado correctamente.")


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def ejecutar_analisis_inventario(solicitud: str = None) -> InventoryState:
    """Ejecuta el pipeline completo de análisis de inventario."""
    if not solicitud:
        solicitud = "Realiza un análisis completo del inventario actual de la ferretería"
    
    estado_inicial: InventoryState = {
        "solicitud": solicitud,
        "investigacion": "",
        "analisis": "",
        "optimizacion": "",
        "pdf_path": "",
    }
    
    print("=" * 70)
    print("AGENTE MULTIAGENTE - ANÁLISIS DE INVENTARIO FERRETERÍA")
    print("=" * 70)
    print(f"Solicitud: {solicitud}")
    print("=" * 70)
    
    estado_final: InventoryState = multiagent_app.invoke(estado_inicial)
    
    print("\n" + "=" * 70)
    print("PROCESO COMPLETADO")
    print("=" * 70)
    
    pdf_path = estado_final.get("pdf_path", "")
    if pdf_path and os.path.exists(pdf_path):
        print(f"✅ PDF generado exitosamente en:\n   {pdf_path}")
        print(f"\n📊 Para abrir el PDF: explorer {pdf_path}")
    else:
        print("⚠️  No se generó el PDF correctamente.")
    
    print("\n" + "=" * 70)
    print("RESUMEN DE ANÁLISIS")
    print("=" * 70)
    
    print("\n--- 📋 INVESTIGACIÓN (primeras 20 líneas) ---")
    investigacion = estado_final.get("investigacion", "")
    print("\n".join(investigacion.splitlines()[:20]))
    
    print("\n--- 📊 ANÁLISIS (primeras 20 líneas) ---")
    analisis = estado_final.get("analisis", "")
    print("\n".join(analisis.splitlines()[:20]))
    
    print("\n--- ⚙️  OPTIMIZACIONES (primeras 20 líneas) ---")
    optimizacion = estado_final.get("optimizacion", "")
    print("\n".join(optimizacion.splitlines()[:20]))
    
    return estado_final


# ============================================================================
# INTERFAZ INTERACTIVA
# ============================================================================

def menu_interactivo():
    """Menú interactivo para usar el sistema."""
    print("\n" + "=" * 70)
    print("MENU PRINCIPAL - ANÁLISIS DE INVENTARIO")
    print("=" * 70)
    print("1. Análisis completo del inventario")
    print("2. Análisis personalizado (ingresa tu pregunta)")
    print("3. Salir")
    print("=" * 70)
    
    opcion = input("Elige una opción (1-3): ").strip()
    
    if opcion == "1":
        ejecutar_analisis_inventario()
        return True
    elif opcion == "2":
        pregunta = input("¿Qué quieres analizar del inventario? ").strip()
        if pregunta:
            ejecutar_analisis_inventario(pregunta)
        else:
            print("Pregunta vacía.")
        return True
    elif opcion == "3":
        print("Adiós!")
        return False
    else:
        print("Opción no válida.")
        return True


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    while menu_interactivo():
        pass
