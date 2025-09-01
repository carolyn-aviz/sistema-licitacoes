#!/usr/bin/env python3
"""
Script para criar dados de teste no sistema de licitações
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timedelta
from src.main import app
from src.models.licitacao import db, Licitacao, Participante, Lacuna

def create_test_data():
    """Cria dados de teste para demonstração do sistema"""
    
    with app.app_context():
        # Criar todas as tabelas se não existirem
        db.create_all()
        
        # Limpar dados existentes
        try:
            Lacuna.query.delete()
            Participante.query.delete()
            Licitacao.query.delete()
            db.session.commit()
        except:
            db.session.rollback()
        
        # Dados de teste de licitações
        licitacoes_teste = [
            {
                'numero_processo': '2024/001/001',
                'orgao_cnpj': '11.222.333/0001-44',
                'orgao_nome': 'Prefeitura Municipal de São Paulo',
                'modalidade': 'Pregão',
                'objeto': 'Aquisição de material de escritório para diversos setores da administração municipal',
                'valor_estimado': 150000.00,
                'data_publicacao': datetime.now() - timedelta(days=15),
                'data_abertura': datetime.now() - timedelta(days=5),
                'situacao': 'Finalizada',
                'fonte_dados': 'PNCP',
                'url_edital': 'https://pncp.gov.br/edital/001'
            },
            {
                'numero_processo': '2024/002/001',
                'orgao_cnpj': '22.333.444/0001-55',
                'orgao_nome': 'Secretaria de Saúde do Estado',
                'modalidade': 'Concorrência',
                'objeto': 'Contratação de empresa para prestação de serviços de limpeza e conservação predial com prazo insuficiente para análise',
                'valor_estimado': 2500000.00,
                'data_publicacao': datetime.now() - timedelta(days=20),
                'data_abertura': datetime.now() - timedelta(days=15),
                'situacao': 'Em andamento',
                'fonte_dados': 'Portal Transparência',
                'url_edital': 'https://transparencia.gov.br/edital/002'
            },
            {
                'numero_processo': '2024/003/001',
                'orgao_cnpj': '33.444.555/0001-66',
                'orgao_nome': 'Ministério da Educação',
                'modalidade': 'Tomada de Preços',
                'objeto': 'Aquisição de equipamentos de informática com especificação técnica inadequada e critério restritivo',
                'valor_estimado': 800000.00,
                'data_publicacao': datetime.now() - timedelta(days=10),
                'data_abertura': datetime.now() + timedelta(days=5),
                'situacao': 'Aberta',
                'fonte_dados': 'Compras.gov.br',
                'url_edital': 'https://compras.gov.br/edital/003'
            },
            {
                'numero_processo': '2024/004/001',
                'orgao_cnpj': '44.555.666/0001-77',
                'orgao_nome': 'Tribunal de Justiça',
                'modalidade': 'Convite',
                'objeto': 'Contratação de serviços de segurança com valor desproporcional e documentação obrigatória não apresentada',
                'valor_estimado': 200000.00,
                'data_publicacao': datetime.now() - timedelta(days=8),
                'data_abertura': datetime.now() - timedelta(days=3),
                'situacao': 'Finalizada',
                'fonte_dados': 'PNCP',
                'url_edital': 'https://pncp.gov.br/edital/004'
            },
            {
                'numero_processo': '2024/005/001',
                'orgao_cnpj': '55.666.777/0001-88',
                'orgao_nome': 'Universidade Federal',
                'modalidade': 'Pregão',
                'objeto': 'Aquisição de combustível para frota de veículos oficiais',
                'valor_estimado': 300000.00,
                'data_publicacao': datetime.now() - timedelta(days=12),
                'data_abertura': datetime.now() + timedelta(days=3),
                'situacao': 'Aberta',
                'fonte_dados': 'Portal Transparência',
                'url_edital': 'https://transparencia.gov.br/edital/005'
            }
        ]
        
        # Criar licitações
        licitacoes_criadas = []
        for dados in licitacoes_teste:
            licitacao = Licitacao(**dados)
            db.session.add(licitacao)
            licitacoes_criadas.append(licitacao)
        
        db.session.flush()  # Para obter os IDs
        
        # Criar participantes de teste
        participantes_teste = [
            {
                'licitacao_id': licitacoes_criadas[0].id,
                'empresa_cnpj': '11.111.111/0001-11',
                'empresa_nome': 'Empresa A Ltda',
                'valor_proposta': 145000.00,
                'classificacao': 1,
                'situacao': 'vencedor'
            },
            {
                'licitacao_id': licitacoes_criadas[0].id,
                'empresa_cnpj': '22.222.222/0001-22',
                'empresa_nome': 'Empresa B S.A.',
                'valor_proposta': 148000.00,
                'classificacao': 2,
                'situacao': 'classificado'
            },
            {
                'licitacao_id': licitacoes_criadas[1].id,
                'empresa_cnpj': '33.333.333/0001-33',
                'empresa_nome': 'Limpeza Total Ltda',
                'valor_proposta': 2400000.00,
                'classificacao': 1,
                'situacao': 'vencedor'
            }
        ]
        
        for dados in participantes_teste:
            participante = Participante(**dados)
            db.session.add(participante)
        
        # Criar lacunas de teste
        lacunas_teste = [
            {
                'licitacao_id': licitacoes_criadas[1].id,
                'tipo_lacuna': 'formal',
                'descricao': 'Prazo insuficiente: 5 dias (mínimo: 30 dias para Concorrência)',
                'gravidade': 'alta',
                'oportunidade_recurso': True,
                'status': 'identificada'
            },
            {
                'licitacao_id': licitacoes_criadas[2].id,
                'tipo_lacuna': 'tecnica',
                'descricao': 'Possível lacuna tecnica identificada no objeto: especificação técnica inadequada',
                'gravidade': 'media',
                'oportunidade_recurso': True,
                'status': 'identificada'
            },
            {
                'licitacao_id': licitacoes_criadas[2].id,
                'tipo_lacuna': 'formal',
                'descricao': 'Termo indicativo de lacuna formal: "critério restritivo"',
                'gravidade': 'alta',
                'oportunidade_recurso': True,
                'status': 'identificada'
            },
            {
                'licitacao_id': licitacoes_criadas[3].id,
                'tipo_lacuna': 'economica',
                'descricao': 'Possível lacuna economica identificada no objeto: valor desproporcional',
                'gravidade': 'media',
                'oportunidade_recurso': True,
                'status': 'identificada'
            },
            {
                'licitacao_id': licitacoes_criadas[3].id,
                'tipo_lacuna': 'documentacao',
                'descricao': 'Termo indicativo de lacuna documentacao: "documentação obrigatória não apresentada"',
                'gravidade': 'baixa',
                'oportunidade_recurso': True,
                'status': 'identificada'
            }
        ]
        
        for dados in lacunas_teste:
            lacuna = Lacuna(**dados)
            db.session.add(lacuna)
        
        # Salvar todas as alterações
        db.session.commit()
        
        print("✅ Dados de teste criados com sucesso!")
        print(f"📊 {len(licitacoes_criadas)} licitações criadas")
        print(f"🏢 {len(participantes_teste)} participantes criados")
        print(f"⚠️ {len(lacunas_teste)} lacunas criadas")

if __name__ == '__main__':
    create_test_data()

