from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    line: int
    description: str
    recommendation: str

    def format(self) -> str:
        return (
            f"[{self.severity}] {self.rule_id} (línea {self.line}): "
            f"{self.description}\n"
            f"  Recomendación: {self.recommendation}"
        )
