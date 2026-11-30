def persist(item: str) -> str:
    return item.strip().upper()


def handle_save(item: str) -> dict:
    return {"saved": persist(item)}


def handle_ping() -> dict:
    return {"pong": True}
