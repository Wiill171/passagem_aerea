import random
from datetime import datetime

def _generate_flight(origin, dest, date, idx):
    base = abs(hash(f"{origin}-{dest}")) % 800 + 100
    # small variance per flight
    price = int(base * random.uniform(0.6, 1.6))
    dep_time = datetime.strptime(date, "%Y-%m-%d").replace(hour=6 + idx*3)
    arr_time = dep_time
    return {
        "flight_id": f"{origin[:3].upper()}{dest[:3].upper()}-{idx}",
        "airline": random.choice(["Azul", "Gol", "LATAM", "VoeMais"]),
        "departure": dep_time.isoformat(),
        "arrival": arr_time.isoformat(),
        "price": price,
    }

def search_flights(origin: str, dest: str, date: str, min_price: int = None, max_price: int = None):
    """Mock searcher: gera alguns voos com preços aleatórios.

    date: string no formato YYYY-MM-DD
    """
    try:
        # valida data
        datetime.strptime(date, "%Y-%m-%d")
    except Exception:
        raise ValueError("Data deve estar no formato YYYY-MM-DD")

    random.seed(f"{origin}-{dest}-{date}")
    flights = [_generate_flight(origin, dest, date, i) for i in range(1, 6)]

    if min_price is not None:
        flights = [f for f in flights if f["price"] >= min_price]
    if max_price is not None:
        flights = [f for f in flights if f["price"] <= max_price]

    # ordenar por preço crescente
    flights.sort(key=lambda f: f["price"])
    return flights
