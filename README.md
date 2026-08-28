# Monitor de Sites em Python

Projeto de monitoramento que verifica a disponibilidade e o tempo de resposta de sites, exibe o resultado no terminal e mantém um histórico estruturado em JSON Lines.

## Funcionalidades

- verificação de múltiplos sites via HTTP/HTTPS;
- medição do tempo de resposta em milissegundos;
- validação do status HTTP esperado;
- tratamento de timeout, erro HTTP e falha de conexão;
- execução única ou contínua em intervalos configuráveis;
- logs no terminal e em arquivo JSONL;
- códigos de saída adequados para automações;
- testes automatizados sem chamadas reais à internet;
- exibição de resumo com total de sites disponíveis e indisponíveis;
- alertas de indisponibilidade por webhook do Discord;

## Requisitos

- Python 3.10 ou superior;
- biblioteca `requests`.

## Instalação

No PowerShell, dentro da pasta do projeto:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Para desenvolver e executar os testes, instale a dependência opcional:

```powershell
python -m pip install -e ".[dev]"
pytest
```

## Configuração

Crie sua configuração a partir do exemplo:

```powershell
Copy-Item config.example.json config.json
```

Cada site possui nome, URL e o status HTTP considerado saudável:

```json
{
  "interval_seconds": 60,
  "timeout_seconds": 10,
  "sites": [
    {
      "name": "Meu site",
      "url": "https://example.com",
      "expected_status": 200
    }
  ]
}
```

## Uso

Uma única rodada de verificações:

```powershell
site-monitor --once
```

Monitoramento contínuo, interrompido com `Ctrl+C`:

```powershell
site-monitor
```

Também é possível executar sem instalar o comando, a partir da raiz do projeto:

```powershell
$env:PYTHONPATH = "src"
python -m site_monitor --config config.example.json --once
```

Os registros ficam em `logs/monitor.jsonl`. Cada linha é um objeto JSON, facilitando o envio futuro para ferramentas de observabilidade.



## Alertas pelo Discord

Crie um webhook nas configurações do canal do Discord e defina sua URL como variável de ambiente no PowerShell:

```powershell
$env:DISCORD_WEBHOOK_URL = "URL_DO_WEBHOOK"
```


Execute o monitor no mesmo terminal:

```powershell
python -m site_monitor --config config.example.json --once
```

O monitor envia alertas somente para sites indisponíveis. Se a variável não estiver configurada, funciona normalmente sem alertas.

> Não publique a URL real do webhook, pois ela contém um token secreto.



## Códigos de saída

- `0`: todos os sites responderam como esperado;
- `1`: ao menos um site está indisponível;
- `2`: erro de configuração.

## Estrutura

```text
monitor-de-sites/
|-- config.example.json
|-- pyproject.toml
|-- src/site_monitor/
|   |-- cli.py
|   |-- config.py
|   |-- logging_config.py
|   `-- monitor.py
|   |-- alerts.py
`-- tests/
```

## Próximas evoluções

- alertas por e-mail ou Slack;
- métricas no formato Prometheus;
- execução agendada em container;
- painel com histórico de disponibilidade;
