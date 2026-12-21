#!/usr/bin/env python3
"""
Script para criar templates de mensagem por segmento de negócio.
Cada segmento (buffet, clínica, loja de motos) recebe modelos pré-configurados
relevantes ao seu tipo de atuação.

Executa com: uv run python scripts/create_segment_templates.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import settings
from app.models import Company

# Templates por segmento
SEGMENT_TEMPLATES = {
    "buffet": [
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
    ],
    "clinica": [
        {
            "name": "Confirmação de Consulta",
            "content": "Olá {nome}! Lembrete: sua consulta está marcada para {data} às {hora} com o Dr(a). {profissional}. Chegue com 10 minutos de antecedência. Clínica {clinica_nome} 🏥",
        },
        {
            "name": "Lembrete de Retorno",
            "content": "Olá {nome}! Está na hora do seu retorno! Entre em contato para agendar sua próxima consulta. Estamos esperando você! 📅",
        },
        {
            "name": "Resultados de Exames",
            "content": "Olá {nome}! Seus exames estão prontos para retirada na clínica ou podem ser acessados pelo nosso portal online. Qualquer dúvida, entre em contato. 📋",
        },
        {
            "name": "Cancelamento / Reagendamento",
            "content": "Olá {nome}! Precisa cancelar ou reagendar sua consulta de {data}? Nos avise com pelo menos 24h de antecedência para liberarmos a vaga para outro paciente. ⚠️",
        },
        {
            "name": "Campanha de Prevenção",
            "content": "Olá {nome}! Que tal fazer um check-up anual? Prevenção é o melhor caminho para a saúde. Agende sua avaliação conosco! 🩺",
        },
        {
            "name": "Boas-vindas Novo Paciente",
            "content": "Olá {nome}! Seja bem-vindo(a) à Clínica {clinica_nome}! Estamos aqui para cuidar da sua saúde com atenção e carinho. Qualquer dúvida, é só chamar. 🤝",
        },
    ],
    "loja": [
        {
            "name": "Confirmação de Pedido",
            "content": "Olá {nome}! Seu pedido #{numero} foi recebido e está sendo preparado. Enviaremos o código de rastreio assim que for postado. Loja {loja_nome} 🛒",
        },
        {
            "name": "Lembrete de Carrinho Abandonado",
            "content": "Olá {nome}! Percebemos que você deixou itens no carrinho. Que tal finalizar sua compra? Temos um desconto especial de 10% para você! 🛍️",
        },
        {
            "name": "Promoção / Cupom",
            "content": "Olá {nome}! 🎉 Cupom exclusivo: 15% de desconto em toda a loja. Válido por 7 dias. Use o código: CLIENTE15. Corra que acaba rápido! 🔥",
        },
        {
            "name": "Produto de Volta ao Estoque",
            "content": "Olá {nome}! Esse produto que você estava esperando voltou ao estoque! Corra para garantir o seu antes que acabe novamente. 📦",
        },
        {
            "name": "Pós-Compra - Avaliação",
            "content": "Olá {nome}! Espero que tenha gostado da sua compra! Poderia nos avaliar de 1 a 5 estrelas? Sua opinião nos ajuda a melhorar. Obrigado! ⭐",
        },
        {
            "name": "Reativação - Cliente Antigo",
            "content": "Olá {nome}! Faz tempo que não nos visitamos. Que tal voltar com um desconto especial de retorno? Temos novidades na loja para você! 🛒",
        },
    ],
    "servico": [
        {
            "name": "Confirmação de Serviço",
            "content": "Olá {nome}! Seu serviço de {tipo_servico} está agendado para {data} às {hora}. Nossa equipe chegará no horário combinado. {empresa_nome} 🔧",
        },
        {
            "name": "Lembrete de Agendamento",
            "content": "Olá {nome}! Lembrete: amanhã temos seu serviço de {tipo_servico} marcado para {hora}. Pode contar conosco! ⏰",
        },
        {
            "name": "Orçamento Pronto",
            "content": "Olá {nome}! Seu orçamento para {servico} está pronto! Valor: R$ {valor}. Pode aprovar por aqui mesmo que já iniciamos o serviço. 💰",
        },
        {
            "name": "Serviço Concluído",
            "content": "Olá {nome}! Seu serviço está concluído e pronto para retirada. Venha nos visitar quando puder! Obrigado pela preferência. ✅",
        },
        {
            "name": "Garantia / Revisão",
            "content": "Olá {nome}! Lembrete: seu serviço tem garantia de {dias_dias} dias. Se precisar de revisão, é só nos chamar que resolvemos para você. 🔄",
        },
        {
            "name": "Reativação - Cliente Antigo",
            "content": "Olá {nome}! Faz tempo que não precisou dos nossos serviços. Que tal voltar com um desconto especial de retorno? Estamos aqui para você! 🤝",
        },
    ],
    "outro": [
        {
            "name": "Confirmação de Contato",
            "content": "Olá {nome}! Obrigado pelo seu contato. Recebemos sua mensagem e responderemos em breve. {empresa_nome} 🤝",
        },
        {
            "name": "Lembrete de Agendamento",
            "content": "Olá {nome}! Lembrete: seu agendamento está marcado para {data} às {hora}. Não esqueça de comparecer! 📅",
        },
        {
            "name": "Pós-Atendimento",
            "content": "Olá {nome}! Espero que tenha gostado do nosso atendimento! Poderia nos avaliar de 1 a 5 estrelas? Obrigado! ⭐",
        },
        {
            "name": "Promoção Especial",
            "content": "Olá {nome}! 🎉 Tenho uma oferta especial para você! Entre em contato para saber mais detalhes. Não perca essa oportunidade! 🔥",
        },
        {
            "name": "Reativação - Cliente Antigo",
            "content": "Olá {nome}! Faz tempo que não nos falamos. Que tal retomar com um desconto especial? Estamos aqui para você! 😊",
        },
    ],
}


def main():
    engine = create_engine(settings.database_url)

    with Session(engine) as db:
        companies = db.query(Company).all()

        if not companies:
            print("Nenhuma empresa encontrada no banco de dados.")
            print("Cadastre pelo menos uma empresa antes de rodar este script.")
            sys.exit(1)

        print("Empresas encontradas:")
        for c in companies:
            print(f"  ID {c.id}: {c.name} (slug: {c.slug})")

        print("\nSegmentos disponíveis:")
        print("  1. buffet   - Buffet / Churrasco / Eventos")
        print("  2. clinica  - Clínica / Consultório")
        print("  3. loja     - Loja / Comércio")
        print("  4. servico  - Serviços (eletricista, encanador, etc.)")
        print("  5. outro    - Outro tipo de negócio")

        # Para cada empresa, pergunta qual segmento aplicar (ou aplica automaticamente se houver correspondência)
        for company in companies:
            # Tenta adivinhar o segmento pelo nome/slug
            guessed_segment = None
            name_lower = (company.name or "").lower()
            slug_lower = (company.slug or "").lower()

            for segment_key in SEGMENT_TEMPLATES.keys():
                if segment_key in name_lower or segment_key in slug_lower:
                    guessed_segment = segment_key
                    break

            # Se for "outro", não adivinha automaticamente
            if guessed_segment == "outro":
                guessed_segment = None

            if guessed_segment:
                print(f"\nEmpresa '{company.name}' detectada como segmento: {guessed_segment}")
                apply_templates(db, company, guessed_segment)
            else:
                print(f"\nEmpresa '{company.name}' - segmento não detectado automaticamente.")
                print("  Use o cadastro manual ou edite o script para definir o segmento.")
                print(f"  Segmentos disponíveis: {', '.join(SEGMENT_TEMPLATES.keys())}")

        print("\n✅ Templates por segmento aplicados!")


def apply_templates(db: Session, company: Company, segment: str):
    from app.models import ReplyTemplate

    templates = SEGMENT_TEMPLATES.get(segment, [])
    if not templates:
        print(f"  Nenhum template definido para o segmento '{segment}'.")
        return

    created = 0
    for tmpl in templates:
        existing = db.query(ReplyTemplate).filter(
            ReplyTemplate.company_id == company.id,
            ReplyTemplate.name == tmpl["name"],
        ).first()
        if existing:
            print(f"  ⚠ Já existe: {tmpl['name']}")
            continue

        template = ReplyTemplate(
            company_id=company.id,
            name=tmpl["name"],
            content=tmpl["content"],
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        created += 1
        print(f"  ✓ Criado: {template.name} (ID: {template.id})")

    print(f"  Total: {created} templates criados para '{company.name}' ({segment}).")


if __name__ == "__main__":
    main()
