# Chained Validation Engine

Motor de validacao configuravel onde regras sao encadeadas por campo:
dentro de um mesmo campo, a cadeia para na primeira regra que falhar;
entre campos diferentes, a validacao e independente, agregando todos
os erros do formulario de uma vez.

## Funcionalidades

- `add_rule(field_name, check, message)`: adiciona uma regra de
  validacao a cadeia de um campo; `check` recebe o valor do campo e o
  dicionario de dados completo (permitindo validacoes que dependem de
  outros campos, como confirmacao de senha).
- `validate(data)`: executa todas as cadeias e retorna um
  `ValidationResult` com os erros agregados por campo.
- `ValidationResult.is_valid` / `errors_for(field_name)`: introspeccao
  do resultado.

## Problema resolvido

Validar um formulario com multiplas regras por campo (ex: "obrigatorio"
e depois "formato valido" para o mesmo campo de email) sem encadeamento
produz mensagens redundantes e confusas: reportar ao mesmo tempo "email
e obrigatorio" E "formato de email invalido" quando o campo esta
simplesmente vazio nao ajuda o usuario, que ve duas mensagens sobre o
mesmo problema. Por outro lado, parar a validacao do FORMULARIO INTEIRO
na primeira falha forca o usuario a corrigir um erro por vez atraves de
varias submissoes. Este motor resolve os dois problemas ao mesmo tempo:
encadeia (para na primeira falha) DENTRO de cada campo, mas continua
validando os demais campos independentemente, entregando de uma vez a
lista completa de problemas reais do formulario.

## Arquitetura

- `src/chained_validation/engine.py` — `ChainedValidationEngine`:
  mantem `_rules_by_field`, um dicionario de campo para lista ordenada
  de `ValidationRule`; `validate()` itera cada campo e usa `break` ao
  encontrar a primeira regra que falha naquele campo, sem interromper
  o loop externo sobre os demais campos.

## Instalacao

```powershell
pip install -r requirements.txt
```

## Uso

```python
from chained_validation.engine import ChainedValidationEngine

engine = ChainedValidationEngine()
engine.add_rule("email", lambda v, data: bool(v), "email e obrigatorio")
engine.add_rule("email", lambda v, data: "@" in (v or ""), "email invalido")
engine.add_rule(
    "confirmacao_senha",
    lambda v, data: v == data.get("senha"),
    "as senhas nao coincidem",
)

resultado = engine.validate({"email": "", "senha": "abc123", "confirmacao_senha": "xyz"})
if not resultado.is_valid:
    print(resultado.errors)  # {'email': ['email e obrigatorio'], 'confirmacao_senha': [...]}
```

## Testes

```powershell
pytest -v
```

11 testes cobrindo dados validos, falha simples, encadeamento parando
na primeira falha, continuacao da cadeia quando a primeira regra passa,
independencia entre campos diferentes, regras que acessam outros
campos via `data`, motor sem regras, campo ausente tratado como `None`
e multiplos campos com suas proprias cadeias.

## Limitacoes conhecidas

- Nao suporta validacoes assincronas (ex: verificar unicidade de email
  contra um banco de dados) nem mensagens de erro parametrizadas com
  os valores invalidos.
- A ordem de validacao entre campos diferentes segue a ordem de insercao
  no dicionario Python (ordem de insercao garantida desde o Python
  3.7), mas o resultado agregado nao depende dessa ordem.

## Licenca

MIT
