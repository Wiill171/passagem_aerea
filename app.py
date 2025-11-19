#!/usr/bin/env python3
import argparse
import time
import logging
import os
from typing import Optional

try:
    from dotenv import load_dotenv # type: ignore
    load_dotenv()
except Exception:
    pass

from searcher import search_flights
import storage
import notifier


def _configure_logging():
    level_name = os.getenv("APP_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


_configure_logging()
LOGGER = logging.getLogger(__name__)


def cmd_set_filters(args):
    try:
        f = storage.set_filters(min_price=args.min, max_price=args.max)
        LOGGER.info("Filtros salvos: %s", f)
        print(f"Filtros salvos: {f}")
    except Exception as e:
        LOGGER.exception("Erro ao salvar filtros")
        print("Erro:", e)


def cmd_add_target(args):
    try:
        t = storage.add_target(args.origin, args.dest, args.date, args.price)
        LOGGER.info("Target adicionado: %s", t)
        print(f"Target adicionado: {t}")
    except Exception as e:
        LOGGER.exception("Erro ao adicionar target")
        print("Erro:", e)


def cmd_list_targets(args):
    t = storage.list_targets()
    if not t:
        print("Nenhum target cadastrado.")
        return
    for item in t:
        print(item)


def cmd_search(args):
    filters = storage.get_filters()
    # se o usuário passou min/max na linha de comando, usar esses valores
    effective_min = args.min if getattr(args, "min", None) is not None else filters.get("min_price")
    effective_max = args.max if getattr(args, "max", None) is not None else filters.get("max_price")
    flights = search_flights(args.origin, args.dest, args.date, effective_min, effective_max)
    if not flights:
        print("Nenhum voo encontrado com os filtros atuais.")
        return
    for f in flights:
        print(f)
    LOGGER.info("Busca completada para %s-%s %s. %d resultados", args.origin, args.dest, args.date, len(flights))


def monitor_loop(interval: int = 60, once: bool = False):
    print(f"Iniciando monitor (intervalo {interval}s). Pressione Ctrl+C para parar.")
    try:
        while True:
            targets = storage.list_targets()
            filters = storage.get_filters()
            for t in targets:
                flights = search_flights(t["origin"], t["dest"], t["date"], filters.get("min_price"), filters.get("max_price"))
                if flights:
                    best = flights[0]
                    if best["price"] <= t["target_price"]:
                        notifier.notify_target_hit(t, best)
                        LOGGER.info("Notificação enviada para target id=%s", t.get("id"))
            if once:
                break
            time.sleep(interval)
    except KeyboardInterrupt:
        print("Monitor interrompido pelo usuário.")
        LOGGER.info("Monitor interrompido pelo usuário")


def cmd_monitor(args):
    monitor_loop(interval=args.interval, once=args.once)


def main():
    parser = argparse.ArgumentParser(description="Busca e alertas de passagens (mock)")
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("set-filters")
    p.add_argument("--min", type=int, help="Preço mínimo (R$)")
    p.add_argument("--max", type=int, help="Preço máximo (R$)")
    p.set_defaults(func=cmd_set_filters)

    p = sub.add_parser("add-target")
    p.add_argument("origin")
    p.add_argument("dest")
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("price", type=int, help="Preço alvo (R$)")
    p.set_defaults(func=cmd_add_target)

    p = sub.add_parser("list-targets")
    p.set_defaults(func=cmd_list_targets)

    p = sub.add_parser("search")
    p.add_argument("origin")
    p.add_argument("dest")
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("--min", type=int, help="Preço mínimo (R$) para esta busca")
    p.add_argument("--max", type=int, help="Preço máximo (R$) para esta busca")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("monitor")
    p.add_argument("--interval", type=int, default=60, help="Intervalo entre checagens (s)")
    p.add_argument("--once", action="store_true", help="Executa uma checagem e sai")
    p.set_defaults(func=cmd_monitor)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return
    args.func(args)


if __name__ == "__main__":
    main()
