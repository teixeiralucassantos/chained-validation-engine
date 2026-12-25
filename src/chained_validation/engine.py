from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass
class ValidationRule:
    field_name: str
    check: Callable[[Any, dict], bool]
    message: str


@dataclass
class ValidationResult:
    errors: Dict[str, List[str]] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return not self.errors

    def errors_for(self, field_name: str) -> List[str]:
        return self.errors.get(field_name, [])


class ChainedValidationEngine:
    """Motor de validacao configuravel onde regras sao encadeadas POR
    CAMPO: dentro de um mesmo campo, as regras rodam na ordem em que
    foram adicionadas e param na primeira que falhar (evitando, por
    exemplo, reportar 'formato de email invalido' e 'email nao pode
    estar vazio' ao mesmo tempo quando o campo simplesmente esta vazio
    -- so a primeira mensagem relevante e reportada). Entre campos
    DIFERENTES, porem, a validacao e independente: uma falha no campo
    'email' nao impede que o campo 'idade' tambem seja validado e
    reporte seu proprio erro.

    O resultado agrega os erros de TODOS os campos de uma vez, dando ao
    usuario final uma lista completa do que precisa ser corrigido em
    um unico formulario, em vez de forca-lo a corrigir um erro por vez
    atraves de varias submissoes.
    """

    def __init__(self):
        self._rules_by_field: Dict[str, List[ValidationRule]] = {}

    def add_rule(self, field_name: str, check: Callable[[Any, dict], bool], message: str) -> None:
        self._rules_by_field.setdefault(field_name, []).append(
            ValidationRule(field_name=field_name, check=check, message=message)
        )

    def validate(self, data: dict) -> ValidationResult:
        result = ValidationResult()

        for field_name, rules in self._rules_by_field.items():
            value = data.get(field_name)
            for rule in rules:
                if not rule.check(value, data):
                    result.errors.setdefault(field_name, []).append(rule.message)
                    break  # encadeamento: para na primeira falha deste campo

        return result
