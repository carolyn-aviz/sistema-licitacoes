from flask import Blueprint, request, jsonify
from src.models.licitacao import db, Licitacao, Lacuna
from src.services.lacuna_analyzer import LacunaAnalyzer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.route('/analyze/licitacao/<int:licitacao_id>', methods=['POST'])
def analyze_licitacao(licitacao_id):
    """Analisa uma licitação específica em busca de lacunas"""
    try:
        licitacao = Licitacao.query.get_or_404(licitacao_id)
        analyzer = LacunaAnalyzer()
        
        # Remover lacunas existentes para esta licitação
        Lacuna.query.filter_by(licitacao_id=licitacao_id).delete()
        
        # Analisar lacunas
        lacunas_data = analyzer.analyze_licitacao(licitacao)
        
        # Salvar lacunas identificadas
        lacunas_salvas = []
        for lacuna_data in lacunas_data:
            lacuna = Lacuna(
                licitacao_id=licitacao_id,
                **lacuna_data
            )
            db.session.add(lacuna)
            lacunas_salvas.append(lacuna)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{len(lacunas_salvas)} lacunas identificadas',
            'data': [lacuna.to_dict() for lacuna in lacunas_salvas]
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao analisar licitação {licitacao_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@analysis_bp.route('/analyze/batch', methods=['POST'])
def analyze_batch():
    """Analisa um lote de licitações"""
    try:
        data = request.get_json() or {}
        limit = data.get('limit', 100)
        
        # Buscar licitações sem lacunas analisadas
        licitacoes = db.session.query(Licitacao)\
            .outerjoin(Lacuna)\
            .filter(Lacuna.id.is_(None))\
            .limit(limit)\
            .all()
        
        if not licitacoes:
            return jsonify({
                'success': True,
                'message': 'Nenhuma licitação pendente de análise',
                'data': {'total_analisadas': 0}
            })
        
        analyzer = LacunaAnalyzer()
        resultado = analyzer.analyze_batch(licitacoes)
        
        return jsonify({
            'success': True,
            'message': f'Análise em lote concluída',
            'data': resultado
        })
        
    except Exception as e:
        logger.error(f"Erro na análise em lote: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@analysis_bp.route('/lacunas/<int:lacuna_id>/recommendations', methods=['GET'])
def get_recommendations(lacuna_id):
    """Retorna recomendações para uma lacuna específica"""
    try:
        lacuna = Lacuna.query.get_or_404(lacuna_id)
        analyzer = LacunaAnalyzer()
        
        recomendacoes = analyzer.get_recommendations(lacuna)
        
        return jsonify({
            'success': True,
            'data': {
                'lacuna': lacuna.to_dict(),
                'recomendacoes': recomendacoes
            }
        })
        
    except Exception as e:
        logger.error(f"Erro ao buscar recomendações para lacuna {lacuna_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@analysis_bp.route('/lacunas/stats', methods=['GET'])
def get_lacunas_stats():
    """Retorna estatísticas das lacunas identificadas"""
    try:
        # Estatísticas gerais
        total_lacunas = Lacuna.query.count()
        lacunas_com_oportunidade = Lacuna.query.filter_by(oportunidade_recurso=True).count()
        
        # Lacunas por tipo
        lacunas_por_tipo = db.session.query(
            Lacuna.tipo_lacuna,
            db.func.count(Lacuna.id).label('count')
        ).group_by(Lacuna.tipo_lacuna).all()
        
        # Lacunas por gravidade
        lacunas_por_gravidade = db.session.query(
            Lacuna.gravidade,
            db.func.count(Lacuna.id).label('count')
        ).group_by(Lacuna.gravidade).all()
        
        # Lacunas por status
        lacunas_por_status = db.session.query(
            Lacuna.status,
            db.func.count(Lacuna.id).label('count')
        ).group_by(Lacuna.status).all()
        
        # Top 10 órgãos com mais lacunas
        top_orgaos_lacunas = db.session.query(
            Licitacao.orgao_nome,
            db.func.count(Lacuna.id).label('count')
        ).join(Lacuna)\
         .group_by(Licitacao.orgao_nome)\
         .order_by(db.func.count(Lacuna.id).desc())\
         .limit(10).all()
        
        return jsonify({
            'success': True,
            'data': {
                'totais': {
                    'lacunas': total_lacunas,
                    'oportunidades_recurso': lacunas_com_oportunidade,
                    'taxa_oportunidade': (lacunas_com_oportunidade / total_lacunas * 100) if total_lacunas > 0 else 0
                },
                'por_tipo': [{'tipo': t[0], 'count': t[1]} for t in lacunas_por_tipo],
                'por_gravidade': [{'gravidade': g[0], 'count': g[1]} for g in lacunas_por_gravidade],
                'por_status': [{'status': s[0], 'count': s[1]} for s in lacunas_por_status],
                'top_orgaos': [{'orgao': o[0], 'count': o[1]} for o in top_orgaos_lacunas]
            }
        })
        
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas de lacunas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@analysis_bp.route('/lacunas/search', methods=['GET'])
def search_lacunas():
    """Busca lacunas com filtros avançados"""
    try:
        # Parâmetros de filtro
        tipo_lacuna = request.args.get('tipo_lacuna')
        gravidade = request.args.get('gravidade')
        oportunidade_recurso = request.args.get('oportunidade_recurso')
        status = request.args.get('status')
        orgao_cnpj = request.args.get('orgao_cnpj')
        
        # Paginação
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        
        # Query base
        query = db.session.query(Lacuna).join(Licitacao)
        
        # Aplicar filtros
        if tipo_lacuna:
            query = query.filter(Lacuna.tipo_lacuna == tipo_lacuna)
        if gravidade:
            query = query.filter(Lacuna.gravidade == gravidade)
        if oportunidade_recurso is not None:
            oportunidade_bool = oportunidade_recurso.lower() == 'true'
            query = query.filter(Lacuna.oportunidade_recurso == oportunidade_bool)
        if status:
            query = query.filter(Lacuna.status == status)
        if orgao_cnpj:
            query = query.filter(Licitacao.orgao_cnpj == orgao_cnpj)
        
        # Ordenar por data de criação (mais recentes primeiro)
        query = query.order_by(Lacuna.created_at.desc())
        
        # Paginação
        lacunas = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        # Incluir dados da licitação
        result_data = []
        for lacuna in lacunas.items:
            lacuna_dict = lacuna.to_dict()
            lacuna_dict['licitacao'] = lacuna.licitacao.to_dict()
            result_data.append(lacuna_dict)
        
        return jsonify({
            'success': True,
            'data': result_data,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': lacunas.total,
                'pages': lacunas.pages,
                'has_next': lacunas.has_next,
                'has_prev': lacunas.has_prev
            }
        })
        
    except Exception as e:
        logger.error(f"Erro na busca de lacunas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@analysis_bp.route('/lacunas/<int:lacuna_id>/status', methods=['PUT'])
def update_lacuna_status(lacuna_id):
    """Atualiza o status de uma lacuna"""
    try:
        lacuna = Lacuna.query.get_or_404(lacuna_id)
        data = request.get_json()
        
        new_status = data.get('status')
        if new_status not in ['identificada', 'analisada', 'recurso_interposto', 'resolvida']:
            return jsonify({
                'success': False, 
                'error': 'Status inválido'
            }), 400
        
        lacuna.status = new_status
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Status atualizado com sucesso',
            'data': lacuna.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Erro ao atualizar status da lacuna {lacuna_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

