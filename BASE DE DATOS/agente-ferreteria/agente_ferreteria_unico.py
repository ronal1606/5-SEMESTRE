#!/usr/bin/env python3
#!/usr/bin/env python3

"""
Agente CLI para la API 'api-ferreteria' usando LangChain + Google Gemini.

Este archivo configura un agente que recibe instrucciones en lenguaje natural
y, mediante herramientas (`@tool`), ejecuta operaciones CRUD sobre los
recursos de la API (empleados, cargos, marcas, categorias, productos, clientes,
ventas, detalle-ventas). El modelo (Gemini) decide qué herramientas usar.

USO:
  - Instala dependencias: `python -m pip install langchain langchain-google-genai requests`
  - Ejecuta: `python agente_ferreteria_unico.py`

NOTA: La API key de Google Gemini está hardcodeada por petición explícita.
"""

import os
import sys
import json
import random
import string
import requests
from datetime import datetime, timezone

# Hardcodeada por petición del usuario (no recomendado para producción)
os.environ["GOOGLE_API_KEY"] = "AIzaSyDXN_6YJQHr2srRyvbz5ulw1EHi0VquA-A"

try:
    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
    print("Faltan dependencias. Instala con:")
    print("python -m pip install langchain langchain-google-genai requests")
    sys.exit(1)

DEFAULT_BASE = "http://localhost:3000"


def api_request(method, path, **kwargs):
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


def pretty_str(obj):
    try:
        return json.dumps(obj, ensure_ascii=False, indent=2)
    except Exception:
        return str(obj)


# ======= Tools para LangChain =======
@tool
def listar(recurso: str) -> str:
    """Lista todos los elementos de un recurso (empleados, cargos, etc.)."""
    print(f"[TOOL] listar llamado con recurso='{recurso}'")
    res = api_request('GET', f"/{recurso}")
    if isinstance(res, dict):
        status = res.get('status', 'ok')
    else:
        status = 'ok'
    print(f"[TOOL] listar -> response status: {status}")
    return pretty_str(res)


@tool
def mostrar(recurso: str, id_: str) -> str:
    """Muestra un recurso por ID."""
    print(f"[TOOL] mostrar llamado con recurso='{recurso}', id='{id_}'")
    res = api_request('GET', f"/{recurso}/{id_}")
    if isinstance(res, dict):
        status = res.get('status', 'ok')
    else:
        status = 'ok'
    print(f"[TOOL] mostrar -> response status: {status}")
    return pretty_str(res)


@tool
def crear(recurso: str, payload_json: str) -> str:
    """Crea un recurso a partir de un JSON (string)."""
    try:
        payload = json.loads(payload_json)
    except Exception as e:
        return f"Payload inválido: {e}"
    print(f"[TOOL] crear llamado con recurso='{recurso}' payload={payload}")

    # Autocompletar campos para empleados
    def generate_password(length=8):
        alphabet = string.ascii_letters + string.digits
        return ''.join(random.choice(alphabet) for _ in range(length))

    def generate_phone():
        # Genera un teléfono simple de 9 dígitos
        return ''.join(random.choice(string.digits) for _ in range(9))

    def resolve_cargo_id(cargo_name: str):
        """Busca un cargo por nombre; si no existe lo crea y devuelve su id."""
        if not cargo_name:
            return None
        cargos = api_request('GET', '/cargos')
        if isinstance(cargos, dict) and cargos.get('error'):
            return None
        try:
            for c in cargos:
                nombre = c.get('nombre') or c.get('nombreCargo') or c.get('nombre')
                if nombre and nombre.lower() == cargo_name.lower():
                    return c.get('_id') or c.get('id')
        except Exception:
            pass
        # No encontrado: intentar crear
        create_resp = api_request('POST', '/cargos', json={'nombre': cargo_name})
        if isinstance(create_resp, dict) and create_resp.get('_id'):
            return create_resp.get('_id')
        # si la API devolvió error con data, intentar extraer id
        if isinstance(create_resp, dict) and create_resp.get('error') and isinstance(create_resp.get('error'), dict):
            return create_resp.get('error').get('_id')
        return None

    if recurso.lower() in ['empleados', 'empleado', 'empleado']:
        # Normalizar y completar campos
        # Sexo: un carácter (M/F)
        sexo = payload.get('sexo') or payload.get('genero')
        if sexo:
            s = str(sexo).strip().lower()
            if s.startswith('m'):
                payload['sexo'] = 'M'
            elif s.startswith('f'):
                payload['sexo'] = 'F'
            else:
                payload['sexo'] = s[:1].upper()

        # Clave
        if not payload.get('clave'):
            payload['clave'] = generate_password(8)

        # Fecha de ingreso (timezone-aware)
        if not payload.get('fecha_ingreso') and not payload.get('fechaIngreso'):
            payload['fecha_ingreso'] = datetime.now(timezone.utc).strftime('%Y-%m-%d')

        # Direccion y telefono: autocompletar si faltan
        if not payload.get('direccion'):
            payload['direccion'] = 'Calle Falsa 123'
        if not payload.get('telefono'):
            payload['telefono'] = generate_phone()

        # idcargo: aceptar 'cargo' o 'cargo_nombre' como nombre humano
        if not payload.get('idcargo'):
            cargo_name = payload.get('cargo') or payload.get('cargo_nombre') or payload.get('cargoNombre')
            if cargo_name:
                cid = resolve_cargo_id(cargo_name)
                if cid:
                    payload['idcargo'] = cid

    res = api_request('POST', f"/{recurso}", json=payload)
    status = res.get('status') if isinstance(res, dict) else None
    print(f"[TOOL] crear -> response status: {status or 'ok'}")

    # Si la API devolvió error y estamos creando empleados, intentar reintentar
    # (algunas APIs devuelven 4xx con mensajes sobre campos faltantes)
    if recurso.lower() in ['empleados', 'empleado'] and isinstance(res, dict) and status and int(status) >= 400:
        print("[TOOL] crear -> la API devolvió error; reintentando con campos obligatorios completados...")
        # Asegurar direccion y telefono
        if not payload.get('direccion'):
            payload['direccion'] = 'Calle Falsa 123'
        if not payload.get('telefono'):
            payload['telefono'] = generate_phone()
        res2 = api_request('POST', f"/{recurso}", json=payload)
        print(f"[TOOL] crear retry -> response status: {res2.get('status', 'ok')}")
        return pretty_str(res2)

    return pretty_str(res)


