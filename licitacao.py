from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Licitacao(db.Model):
    __tablename__ = 'licitacoes'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_processo = db.Column(db.String(100), nullable=False)
    orgao_cnpj = db.Column(db.String(20), nullable=False)
    orgao_nome = db.Column(db.String(200), nullable=False)
    modalidade = db.Column(db.String(50), nullable=False)
    objeto = db.Column(db.Text, nullable=False)
    valor_estimado = db.Column(db.Float)
    data_publicacao = db.Column(db.DateTime, nullable=False)
    data_abertura = db.Column(db.DateTime)
    situacao = db.Column(db.String(50), nullable=False)
    fonte_dados = db.Column(db.String(50), nullable=False)  # PNCP, Portal Transparência, etc.
    url_edital = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    participantes = db.relationship('Participante', backref='licitacao', lazy=True)
    lacunas = db.relationship('Lacuna', backref='licitacao', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_processo': self.numero_processo,
            'orgao_cnpj': self.orgao_cnpj,
            'orgao_nome': self.orgao_nome,
            'modalidade': self.modalidade,
            'objeto': self.objeto,
            'valor_estimado': self.valor_estimado,
            'data_publicacao': self.data_publicacao.isoformat() if self.data_publicacao else None,
            'data_abertura': self.data_abertura.isoformat() if self.data_abertura else None,
            'situacao': self.situacao,
            'fonte_dados': self.fonte_dados,
            'url_edital': self.url_edital,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Participante(db.Model):
    __tablename__ = 'participantes'
    
    id = db.Column(db.Integer, primary_key=True)
    licitacao_id = db.Column(db.Integer, db.ForeignKey('licitacoes.id'), nullable=False)
    empresa_cnpj = db.Column(db.String(20), nullable=False)
    empresa_nome = db.Column(db.String(200), nullable=False)
    valor_proposta = db.Column(db.Float)
    classificacao = db.Column(db.Integer)
    situacao = db.Column(db.String(50))  # vencedor, desclassificado, etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'licitacao_id': self.licitacao_id,
            'empresa_cnpj': self.empresa_cnpj,
            'empresa_nome': self.empresa_nome,
            'valor_proposta': self.valor_proposta,
            'classificacao': self.classificacao,
            'situacao': self.situacao,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Lacuna(db.Model):
    __tablename__ = 'lacunas'
    
    id = db.Column(db.Integer, primary_key=True)
    licitacao_id = db.Column(db.Integer, db.ForeignKey('licitacoes.id'), nullable=False)
    tipo_lacuna = db.Column(db.String(100), nullable=False)  # documentacao, tecnica, juridica, etc.
    descricao = db.Column(db.Text, nullable=False)
    gravidade = db.Column(db.String(20), nullable=False)  # baixa, media, alta
    oportunidade_recurso = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(50), default='identificada')  # identificada, analisada, recurso_interposto
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'licitacao_id': self.licitacao_id,
            'tipo_lacuna': self.tipo_lacuna,
            'descricao': self.descricao,
            'gravidade': self.gravidade,
            'oportunidade_recurso': self.oportunidade_recurso,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

