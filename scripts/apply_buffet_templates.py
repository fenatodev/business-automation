#!/usr/bin/env python3
"""
Aplica templates de mensagem por segmento via API para uma empresa específica.
Executa com: uv run python scripts/apply_segment_templates.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx

BASE_URL = "http://localhost:8000"

# Token do operator da empresa alvo
TOKEN = "operator-euzebio-123"  # Euzébio Lima Churrasqueiro (ID 3)
COMPANY_ID = 3

# Templates de buffet (segmento detectado automaticamente)
BUFFET_TEMPLATES = [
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


def main():
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
    }

    created = 0
    skipped = 0

    for modelo in BUFFET_TEMPLATES:
        try:
            # Verifica se já existe
            r = httpx.get(
                f"{BASE_URL}/companies/{COMPANY_ID}/reply-templates",
                headers=headers,
                timeout=10,
            )
            if r.status_code == 200:
                existentes = r.json()
                if any(t.get("name") == modelo["name"] for t in existentes):
                    print(f"⚠ Já existe: {modelo['name']}")
                    skipped += 1
                    continue

            r = httpx.post(
                f"{BASE_URL}/companies/{COMPANY_ID}/reply-templates",
                headers=headers,
                json=modelo,
                timeout=10,
            )
            if r.status_code == 200:
                data = r.json()
                print(f"✓ Criado: {modelo['name']} (ID: {data.get('id')})")
                created += 1
            else:
                print(f"✗ Erro {r.status_code}: {modelo['name']} - {r.text}")
        except Exception as e:
            print(f"✗ Erro de conexão: {modelo['name']} - {e}")

    print(f"\n✅ Concluído: {created} criados, {skipped} já existiam.")


if __name__ == "__main__":
    main()
