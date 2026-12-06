from services.api_client import api


def listar():
    return api.request("GET", "/departamentos")["data"]