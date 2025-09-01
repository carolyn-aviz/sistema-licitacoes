import re
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from src.models.licitacao import Licitacao, Lacuna, db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LacunaAnalyzer:
    """Classe responsável por identificar lacunas em licitações que podem gerar oportunidades de recurso"""
    
    def __init__(self):
        self.regras_lacunas = self._load_lacuna_rules()
    
    def _load_lacuna_rules(self) -> Dict:
        """Carrega as regras para identificação de lacunas"""
        return {
            'documentacao': {
                'patterns': [
                    r'documento.*obrigat[óo]rio.*n[ãa]o.*apresentado',
                    r'certid[ãa]o.*vencida',
                    r'comprovante.*n[ãa]o.*anexado',
                    r'declara[çc][ãa]o.*ausente',
                    r'atestado.*t[ée]cnico.*faltante'
                ],
                'keywords': [
                    'documentação incompleta', 'certidão vencida', 'documento faltante',
                    'comprovante ausente', 'declaração não apresentada'
                ]
            },
            'tecnica': {
                'patterns': [
                    r'especifica[çc][ãa]o.*t[ée]cnica.*inadequada',
                    r'requisito.*t[ée]cnico.*n[ãa]o.*atendido',
                    r'capacidade.*t[ée]cnica.*insuficiente',
                    r'qualifica[çc][ãa]o.*t[ée]cnica.*irregular'
                ],
                'keywords': [
                    'especificação inadequada', 'requisito não atendido', 
                    'capacidade técnica', 'qualificação técnica'
                ]
            },
            'juridica': {
                'patterns': [
                    r'lei.*n[ãa]o.*observada',
                    r'procedimento.*irregular',
                    r'viola[çc][ãa]o.*legal',
                    r'norma.*descumprida',
                    r'princ[íi]pio.*violado'
                ],
                'keywords': [
                    'violação legal', 'procedimento irregular', 'norma descumprida',
                    'princípio violado', 'lei não observada'
                ]
            },
            'economica': {
                'patterns': [
                    r'pre[çc]o.*inexequ[íi]vel',
                    r'valor.*desproporcional',
                    r'or[çc]amento.*inadequado',
                    r'proposta.*desequilibrada'
                ],
                'keywords': [
                    'preço inexequível', 'valor desproporcional', 
                    'orçamento inadequado', 'proposta desequilibrada'
                ]
            },
            'formal': {
                'patterns': [
                    r'prazo.*insuficiente',
                    r'edital.*contradit[óo]rio',
                    r'cl[áa]usula.*restritiva',
                    r'crit[ée]rio.*inadequado'
                ],
                'keywords': [
                    'prazo insuficiente', 'edital contraditório', 
                    'cláusula restritiva', 'critério inadequado'
                ]
            }
        }
    
    def analyze_licitacao(self, licitacao: Licitacao) -> List[Dict]:
        """
        Analisa uma licitação específica em busca de lacunas
        
        Args:
            licitacao: Objeto Licitacao a ser analisado
            
        Returns:
            Lista de lacunas identificadas
        """
        lacunas_identificadas = []
        
        # Análise do objeto da licitação
        lacunas_objeto = self._analyze_objeto(licitacao.objeto)
        lacunas_identificadas.extend(lacunas_objeto)
        
        # Análise temporal (prazos)
        lacunas_temporais = self._analyze_prazos(licitacao)
        lacunas_identificadas.extend(lacunas_temporais)
        
        # Análise de valor
        lacunas_valor = self._analyze_valor(licitacao)
        lacunas_identificadas.extend(lacunas_valor)
        
        # Análise de modalidade
        lacunas_modalidade = self._analyze_modalidade(licitacao)
        lacunas_identificadas.extend(lacunas_modalidade)
        
        return lacunas_identificadas
    
    def _analyze_objeto(self, objeto: str) -> List[Dict]:
        """Analisa o objeto da licitação em busca de lacunas"""
        lacunas = []
        objeto_lower = objeto.lower()
        
        for tipo_lacuna, regras in self.regras_lacunas.items():
            # Verificar patterns regex
            for pattern in regras['patterns']:
                if re.search(pattern, objeto_lower):
                    lacunas.append({
                        'tipo_lacuna': tipo_lacuna,
                        'descricao': f'Possível lacuna {tipo_lacuna} identificada no objeto: {pattern}',
                        'gravidade': self._calculate_gravidade(tipo_lacuna, pattern),
                        'oportunidade_recurso': True
                    })
            
            # Verificar keywords
            for keyword in regras['keywords']:
                if keyword.lower() in objeto_lower:
                    lacunas.append({
                        'tipo_lacuna': tipo_lacuna,
                        'descricao': f'Termo indicativo de lacuna {tipo_lacuna}: "{keyword}"',
                        'gravidade': self._calculate_gravidade(tipo_lacuna, keyword),
                        'oportunidade_recurso': True
                    })
        
        return lacunas
    
    def _analyze_prazos(self, licitacao: Licitacao) -> List[Dict]:
        """Analisa prazos da licitação"""
        lacunas = []
        
        if licitacao.data_publicacao and licitacao.data_abertura:
            prazo_dias = (licitacao.data_abertura - licitacao.data_publicacao).days
            
            # Verificar prazos mínimos por modalidade
            prazos_minimos = {
                'Pregão': 8,
                'Concorrência': 30,
                'Tomada de Preços': 15,
                'Convite': 5
            }
            
            prazo_minimo = prazos_minimos.get(licitacao.modalidade, 8)
            
            if prazo_dias < prazo_minimo:
                lacunas.append({
                    'tipo_lacuna': 'formal',
                    'descricao': f'Prazo insuficiente: {prazo_dias} dias (mínimo: {prazo_minimo} dias para {licitacao.modalidade})',
                    'gravidade': 'alta',
                    'oportunidade_recurso': True
                })
        
        return lacunas
    
    def _analyze_valor(self, licitacao: Licitacao) -> List[Dict]:
        """Analisa aspectos econômicos da licitação"""
        lacunas = []
        
        if licitacao.valor_estimado:
            # Verificar valores muito baixos ou muito altos para a modalidade
            limites_modalidade = {
                'Convite': {'max': 176000},
                'Tomada de Preços': {'min': 176000, 'max': 1430000},
                'Concorrência': {'min': 1430000}
            }
            
            if licitacao.modalidade in limites_modalidade:
                limites = limites_modalidade[licitacao.modalidade]
                
                if 'min' in limites and licitacao.valor_estimado < limites['min']:
                    lacunas.append({
                        'tipo_lacuna': 'juridica',
                        'descricao': f'Valor estimado (R$ {licitacao.valor_estimado:,.2f}) abaixo do limite mínimo para {licitacao.modalidade}',
                        'gravidade': 'alta',
                        'oportunidade_recurso': True
                    })
                
                if 'max' in limites and licitacao.valor_estimado > limites['max']:
                    lacunas.append({
                        'tipo_lacuna': 'juridica',
                        'descricao': f'Valor estimado (R$ {licitacao.valor_estimado:,.2f}) acima do limite máximo para {licitacao.modalidade}',
                        'gravidade': 'alta',
                        'oportunidade_recurso': True
                    })
        
        return lacunas
    
    def _analyze_modalidade(self, licitacao: Licitacao) -> List[Dict]:
        """Analisa a adequação da modalidade escolhida"""
        lacunas = []
        
        # Verificar se a modalidade é adequada ao objeto
        objeto_lower = licitacao.objeto.lower()
        
        # Pregão deve ser usado para bens e serviços comuns
        if licitacao.modalidade != 'Pregão':
            termos_comuns = [
                'material de escritório', 'combustível', 'limpeza', 'segurança',
                'manutenção predial', 'telefonia', 'internet'
            ]
            
            for termo in termos_comuns:
                if termo in objeto_lower:
                    lacunas.append({
                        'tipo_lacuna': 'juridica',
                        'descricao': f'Modalidade {licitacao.modalidade} pode ser inadequada para bem/serviço comum: "{termo}"',
                        'gravidade': 'media',
                        'oportunidade_recurso': True
                    })
                    break
        
        return lacunas
    
    def _calculate_gravidade(self, tipo_lacuna: str, indicador: str) -> str:
        """Calcula a gravidade da lacuna baseada no tipo e indicador"""
        gravidades_altas = ['juridica', 'formal']
        gravidades_medias = ['tecnica', 'economica']
        
        if tipo_lacuna in gravidades_altas:
            return 'alta'
        elif tipo_lacuna in gravidades_medias:
            return 'media'
        else:
            return 'baixa'
    
    def analyze_batch(self, licitacoes: List[Licitacao]) -> Dict:
        """
        Analisa um lote de licitações
        
        Args:
            licitacoes: Lista de licitações para análise
            
        Returns:
            Estatísticas da análise em lote
        """
        total_analisadas = 0
        total_lacunas = 0
        lacunas_por_tipo = {}
        oportunidades_recurso = 0
        
        for licitacao in licitacoes:
            try:
                lacunas = self.analyze_licitacao(licitacao)
                total_analisadas += 1
                total_lacunas += len(lacunas)
                
                # Salvar lacunas no banco
                for lacuna_data in lacunas:
                    lacuna = Lacuna(
                        licitacao_id=licitacao.id,
                        **lacuna_data
                    )
                    db.session.add(lacuna)
                    
                    # Estatísticas
                    tipo = lacuna_data['tipo_lacuna']
                    lacunas_por_tipo[tipo] = lacunas_por_tipo.get(tipo, 0) + 1
                    
                    if lacuna_data['oportunidade_recurso']:
                        oportunidades_recurso += 1
                
                db.session.commit()
                
            except Exception as e:
                logger.error(f"Erro ao analisar licitação {licitacao.id}: {e}")
                db.session.rollback()
                continue
        
        return {
            'total_analisadas': total_analisadas,
            'total_lacunas': total_lacunas,
            'lacunas_por_tipo': lacunas_por_tipo,
            'oportunidades_recurso': oportunidades_recurso,
            'taxa_lacunas': total_lacunas / total_analisadas if total_analisadas > 0 else 0
        }
    
    def get_recommendations(self, lacuna: Lacuna) -> List[str]:
        """
        Gera recomendações para explorar uma lacuna específica
        
        Args:
            lacuna: Lacuna identificada
            
        Returns:
            Lista de recomendações
        """
        recomendacoes = []
        
        if lacuna.tipo_lacuna == 'documentacao':
            recomendacoes.extend([
                'Verificar se todos os documentos obrigatórios foram solicitados',
                'Analisar se os prazos para apresentação de documentos são adequados',
                'Verificar se há exigências documentais excessivas ou desnecessárias'
            ])
        
        elif lacuna.tipo_lacuna == 'tecnica':
            recomendacoes.extend([
                'Questionar especificações técnicas muito restritivas',
                'Verificar se os requisitos técnicos são proporcionais ao objeto',
                'Analisar se há direcionamento para marca ou fornecedor específico'
            ])
        
        elif lacuna.tipo_lacuna == 'juridica':
            recomendacoes.extend([
                'Verificar conformidade com a Lei 14.133/2021',
                'Analisar se os princípios da licitação foram observados',
                'Verificar se há vícios no procedimento licitatório'
            ])
        
        elif lacuna.tipo_lacuna == 'economica':
            recomendacoes.extend([
                'Questionar critérios de julgamento inadequados',
                'Verificar se o orçamento estimativo é realista',
                'Analisar se há desequilíbrio econômico-financeiro'
            ])
        
        elif lacuna.tipo_lacuna == 'formal':
            recomendacoes.extend([
                'Verificar se os prazos legais foram observados',
                'Analisar se há contradições no edital',
                'Verificar se os critérios de habilitação são adequados'
            ])
        
        # Recomendações gerais baseadas na gravidade
        if lacuna.gravidade == 'alta':
            recomendacoes.append('Considerar impugnação do edital ou recurso administrativo')
        elif lacuna.gravidade == 'media':
            recomendacoes.append('Solicitar esclarecimentos ao órgão licitante')
        
        return recomendacoes

