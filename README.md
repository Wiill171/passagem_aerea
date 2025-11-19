# Passagem Aérea - Buscador e Alertas (Mock)

Projeto simples para buscar passagens (mock), configurar filtros mínimo/máximo e cadastrar metas de preço. Quando um preço encontrado atinge a meta, o sistema exibe um alerta no console.

Arquivos principais:

- `app.py` - CLI principal
- `searcher.py` - módulo que simula buscas de voos
- `storage.py` - armazenamento simples em `data.json`
- `notifier.py` - notificador (console)

Como usar:

Instale dependências (opcional):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Comandos:

- `python app.py set-filters --min 200 --max 800` — define filtros globais
- `python app.py add-target ORIG DEST YYYY-MM-DD PRICE` — adiciona uma meta de preço
- `python app.py list-targets` — lista metas
- `python app.py search ORIG DEST YYYY-MM-DD` — busca voos com filtros atuais
 - `python app.py search ORIG DEST YYYY-MM-DD` — busca voos com filtros atuais
	 - Opcional: `--min` e `--max` para sobrescrever os filtros salvos apenas para esta busca
- `python app.py monitor --interval 60` — inicia monitor que checa as metas a cada X segundos

Exemplo:

```bash
python app.py set-filters --max 500
python app.py add-target GRU CGH 2025-12-25 350
python app.py monitor --once
```

Notificações via WhatsApp
 - O projeto suporta envio via Twilio (WhatsApp). Configure as variáveis no `.env` ou no ambiente:
	 - `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM`, `TWILIO_WHATSAPP_TO`.
 - Há um arquivo de exemplo: `.env.example`.

Segurança e logs
 - As credenciais devem ser fornecidas via variáveis de ambiente (não versionar `.env`).
 - O arquivo de dados `data.json` é criado com permissões restritas quando possível.
 - Logs são emitidos no console; ajuste `APP_LOG_LEVEL` para `DEBUG` se necessário.

# passagem_aerea