@tool
def eliminar(recurso: str, id_: str) -> str:
    """Elimina un recurso por ID."""
    print(f"[TOOL] eliminar llamado con recurso='{recurso}', id='{id_}'")
    res = api_request('DELETE', f"/{recurso}/{id_}")
    if isinstance(res, dict):
        status = res.get('status', 'ok')
    else:
        status = 'ok'
    print(f"[TOOL] eliminar -> response status: {status}")
    return pretty_str(res)


@tool
def eliminar_por_nombre(recurso: str, nombre: str) -> str:
    """Busca por nombre en el recurso y elimina la coincidencia única.

    - Si hay una sola coincidencia, la elimina y devuelve el resultado.
    - Si hay varias, devuelve un listado de candidatos (id + nombre).
    - Si no hay coincidencias, lo indica.
    """
    print(f"[TOOL] eliminar_por_nombre llamado con recurso='{recurso}', nombre='{nombre}'")
    lista = api_request('GET', f"/{recurso}")
    if isinstance(lista, dict) and lista.get('error'):
        return pretty_str(lista)

    # Buscar coincidencias por nombre (insensible a mayúsc/minúsc)
    matches = []
    try:
        for item in lista:
            n = (item.get('nombre') or item.get('nombreCompleto') or '')
            if n and n.strip().lower() == nombre.strip().lower():
                matches.append(item)
    except Exception:
        return "Error al procesar la lista de recursos."

    if not matches:
        return f"No se encontraron coincidencias para nombre '{nombre}'."
    if len(matches) > 1:
        # Devolver candidatos para que el usuario elija
        candidates = [{'id': m.get('_id') or m.get('id'), 'nombre': m.get('nombre')} for m in matches]
        return pretty_str({'candidatos': candidates})

    # Un solo match: eliminar
    target = matches[0]
    id_ = target.get('_id') or target.get('id')
    if not id_:
        return "No se pudo obtener el id del recurso para eliminar."
    print(f"[TOOL] eliminar_por_nombre -> eliminando id={id_}")
    res = api_request('DELETE', f"/{recurso}/{id_}")
    if isinstance(res, dict):
        status = res.get('status', 'ok')
    else:
        status = 'ok'
    print(f"[TOOL] eliminar_por_nombre -> response status: {status}")
    return pretty_str(res)


# Configurar modelo Gemini y agente
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)

SYSTEM_PROMPT = (
    "Eres un asistente en español conectado a una API REST de ferretería. "
    "Dispones de las herramientas: listar(recurso), mostrar(recurso,id), crear(recurso,payload_json), eliminar(recurso,id) y eliminar_por_nombre(recurso,nombre). "
    "Cuando el usuario pida operaciones sobre empleados, cargos, marcas, categorias, productos, clientes, ventas o detalle-ventas, decide qué herramienta usar y llama a la herramienta con los argumentos apropiados. "
    "Responde con texto claro y conciso sobre el resultado de la operación."
)

agent = create_agent(model=model, tools=[listar, mostrar, crear, eliminar, eliminar_por_nombre], system_prompt=SYSTEM_PROMPT)


def main():
    print("=" * 60)
    print("AGENTE FERRETERÍA — LangChain + Gemini")
    print("=" * 60)
    print()
    while True:
        try:
            solicitud = input("Tu solicitud (o 'salir' para terminar): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSaliendo...")
            break
        if not solicitud:
            continue
        if solicitud.lower() in ["salir", "exit", "quit"]:
            print("Adiós")
            break

        print("\nProcesando con Gemini...\n")
        try:
            print(f"[DEBUG] invocando agent.invoke, tipo de agent={type(agent)}")
            result = agent.invoke({"messages": [{"role": "user", "content": solicitud}]})
            # El resultado de agent.invoke puede variar (dict, objeto o lista). Normalizamos.
            mensajes = []
            if isinstance(result, dict):
                mensajes = result.get("messages") or result.get("output") or []
            elif hasattr(result, "messages"):
                mensajes = getattr(result, "messages") or []
            elif isinstance(result, list):
                mensajes = result
            else:
                # Fallback: usar string del resultado
                mensajes = [result]

            if not mensajes:
                print("El agente no devolvió mensajes.\n")
                continue
            ultimo = mensajes[-1]
            # Extraer contenido de manera segura
            if isinstance(ultimo, dict):
                contenido = ultimo.get("content") or ultimo.get("text") or pretty_str(ultimo)
            else:
                contenido = getattr(ultimo, "content", None) or getattr(ultimo, "text", None) or str(ultimo)
            print("=" * 60)
            print("RESPUESTA DEL AGENTE:")
            print("=" * 60)
            print(contenido)
            print("=" * 60)
            print()
        except Exception as e:
            import traceback
            print("[ERROR] agent.invoke lanzó una excepción:")
            traceback.print_exc()
            # Mostrar también el tipo/valor de 'result' si existe en el scope
            try:
                print(f"[DEBUG] resultado parcial: {repr(result)[:1000]}")
            except Exception:
                pass
            print()
            continue


if __name__ == '__main__':
    main()

