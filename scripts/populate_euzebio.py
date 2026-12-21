#!/usr/bin/env python3
"""
Script para popular o buffet Euzébio Lima Churrasqueiro no sistema.
Executa com: uv run python scripts/populate_euzebio.py
"""
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import settings  # usa DATABASE_URL do ambiente
from app.models import Company, Lead, Customer, Conversation, Message, Opportunity, ProposalBrief

# Configuração do buffet
BUFFET_NAME = "Euzébio Lima Churrasqueiro"
BUFFET_SLUG = "euzebio-lima-churrasqueiro"

# Contatos de teste (leads)
LEADS = [
    {
        "name": "Maria Silva",
        "phone": "11988887777",
        "source": "whatsapp",
        "interest": "Churrasco para 50 pessoas - festa junina",
        "status": "new",
    },
    {
        "name": "João Santos",
        "phone": "11977776666",
        "source": "instagram",
        "interest": "Feijoada completa para 30 pessoas",
        "status": "new",
    },
    {
        "name": "Ana Oliveira",
        "phone": "11966665555",
        "source": "indicação",
        "interest": "Churrasco de aniversário 40 pessoas",
        "status": "new",
    },
    {
        "name": "Carlos Pereira",
        "phone": "11955554444",
        "source": "facebook",
        "interest": "Buffet churrasco para formatura 80 pessoas",
        "status": "new",
    },
    {
        "name": "Lucia Ferreira",
        "phone": "11944443333",
        "source": "whatsapp",
        "interest": "Feijoada para almoço corporativo 25 pessoas",
        "status": "in_progress",
    },
]

# Oportunidades de venda
OPORTUNIDADES = [
    {
        "title": "Churrasco Festa Junina - 50 pessoas",
        "description": "Churrasco completo com buffet para festa junina fora de época",
        "budget": "2500,00",
        "deadline": "2026-12-30",
        "next_action": "pending",
        "lead_idx": 0,  # Maria Silva
    },
    {
        "title": "Feijoada Corporativa - 30 pessoas",
        "description": "Feijoada completa para almoço de empresa",
        "budget": "1800,00",
        "deadline": "2027-01-15",
        "next_action": "pending",
        "lead_idx": 4,  # Lucia Ferreira
    },
    {
        "title": "Churrasco Aniversário - 40 pessoas",
        "description": "Churrasco para festa de aniversário infantil",
        "budget": "2200,00",
        "deadline": "2027-01-20",
        "next_action": "prepare_proposal",
        "lead_idx": 2,  # Ana Oliveira
    },
]

# Modelos de mensagem para buffet (reply templates)
MODELOS_MENSAGEM = [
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
        # 1. Criar ou buscar a empresa
        company = db.query(Company).filter(Company.slug == BUFFET_SLUG).first()
        if not company:
            company = Company(name=BUFFET_NAME, slug=BUFFET_SLUG)
            db.add(company)
            db.commit()
            db.refresh(company)
            print(f"✓ Empresa criada: {company.name} (ID: {company.id})")
        else:
            print(f"✓ Empresa já existe: {company.name} (ID: {company.id})")
        
        company_id = company.id
        
        # 2. Criar leads
        lead_objs = []
        for lead_data in LEADS:
            existing = db.query(Lead).filter(
                Lead.company_id == company_id,
                Lead.phone == lead_data["phone"]
            ).first()
            if existing:
                lead_objs.append(existing)
                print(f"⚠ Lead já existe: {lead_data['name']}")
                continue
            
            lead = Lead(
                company_id=company_id,
                name=lead_data["name"],
                phone=lead_data["phone"],
                source=lead_data["source"],
                interest=lead_data["interest"],
                status=lead_data["status"],
            )
            db.add(lead)
            db.commit()
            db.refresh(lead)
            lead_objs.append(lead)
            print(f"✓ Lead criado: {lead.name} (ID: {lead.id})")
        
        # 3. Criar oportunidades
        for opp_data in OPORTUNIDADES:
            lead = lead_objs[opp_data["lead_idx"]]
            existing = db.query(Opportunity).filter(
                Opportunity.company_id == company_id,
                Opportunity.title == opp_data["title"]
            ).first()
            if existing:
                print(f"⚠ Oportunidade já existe: {opp_data['title']}")
                continue
            
            opportunity = Opportunity(
                company_id=company_id,
                source="whatsapp",
                external_url=f"whatsapp://{lead.phone.replace('+', '').replace(' ', '')}",
                title=opp_data["title"],
                description=opp_data["description"],
                budget=opp_data["budget"],
                deadline=opp_data["deadline"],
                requirements="",
                captured_at=datetime.now(timezone.utc),
                next_action=opp_data["next_action"],
                lead_id=lead.id,
                customer_id=None,
            )
            db.add(opportunity)
            db.commit()
            db.refresh(opportunity)
            print(f"✓ Oportunidade criada: {opportunity.title} (ID: {opportunity.id})")
        
        # 4. Criar propostas para oportunidades com next_action='prepare_proposal'
        for opp in db.query(Opportunity).filter(
            Opportunity.company_id == company_id,
            Opportunity.next_action == "prepare_proposal"
        ).all():
            existing = db.query(ProposalBrief).filter(
                ProposalBrief.opportunity_id == opp.id
            ).first()
            if existing:
                print(f"⚠ Proposta já existe para: {opp.title}")
                continue
            
            brief = ProposalBrief(
                opportunity_id=opp.id,
                offer_reference=f"OFERTA-{opp.id:03d}",
                diagnosis=f"Cliente interessado em {opp.title.lower()}",
                scope="Buffet completo com churrasco, acompanhamentos e serviço",
                deliverables="Montagem, serviço de buffet, limpeza do local",
                acceptance_criteria="Evento realizado conforme combinado",
                assumptions="Cliente confirma data e paga entrada",
                risks="Chuva (se ao ar livre), falta de confirmação de convidados",
                status="draft",
            )
            db.add(brief)
            db.commit()
            db.refresh(brief)
            print(f"✓ Proposta criada para: {opp.title} (ID: {brief.id})")
        
        # 5. Exibir modelos de mensagem para o buffet (informativo)
        print("\n--- Modelos de mensagem para o buffet ---")
        for modelo in MODELOS_MENSAGEM:
            print(f"📝 {modelo['name']}")
            print(f"   {modelo['content'][:80]}...")
        
        print("\n✅ Buffet Euzébio Lima Churrasqueiro configurado com sucesso!")
        print(f"   Empresa ID: {company_id}")
        print(f"   Leads: {len(LEADS)}")
        print(f"   Oportunidades: {len(OPORTUNIDADES)}")
        print(f"   Modelos de mensagem: {len(MODELOS_MENSAGEM)}")


if __name__ == "__main__":
    main()
