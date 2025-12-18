# Guía detallada - Multiagente de Inventario (Ferretería)

## Resumen rápido
- 4 agentes encadenados: Investigador → Analista → Optimizador → Formateador (PDF).
- LLM: gemini-2.5-flash.
- API backend: http://localhost:3000 (productos, ventas, detalleVentas, categorias).
- Estado compartido: `solicitud`, `investigacion`, `analisis`, `optimizacion`, `pdf_path`.

## Mapa del archivo principal
- Archivo: [agente-ferreteria/agente_multiagente_inventario.py](agente-ferreteria/agente_multiagente_inventario.py)
- Estado (TypedDict): [líneas 55-71](agente-ferreteria/agente_multiagente_inventario.py#L55-L71)
- LLM (Gemini): [líneas 137-141](agente-ferreteria/agente_multiagente_inventario.py#L137-L141)
- Construcción del grafo: [líneas 367-386](agente-ferreteria/agente_multiagente_inventario.py#L367-L386)
- Ejecución (pipeline): [líneas 390-434](agente-ferreteria/agente_multiagente_inventario.py#L390-L434)
- Menú interactivo: [líneas 438-470](agente-ferreteria/agente_multiagente_inventario.py#L438-L470)

## Agentes y sus secciones

### 1) Agente Investigador
- Prompt y creación: [líneas 143-176](agente-ferreteria/agente_multiagente_inventario.py#L143-L176)
- Tools que puede usar (llaman a la API):
   - `obtener_productos` [líneas 73-82](agente-ferreteria/agente_multiagente_inventario.py#L73-L82)
   - `obtener_ventas` [líneas 85-93](agente-ferreteria/agente_multiagente_inventario.py#L85-L93)
   - `obtener_detalles_ventas` [líneas 96-104](agente-ferreteria/agente_multiagente_inventario.py#L96-L104)
   - `obtener_categorias` [líneas 107-114](agente-ferreteria/agente_multiagente_inventario.py#L107-L114)
- Nodo que lo ejecuta: `nodo_investigador` [líneas 216-238](agente-ferreteria/agente_multiagente_inventario.py#L216-L238)
- Salida guardada en el estado: `investigacion`

### 2) Agente Analista
- Prompt y creación: [líneas 180-208](agente-ferreteria/agente_multiagente_inventario.py#L180-L208)
- Tools que puede usar:
   - `contar_productos_por_categoria` [líneas 126-142](agente-ferreteria/agente_multiagente_inventario.py#L126-L142)
   - `calcular_ingresos_por_producto` [líneas 145-169](agente-ferreteria/agente_multiagente_inventario.py#L145-L169)
- Nodo: `nodo_analista` [líneas 240-266](agente-ferreteria/agente_multiagente_inventario.py#L240-L266)
- Salida: `analisis`

### 3) Agente Optimizador
- Prompt y creación: [líneas 210-237](agente-ferreteria/agente_multiagente_inventario.py#L210-L237)
- Tools:
   - `identificar_productos_bajo_movimiento` [líneas 171-190](agente-ferreteria/agente_multiagente_inventario.py#L171-L190)
   - `sugerir_nivel_stock` [líneas 193-219](agente-ferreteria/agente_multiagente_inventario.py#L193-L219)
- Nodo: `nodo_optimizador` [líneas 268-297](agente-ferreteria/agente_multiagente_inventario.py#L268-L297)
- Salida: `optimizacion`

### 4) Agente Formateador (PDF)
- Prompt y creación: [líneas 239-274](agente-ferreteria/agente_multiagente_inventario.py#L239-L274)
- Tool principal: `generar_pdf_reporte` [líneas 221-275](agente-ferreteria/agente_multiagente_inventario.py#L221-L275)
- Nodo: `nodo_formateador` [líneas 299-365](agente-ferreteria/agente_multiagente_inventario.py#L299-L365)
- Salida: `pdf_path` (archivo `reporte_inventario.pdf`)

## Flujo del grafo (LangGraph)
1. `investigador` → 2. `analista` → 3. `optimizador` → 4. `formateador` → `END`
- Definición y edges: [líneas 367-386](agente-ferreteria/agente_multiagente_inventario.py#L367-L386)
- Compilación: `multiagent_app = workflow.compile()`

## Cómo se ejecuta el pipeline
- Función `ejecutar_analisis_inventario`: arma el estado inicial, llama al grafo y muestra resúmenes [líneas 390-434](agente-ferreteria/agente_multiagente_inventario.py#L390-L434).
- Menú `menu_interactivo`: opciones 1) análisis completo 2) pregunta personalizada 3) salir [líneas 438-470](agente-ferreteria/agente_multiagente_inventario.py#L438-L470).
- `__main__`: loop del menú [líneas 474-476](agente-ferreteria/agente_multiagente_inventario.py#L474-L476).

## Qué hace cada nodo (resumen)
- **nodo_investigador**: llama tools de API, arma resumen → guarda en `investigacion`.
- **nodo_analista**: procesa lo anterior con herramientas de análisis → `analisis`.
- **nodo_optimizador**: combina investigación + análisis, recomienda stocks y acciones → `optimizacion`.
- **nodo_formateador**: construye markdown y PDF → `pdf_path`.

## Cómo ejecutar (pasos)
1) Backend activo:
```bash
cd api-ferreteria
node index.js
```
2) Multiagente:
```bash
cd agente-ferreteria
python agente_multiagente_inventario.py
```
3) Menú: opción 1 (completo) u opción 2 (pregunta personalizada).

## Dependencias
```bash
pip install langchain langchain-google-genai requests reportlab langgraph
```

## Cuota Gemini
- Free tier: ~20 requests/día, se renueva cada 24h. Si sale 429, esperar al día siguiente o usar cuenta de pago.
