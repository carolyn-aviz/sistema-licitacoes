import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APICollector:
    """Classe responsável por coletar dados das APIs de licitações brasileiras"""
    
    def __init__(self):
        self.pncp_base_url = "https://pncp.gov.br/api/consulta"
        self.transparencia_base_url = "https://api-d.portaldatransparencia.gov.br/api-de-dados"
        self.compras_base_url = "http://compras.dados.gov.br"
        
    def collect_pncp_contracts(self, data_inicial: str, data_final: str, 
                              pagina: int = 1, tamanho_pagina: int = 100) -> Dict:
        """
        Coleta contratos do PNCP por período
        
        Args:
            data_inicial: Data inicial no formato YYYY-MM-DD
            data_final: Data final no formato YYYY-MM-DD
            pagina: Número da página (padrão: 1)
            tamanho_pagina: Tamanho da página (padrão: 100)
            
        Returns:
            Dict com os dados coletados
        """
        url = f"{self.pncp_base_url}/v1/contratos"
        params = {
            'dataInicial': data_inicial,
            'dataFinal': data_final,
            'pagina': pagina,
            'tamanhoPagina': tamanho_pagina
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao coletar dados do PNCP: {e}")
            return {}
    
    def collect_pncp_biddings(self, data_inicial: str, data_final: str,
                             pagina: int = 1, tamanho_pagina: int = 100) -> Dict:
        """
        Coleta licitações do PNCP por período
        
        Args:
            data_inicial: Data inicial no formato YYYY-MM-DD
            data_final: Data final no formato YYYY-MM-DD
            pagina: Número da página (padrão: 1)
            tamanho_pagina: Tamanho da página (padrão: 100)
            
        Returns:
            Dict com os dados coletados
        """
        url = f"{self.pncp_base_url}/v1/contratacoes/publicacao"
        params = {
            'dataInicial': data_inicial,
            'dataFinal': data_final,
            'pagina': pagina,
            'tamanhoPagina': tamanho_pagina
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao coletar licitações do PNCP: {e}")
            return {}
    
    def collect_transparencia_biddings(self, chave_api: str, pagina: int = 1) -> Dict:
        """
        Coleta licitações do Portal da Transparência
        
        Args:
            chave_api: Chave de API do Portal da Transparência
            pagina: Número da página (padrão: 1)
            
        Returns:
            Dict com os dados coletados
        """
        url = f"{self.transparencia_base_url}/licitacoes"
        headers = {
            'chave-api-dados': chave_api
        }
        params = {
            'pagina': pagina
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao coletar dados do Portal da Transparência: {e}")
            return {}
    
    def collect_compras_gov_biddings(self, offset: int = 0, limit: int = 100) -> Dict:
        """
        Coleta licitações do portal Compras.gov.br
        
        Args:
            offset: Offset para paginação (padrão: 0)
            limit: Limite de registros por página (padrão: 100)
            
        Returns:
            Dict com os dados coletados
        """
        url = f"{self.compras_base_url}/licitacoes/v1/licitacoes"
        params = {
            'offset': offset,
            'limit': limit
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao coletar dados do Compras.gov.br: {e}")
            return {}
    
    def collect_recent_data(self, days_back: int = 30) -> Dict:
        """
        Coleta dados recentes de todas as fontes
        
        Args:
            days_back: Número de dias para voltar na coleta (padrão: 30)
            
        Returns:
            Dict consolidado com dados de todas as fontes
        """
        data_final = datetime.now().strftime('%Y-%m-%d')
        data_inicial = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        result = {
            'periodo': {
                'data_inicial': data_inicial,
                'data_final': data_final
            },
            'fontes': {}
        }
        
        # Coleta do PNCP
        logger.info("Coletando dados do PNCP...")
        pncp_contracts = self.collect_pncp_contracts(data_inicial, data_final)
        pncp_biddings = self.collect_pncp_biddings(data_inicial, data_final)
        
        result['fontes']['pncp'] = {
            'contratos': pncp_contracts,
            'licitacoes': pncp_biddings
        }
        
        # Coleta do Compras.gov.br
        logger.info("Coletando dados do Compras.gov.br...")
        compras_data = self.collect_compras_gov_biddings()
        result['fontes']['compras_gov'] = compras_data
        
        return result
    
    def normalize_data(self, raw_data: Dict) -> List[Dict]:
        """
        Normaliza os dados coletados de diferentes fontes para um formato padrão
        
        Args:
            raw_data: Dados brutos coletados das APIs
            
        Returns:
            Lista de dicionários com dados normalizados
        """
        normalized_data = []
        
        # Normalização dos dados do PNCP
        if 'pncp' in raw_data.get('fontes', {}):
            pncp_data = raw_data['fontes']['pncp']
            
            # Processar contratos
            if 'contratos' in pncp_data and 'data' in pncp_data['contratos']:
                for contrato in pncp_data['contratos']['data']:
                    normalized_item = {
                        'numero_processo': contrato.get('numeroProcesso', ''),
                        'orgao_cnpj': contrato.get('cnpjOrgao', ''),
                        'orgao_nome': contrato.get('nomeOrgao', ''),
                        'modalidade': contrato.get('modalidade', ''),
                        'objeto': contrato.get('objeto', ''),
                        'valor_estimado': contrato.get('valorEstimado'),
                        'data_publicacao': contrato.get('dataPublicacao'),
                        'situacao': contrato.get('situacao', ''),
                        'fonte_dados': 'PNCP',
                        'url_edital': contrato.get('urlEdital', '')
                    }
                    normalized_data.append(normalized_item)
        
        # Normalização dos dados do Compras.gov.br
        if 'compras_gov' in raw_data.get('fontes', {}):
            compras_data = raw_data['fontes']['compras_gov']
            
            if '_embedded' in compras_data and 'licitacoes' in compras_data['_embedded']:
                for licitacao in compras_data['_embedded']['licitacoes']:
                    normalized_item = {
                        'numero_processo': licitacao.get('numero', ''),
                        'orgao_cnpj': licitacao.get('uasg', {}).get('cnpj', ''),
                        'orgao_nome': licitacao.get('uasg', {}).get('nome', ''),
                        'modalidade': licitacao.get('modalidade', ''),
                        'objeto': licitacao.get('objeto', ''),
                        'valor_estimado': licitacao.get('valorEstimado'),
                        'data_publicacao': licitacao.get('dataPublicacao'),
                        'situacao': licitacao.get('situacao', ''),
                        'fonte_dados': 'Compras.gov.br',
                        'url_edital': licitacao.get('linkEdital', '')
                    }
                    normalized_data.append(normalized_item)
        
        return normalized_data

