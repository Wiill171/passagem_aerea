import os
import logging
from typing import Dict

try:
    import importlib
    dotenv = importlib.import_module("dotenv")
    load_dotenv = getattr(dotenv, "load_dotenv")
    load_dotenv()
except Exception:
    # dotenv não está disponível; prosseguir sem carregar arquivo .env
    pass

LOGGER = logging.getLogger(__name__)


def _format_message(target: Dict, flight: Dict) -> str:
    return (
        f"Promoção encontrada!\n"
        f"Rota: {target['origin']} -> {target['dest']} em {target['date']}\n"
        f"Meta: R${target['target_price']}  |  Achei: R${flight['price']}\n"
        f"Voo: {flight['flight_id']} - {flight['airline']}\n"
        f"Partida: {flight['departure']}\n"
    )


def _send_whatsapp_via_twilio(message: str) -> bool:
    # Requer variáveis de ambiente: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN,
    # TWILIO_WHATSAPP_FROM (ex: 'whatsapp:+1415XXXX'), TWILIO_WHATSAPP_TO
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    from_ = os.getenv("TWILIO_WHATSAPP_FROM")
    to = os.getenv("TWILIO_WHATSAPP_TO")
    if not all([sid, token, from_, to]):
        LOGGER.debug("Credenciais Twilio/WhatsApp incompletas; pulando envio via Twilio")
        return False
    try:
        import importlib
        twilio_rest = importlib.import_module("twilio.rest")
        Client = getattr(twilio_rest, "Client")
    except Exception:
        LOGGER.exception("Biblioteca Twilio não instalada")
        return False

    try:
        client = Client(sid, token)
        client.messages.create(body=message, from_=from_, to=to)
        LOGGER.info("Mensagem WhatsApp enviada via Twilio")
        return True
    except Exception:
        LOGGER.exception("Falha ao enviar mensagem via Twilio")
        return False


def notify_target_hit(target: Dict, flight: Dict):
    msg = _format_message(target, flight)
    # Log sempre
    LOGGER.info("ALERTA: %s", msg.replace("\n", " | "))

    # tentar enviar via Twilio/WhatsApp, senão imprimir no console
    sent = _send_whatsapp_via_twilio(msg)
    if not sent:
        print("=" * 40)
        print(msg)
        print("=" * 40)
