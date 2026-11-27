import pytest

from security_review_agent.rules import scan_java_code


@pytest.mark.parametrize(
    ("code", "rule_id", "line"),
    [
        (
            'statement.executeQuery("SELECT * FROM users WHERE id = " + userId);',
            "JAVA-SQLI-001",
            1,
        ),
        (
            'Runtime.getRuntime().exec("ping " + host);',
            "JAVA-CMDI-001",
            1,
        ),
        (
            'String apiKey = "hard-coded-secret";',
            "JAVA-SECRET-001",
            1,
        ),
        (
            'MessageDigest.getInstance("MD5");',
            "JAVA-CRYPTO-001",
            1,
        ),
        (
            "ObjectInputStream input = getInput();\nObject data = input.readObject();",
            "JAVA-DESER-001",
            2,
        ),
        (
            "public void checkServerTrusted(Certificate[] chain, String authType) {}",
            "JAVA-TLS-001",
            1,
        ),
    ],
)
def test_detects_security_patterns(code: str, rule_id: str, line: int) -> None:
    findings = scan_java_code(code)

    assert any(
        finding.rule_id == rule_id and finding.line == line for finding in findings
    )


def test_returns_no_findings_for_safe_sample() -> None:
    code = """
        PreparedStatement statement = connection.prepareStatement(
            "SELECT * FROM users WHERE id = ?");
        statement.setString(1, userId);
        MessageDigest.getInstance("SHA-256");
    """

    assert scan_java_code(code) == []


def test_orders_findings_by_line() -> None:
    code = (
        'MessageDigest.getInstance("SHA-1");\n'
        'statement.execute("SELECT * FROM users " + input);'
    )

    findings = scan_java_code(code)

    assert [finding.line for finding in findings] == [1, 2]
