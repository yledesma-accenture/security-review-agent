# Security Review Agent

Agente [A2A](https://a2a-protocol.org) (Agent2Agent) hecho con **Python** que revisa la **seguridad** de un fragmento de código Java y devuelve sus hallazgos. El análisis determinista funciona sin credenciales ni servicios externos.

Forma parte de una prueba de concepto con los SDK de A2A, donde un orquestador en Java consulta a varios agentes, escritos en distintos lenguajes, en paralelo:

| Repo | Rol | Tecnología | Puerto |
|------|-----|-----------|--------|
| [`code-review-orchestrator`](https://github.com/yledesma-accenture/code-review-orchestrator) | Orquestador / cliente A2A | Java + Spring Boot | 8080 |
| [`quality-review-agent`](https://github.com/yledesma-accenture/quality-review-agent) | Agente de calidad | Java + Spring Boot | 8081 |
| `security-review-agent` (este) | Agente de seguridad | Python | 8083 |

## Qué hace

Recibe código como texto y le aplica reglas basadas en patrones (`rules.py`). Cada hallazgo lleva el identificador de la regla:

| Regla | Qué detecta |
|-------|-------------|
| `JAVA-SQLI-001` | Concatenación de cadenas en llamadas JDBC de ejecución SQL |
| `JAVA-CMDI-001` | Concatenación de entrada en `Runtime.exec` |
| `JAVA-SECRET-001` | Credenciales asignadas directamente a literales de cadena |
| `JAVA-CRYPTO-001` | Uso de MD5 o SHA-1 como algoritmo de `MessageDigest` |
| `JAVA-DESER-001` | Deserialización Java mediante `ObjectInputStream.readObject` |
| `JAVA-TLS-001` | Implementaciones vacías de `checkServerTrusted` |

Si ninguna regla coincide, responde "No se detectaron problemas de seguridad con las reglas actuales."

Las reglas son una ayuda para una prueba de concepto: no sustituyen un análisis estático especializado ni una revisión manual.

## Cómo está armado

- **SDK**: `a2a-sdk` 1.3.1 para Python (protocolo A2A 1.0, JSON-RPC), con servidor Starlette/uvicorn.
- **`app.py`**: crea la aplicación y publica la `AgentCard`.
- **`executor.py`**: recibe el mensaje del usuario, llama a `ReviewService` y publica el resultado como artefacto de la tarea.
- **`review_service.py`**: junta los hallazgos de `rules.py` y, si está activada, la observación opcional del LLM.

| Ruta | Qué es |
|------|--------|
| `/a2a/card` | `AgentCard` (descubrimiento) |
| `/a2a` | Endpoint JSON-RPC (`SendMessage`) |

Este agente publica su tarjeta en `/a2a/card`, no en la ruta estándar `/.well-known/agent-card.json` que usa el agente de calidad. Por eso el orquestador tiene un `context-path` configurable por agente.

## Requisitos

- Python 3.11 o superior
- [uv](https://docs.astral.sh/uv/)

## Cómo correrlo

Desde este directorio:

```powershell
uv sync --extra dev
```

```powershell
uv run python -m security_review_agent
```

El servidor escucha en `http://localhost:8083`. Para ver su tarjeta:

```powershell
curl http://localhost:8083/a2a/card
```

El puerto y el host se pueden cambiar con las variables de entorno `PORT` (por defecto `8083`) y `HOST` (por defecto `0.0.0.0`). Si cambias el puerto, actualiza también la URL de la tarjeta y `agents.security.servlet.url` en el orquestador.

Tests:

```powershell
uv run python -m pytest
```

## Probarlo de punta a punta

Lo normal es usarlo a través del orquestador (puerto 8080), que descubre la tarjeta y le manda el mensaje:

```powershell
curl -X POST http://localhost:8080/reviews/security `
  -H "Content-Type: text/plain" `
  --data-binary 'public class UserDao { void find(Statement s, String input) throws Exception { s.executeQuery("SELECT * FROM users WHERE name = ''" + input + "''"); } }'
```

Si este agente está apagado, el orquestador igual responde: en `/reviews/all` el resultado queda en `PARTIAL` y la parte de seguridad aparece como `FAILED`, mientras que la de calidad se completa con normalidad.

La colección de [Bruno](https://www.usebruno.com) está en la carpeta `bruno/` del repo del orquestador.

## Integración opcional con LLM

El análisis determinista no necesita LLM. Para habilitar una observación complementaria usando la API de OpenAI, instala el extra opcional y configura explícitamente `SECURITY_REVIEW_LLM_ENABLED=true`, `OPENAI_API_KEY` y, opcionalmente, `OPENAI_MODEL` (por defecto `gpt-4o-mini`):

```powershell
uv sync --extra dev --extra llm
$env:SECURITY_REVIEW_LLM_ENABLED = "true"
$env:OPENAI_API_KEY = "<tu-clave>"
uv run python -m security_review_agent
```

Al activar esta opción, el fragmento Java se envía al proveedor configurado para el análisis complementario. Si la llamada falla, la tarea A2A se informa como fallida: no se oculta el error ni se reemplazan los hallazgos deterministas.

## Stack

- Python 3.11+
- `a2a-sdk[http-server]` 1.3.1
- uvicorn
- Protocolo A2A 1.0
