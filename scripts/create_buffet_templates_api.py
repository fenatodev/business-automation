#!/usr/bin/env python3
"""
Cria modelos de mensagem (reply templates) para o buffet Euzébio Lima Churrasqueiro via API.
Executa com: uv run python scripts/create_buffet_templates_api.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx

BASE_URL = "http://localhost:8000"
TOKEN = "operator-token-teste-123"  # operator da company 1, mas vamos usar admin para company 3
# Na verdade, precisamos de um token que tenha acesso à company 3
# Vamos usar o admin token que tem acesso a todas as companies

MODELOS = [
    {
        "name": "Confirmação de Orçamento - Churrasco",
        "content": "Olá {nome}! Obrigado pelo interesse no nosso churrasco. Recebemos sua solicitação para {qtd} pessoas. Enviaremos o orçamento detalhado em instantes. Euzébio Lima Churrasqueiro 🍖",
    },
    {
        "name": "Lembrete de Pagamento da Entrada",
        "content": "Olá {nome}! Lembrete: a entrada do seu churrasco em {data} vence amanhã. Pode pagar via Pix ou dinheiro. Qualquer dúvida, é só chamar! 🎉",
    },
    {
        "name": "Confirmação de Data e Local",
        "content": "Olá {nome}! Seu evento está confirmado para {data} às {hora}. Endereço: {local}. A equipe chega 2h antes para montagem. Contamos com você! 🍖",
    },
    {
        "name": "Pós-Evento - Avaliação",
        "content": "Olá {nome}! Espero que tenha gostado do nosso churrasco no seu evento! Poderia nos avaliar de 1 a 5 estrelas? Sua opinião nos ajuda a melhorar. Obrigado! ⭐",
    },
    {
        "name": "Cupom de Aniversário / Festa Junina",
        "content": "Olá {nome}! 🎉 Faz aniversário ou quer fazer uma festa junina? Tenho um cupom especial: 10% de desconto em churrascos acima de 30 pessoas. Válido por 30 dias. Quer usar? 🥳",
    },
    {
        "name": "Reativação - Cliente Antigo",
        "content": "Olá {nome}! Faz tempo que não fazemos um churrasco para você. Que tal retomar com um desconto especial de retorno? Churrasco, feijoada ou o que preferir. Vamos conversar? 🍖",
    },
]

COMPANY_ID = 3  # Euzébio Lima Churrasqueiro


def main():
    headers = {
        "Authorization": "Bearer admin-token-teste-123",
        "Content-Type": "application/json",
    }

    for modelo in MODELOS:
        try:
            r = httpx.post(
                f"{BASE_URL}/companies/{COMPANY_ID}/reply-templates",
                headers=headers,
                json=modelo,
                timeout=10,
            )
            if r.status_code == 200:
                data = r.json()
                print(f"✓ Criado: {modelo['name']} (ID: {data.get('id')})")
            elif r.status_code == 409:
                print(f"⚠ Já existe: {modelo['name']}")
            else:
                print(f"✗ Erro {r.status_code}: {modelo['name']} - {r.text}")
        except Exception as e:
            print(f"✗ Erro de conexão: {modelo['name']} - {e}")

    # Listar templates criados
    print("\n--- Templates cadastrados ---")
    r = httpx.get(
        f"{BASE_URL}/companies/{COMPANY_ID}/reply-templates",
        headers=headers,
        timeout=10,
    )
    if r.status_code == 200:
        for t in r.json():
            print(f"  - {t['name']} (ID: {t['id']})")


if __name__ == "__main__":
    main()
