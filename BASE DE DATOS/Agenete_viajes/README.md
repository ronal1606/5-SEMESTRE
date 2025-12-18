# 🚌✈️ Agente de Viajes con IA (LangChain + Gemini)

Prototipo de agente inteligente que busca y recomienda opciones de viaje en **bus** y **avión** usando **LangChain** y **Google Gemini 2.5 Flash**.

---

## 🎯 ¿Qué hace?

- Usa **IA de Google (Gemini)** para entender tus solicitudes en lenguaje natural
- **Decide automáticamente** si buscar buses, aviones, o ambos
- **Precios dinámicos en COP** que cambian según:
  - Día de la semana (fin de semana más caro)
  - Anticipación de compra (último momento +40%)
  - Horario (nocturno/madrugada más caro)
  - Demanda simulada (variación aleatoria)
- **Recomienda la mejor opción** considerando precio y duración

---

## 📦 Instalación

### Paso 1: Instalar dependencias

En **PowerShell**:

```powershell
python3.13 -m pip install langchain==1.0.7 langchain-google-genai ipywidgets --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

O usando el archivo `requirements.txt`:

```powershell
python3.13 -m pip install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

### Paso 2: Configurar API Key

Ya está configurada en el código con tu API key de Google. Si necesitas cambiarla, edita la línea:

```python
os.environ["GOOGLE_API_KEY"] = "AIzaSyDXN_6YJQHr2srRyvbz5ulw1EHi0VquA-A"
```

Consigue tu API key gratis en: https://ai.google.dev/

---

## 🚀 Uso

### Versión CLI (Consola - Recomendada)

```powershell
python3.13 .\agente_viajes_cli.py
```

**Ejemplo de uso:**
```
Tu solicitud: Quiero viajar de Bogotá a Bucaramanga
```

El agente buscará automáticamente opciones en bus y avión, y te dará una recomendación personalizada.

**Para salir:** escribe `salir` o presiona `Ctrl+C`

---

### Versión Notebook (con interfaz gráfica)

Para usar `agente_viajes.py` con widgets:

1. Abre **Jupyter Notebook** o **VS Code con extensión de Jupyter**
2. Crea un nuevo notebook
3. Copia el contenido de `agente_viajes.py`
4. Ejecuta las celdas

Verás una interfaz con:
- Campo de texto para escribir tu solicitud
- Botón "Atender solicitud"
- Área de respuesta del agente

---

## 🧩 Estructura del proyecto

```
📁 Nueva carpeta/
├── agente_viajes_cli.py      # Versión CLI (consola)
├── agente_viajes.py           # Versión Notebook (widgets)
├── requirements.txt           # Dependencias
├── GUIA_AGENTE_VIAJES.md     # Guía técnica detallada
└── README.md                  # Este archivo
```

---

## 🛠️ Cómo funciona (técnico)

### 1. **LangChain Agent**
```python
agent = create_agent(
    model=ChatGoogleGenerativeAI(model="gemini-2.5-flash"),
    tools=[buscar_viajes_bus, buscar_viajes_avion],
    system_prompt="Eres un asistente de viajes..."
)
```

### 2. **Tools (herramientas)**
- `buscar_viajes_bus(origen, destino)` → Genera opciones de buses con precios dinámicos
- `buscar_viajes_avion(origen, destino)` → Genera opciones de vuelos con precios dinámicos

### 3. **Function Calling**
El agente de Gemini:
1. Lee tu solicitud
2. Decide qué herramientas usar
3. Llama a `buscar_viajes_bus()` y/o `buscar_viajes_avion()`
4. Analiza los resultados
5. Genera una respuesta en lenguaje natural con recomendaciones

---

## 💡 Ejemplos de solicitudes

```
✅ "Quiero viajar de Bogotá a Bucaramanga"
✅ "Busca buses de Medellín a Cali"
✅ "Necesito un vuelo de Cartagena a Bogotá"
✅ "Opciones para ir de Cali a Barranquilla en bus o avión"
✅ "Cuál es la opción más barata para viajar a Medellín"
```

---

## 📊 Precios de ejemplo (varían en cada ejecución)

| Transporte | Rango de precios | Duración |
|-----------|-----------------|----------|
| **Bus** | $72,000 - $230,000 COP | 7-10.5 horas |
| **Avión** | $285,000 - $770,000 COP | 1.3-1.8 horas |

Los precios se calculan dinámicamente con algoritmos que simulan:
- Demanda del mercado
- Temporada alta/baja
- Compra anticipada vs última hora

---

## 🎓 Para explicar en clase

**Conceptos clave:**

1. **Agente de IA**: No solo responde, también decide qué herramientas usar
2. **Function Calling**: Gemini ejecuta funciones de Python automáticamente
3. **LangChain**: Framework que facilita construir aplicaciones con LLMs
4. **Pricing dinámico**: Algoritmos que simulan variación de precios reales

**Diferencia con ChatGPT básico:**
- ❌ ChatGPT: Solo texto, sin acceso a herramientas
- ✅ Este agente: Ejecuta código Python, consulta datos, hace cálculos

---

## ⚠️ Notas importantes

- Los precios son **simulados** (no vienen de APIs reales de transporte)
- Cada ejecución genera precios **diferentes** para simular búsqueda real
- Requiere **conexión a internet** para comunicarse con Gemini
- La API de Google tiene límite gratuito: ~60 requests/minuto

---

## 🔧 Solución de problemas

### Error de certificados SSL
```powershell
$env:REQUESTS_CA_BUNDLE = ''; $env:CURL_CA_BUNDLE = ''
python3.13 -m pip install langchain==1.0.7 langchain-google-genai --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

### Error "No module named 'langchain'"
Asegúrate de instalar las dependencias primero (ver Paso 1).

### Error de API Key
Verifica que tu API key sea válida en https://ai.google.dev/

---

## 📝 Licencia

Prototipo educativo - Diciembre 2025

---

## 👨‍💻 Autor

Desarrollado como ejemplo de agente de IA con LangChain y Google Gemini.
