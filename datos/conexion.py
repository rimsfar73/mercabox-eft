"""Conexión Atlas. La URI nunca se imprime ni se guarda en el repositorio."""

import os
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def get_client():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError

    load_dotenv(ROOT / '.env', override=True)

    uri = os.getenv('MONGO_URI') or getpass('Cadena de conexión Atlas: ')

    if not uri.startswith('mongodb+srv://') or any(
        x in uri for x in ('<', '>', 'REEMPLAZAR')
    ):
        raise SystemExit('Configura MONGO_URI de Atlas sin marcadores.')

    client = None

    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=15000)
        client.admin.command('ping')
        return client

    except (PyMongoError, ValueError) as exc:
        if client is not None:
            client.close()

        raise SystemExit(
            f'Conexión fallida ({type(exc).__name__}). '
            'Revisa URI, usuario, IP y TLS.'
        ) from None


def titulo(texto):
    print('\n' + '=' * 72 + '\n' + texto + '\n' + '=' * 72)