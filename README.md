# Security Review Agent

Agente independiente en Python 3.11+ para revisar código Java mediante A2A
1.0 y JSON-RPC. El análisis determinista funciona sin credenciales ni servicios
externos.

## Reglas incluidas

- Concatenación de cadenas en llamadas JDBC de ejecución SQL.
- Concatenación de entrada en `Runtime.exec`.
- Credenciales asignadas directamente a literales de cadena.
- Uso de MD5 o SHA-1 como algoritmo de `MessageDigest`.
- Deserialización Java mediante `ObjectInputStream.readObject`.
- Implementaciones vacías de `checkServerTrusted`.

Las reglas basadas en patrones son una ayuda para una POC, no sustituyen un
análisis estático especializado ni una revisión manual.

## Ejecución local

Desde este directorio, con Python 3.11 o superior:

```powershell
uv sync --extra dev
uv run python -m security_review_agent
```

El servidor escucha en `http://localhost:8083`. La tarjeta A2A está en
`http://localhost:8083/a2a/card` y el endpoint JSON-RPC en
`http://localhost:8083/a2a`.

## Pruebas

```powershell
uv run python -m pytest
```

## Integración opcional con LLM

El análisis determinista no necesita LLM. Para habilitar una observación
complementaria usando la API de OpenAI, instalá el extra opcional y configurá
explícitamente `SECURITY_REVIEW_LLM_ENABLED=true`, `OPENAI_API_KEY` y,
opcionalmente, `OPENAI_MODEL` (por defecto `gpt-4o-mini`):

```powershell
python -m pip install -e ".[dev,llm]"
$env:SECURITY_REVIEW_LLM_ENABLED = "true"
$env:OPENAI_API_KEY = "<tu-clave>"
python -m security_review_agent
```

Al activar esta opción, el fragmento Java se envía al proveedor configurado
para el análisis complementario. Si la llamada falla, la tarea A2A se informa
como fallida; no se oculta el error ni se reemplazan los hallazgos deterministas.
