#!/usr/bin/env python3
"""
Script para criar modelos de mensagem (reply templates) para o buffet Euzébio Lima Churrasqueiro.
Executa com: uv run python scripts/create_buffet_templates.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import settings
from app.models import Company, ReplyTemplate

BUFFET_SLUG = "euzebio-lima-churrasqueiro"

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


def main():
    engine = create_engine(settings.database_url)

    with Session(engine) as db:
        company = db.query(Company).filter(Company.slug == BUFFET_SLUG).first()
        if not company:
            print(f"Empresa '{BUFFET_SLUG}' não found. Execute populate_euzebio.py primeiro.")
            return

        print(f"Empresa: {company.name} (ID: {company.id})")

        for modelo in MODELOS:
            existing = db.query(ReplyTemplate).filter(
                ReplyTemplate.company_id == company.id,
                ReplyTemplate.name == modelo["name"],
            ).first()
            if existing:
                print(f"⚠ Já existe: {modelo['name']}")
                continue

            template = ReplyTemplate(
                company_id=company.id,
                name=modelo["name"],
                content=modelo["content"],
            )
            db.add(template)
            db.commit()
            db.refresh(template)
            print(f"✓ Criado: {template.name} (ID: {template.id})")

        print(f"\n✅ {len(MODELOS)} modelos de mensagem criados para o buffet!")


if __name__ == "__main__":
    main()
