import pytest

from chained_validation.engine import ChainedValidationEngine


def test_valid_data_produces_no_errors():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")

    result = engine.validate({"nome": "Ana"})
    assert result.is_valid is True
    assert result.errors == {}


def test_failing_rule_produces_an_error_for_its_field():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")

    result = engine.validate({"nome": ""})
    assert result.is_valid is False
    assert result.errors_for("nome") == ["nome e obrigatorio"]


def test_chain_stops_at_first_failing_rule_for_same_field():
    engine = ChainedValidationEngine()
    engine.add_rule("email", lambda value, data: bool(value), "email e obrigatorio")
    engine.add_rule("email", lambda value, data: "@" in (value or ""), "email invalido")

    result = engine.validate({"email": ""})
    # so a primeira mensagem (obrigatorio) deve aparecer, nao as duas
    assert result.errors_for("email") == ["email e obrigatorio"]


def test_chain_continues_to_second_rule_when_first_passes():
    engine = ChainedValidationEngine()
    engine.add_rule("email", lambda value, data: bool(value), "email e obrigatorio")
    engine.add_rule("email", lambda value, data: "@" in (value or ""), "email invalido")

    result = engine.validate({"email": "sem-arroba"})
    assert result.errors_for("email") == ["email invalido"]


def test_different_fields_validate_independently():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")
    engine.add_rule("idade", lambda value, data: value is not None and value >= 18, "idade minima e 18")

    result = engine.validate({"nome": "", "idade": 10})
    assert result.errors_for("nome") == ["nome e obrigatorio"]
    assert result.errors_for("idade") == ["idade minima e 18"]


def test_failure_in_one_field_does_not_block_validation_of_another():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")
    engine.add_rule("idade", lambda value, data: value is not None and value >= 18, "idade minima e 18")

    result = engine.validate({"nome": "", "idade": 25})
    assert "nome" in result.errors
    assert "idade" not in result.errors


def test_rule_can_access_other_fields_via_data():
    engine = ChainedValidationEngine()
    engine.add_rule(
        "confirmacao_senha",
        lambda value, data: value == data.get("senha"),
        "as senhas nao coincidem",
    )

    result = engine.validate({"senha": "abc123", "confirmacao_senha": "diferente"})
    assert result.errors_for("confirmacao_senha") == ["as senhas nao coincidem"]


def test_empty_engine_with_no_rules_is_always_valid():
    engine = ChainedValidationEngine()
    result = engine.validate({"qualquer": "coisa"})
    assert result.is_valid is True


def test_errors_for_field_with_no_errors_returns_empty_list():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")

    result = engine.validate({"nome": "Ana"})
    assert result.errors_for("nome") == []


def test_missing_field_in_data_is_treated_as_none():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")

    result = engine.validate({})
    assert result.errors_for("nome") == ["nome e obrigatorio"]


def test_multiple_fields_each_with_their_own_chain():
    engine = ChainedValidationEngine()
    engine.add_rule("nome", lambda value, data: bool(value), "nome e obrigatorio")
    engine.add_rule("nome", lambda value, data: len(value or "") >= 3, "nome muito curto")
    engine.add_rule("email", lambda value, data: bool(value), "email e obrigatorio")

    result = engine.validate({"nome": "Jo", "email": "a@b.com"})
    assert result.errors_for("nome") == ["nome muito curto"]
    assert result.errors_for("email") == []
