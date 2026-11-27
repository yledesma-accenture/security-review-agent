import re
from dataclasses import dataclass
from typing import Pattern

from security_review_agent.findings import Finding


@dataclass(frozen=True)
class SecurityRule:
    rule_id: str
    severity: str
    pattern: Pattern[str]
    description: str
    recommendation: str
    line_group: int = 0


RULES = (
    SecurityRule(
        rule_id="JAVA-SQLI-001",
        severity="HIGH",
        pattern=re.compile(
            r"\.\s*(?:executeQuery|executeUpdate|execute|executeLargeUpdate)"
            r"\s*\(\s*\"(?:[^\"\\]|\\.)*\"\s*\+",
            re.IGNORECASE,
        ),
        description="Posible inyección SQL por concatenación en una llamada JDBC.",
        recommendation=(
            "Usar PreparedStatement con parámetros enlazados en lugar de "
            "concatenar datos en la consulta."
        ),
    ),
    SecurityRule(
        rule_id="JAVA-CMDI-001",
        severity="HIGH",
        pattern=re.compile(
            r"Runtime\s*\.\s*getRuntime\s*\(\s*\)\s*\.\s*exec\s*"
            r"\([^;\r\n]*\+",
        ),
        description="Posible inyección de comandos en Runtime.exec.",
        recommendation=(
            "Evitar construir comandos con datos concatenados; validar "
            "estrictamente la entrada y preferir ProcessBuilder con argumentos."
        ),
    ),
    SecurityRule(
        rule_id="JAVA-SECRET-001",
        severity="HIGH",
        pattern=re.compile(
            r"\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)"
            r"\b\s*=\s*\"[^\"\r\n]{4,}\"",
            re.IGNORECASE,
        ),
        description="Posible credencial codificada directamente en el código.",
        recommendation=(
            "Obtener el secreto desde un gestor de secretos o configuración "
            "protegida; no incluir credenciales en el repositorio."
        ),
    ),
    SecurityRule(
        rule_id="JAVA-CRYPTO-001",
        severity="MEDIUM",
        pattern=re.compile(
            r"MessageDigest\s*\.\s*getInstance\s*\(\s*\"(?:MD5|SHA-?1)\"\s*\)",
            re.IGNORECASE,
        ),
        description="Se solicitó un algoritmo hash criptográfico débil.",
        recommendation=(
            "Usar SHA-256 o un algoritmo más fuerte, según el propósito; "
            "para contraseñas, usar una función de derivación como Argon2id."
        ),
    ),
    SecurityRule(
        rule_id="JAVA-DESER-001",
        severity="HIGH",
        pattern=re.compile(
            r"\bObjectInputStream\b[\s\S]{0,500}?(\.\s*readObject\s*\()",
        ),
        description="Deserialización Java potencialmente insegura con readObject.",
        recommendation=(
            "Evitar deserializar datos no confiables; preferir formatos de "
            "datos seguros y restringir clases permitidas si es imprescindible."
        ),
        line_group=1,
    ),
    SecurityRule(
        rule_id="JAVA-TLS-001",
        severity="HIGH",
        pattern=re.compile(
            r"checkServerTrusted\s*\([^)]*\)\s*\{\s*\}",
            re.DOTALL,
        ),
        description="El validador de certificados TLS parece aceptar cualquier certificado.",
        recommendation=(
            "Validar la cadena de certificados con un TrustManager confiable; "
            "no desactivar la validación TLS."
        ),
    ),
)


def scan_java_code(code: str) -> list[Finding]:
    findings: list[Finding] = []
    for rule in RULES:
        for match in rule.pattern.finditer(code):
            line = code.count("\n", 0, match.start(rule.line_group)) + 1
            findings.append(
                Finding(
                    rule_id=rule.rule_id,
                    severity=rule.severity,
                    line=line,
                    description=rule.description,
                    recommendation=rule.recommendation,
                )
            )
    return sorted(findings, key=lambda finding: (finding.line, finding.rule_id))
