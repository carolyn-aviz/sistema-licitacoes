# Sistema de Mapeamento de Licitações Brasileiras

## 🎯 Visão Geral

Sistema completo para mapear licitações brasileiras e identificar lacunas que podem gerar oportunidades para ofertar recursos a empresas participantes de certames licitatórios.

### ✨ Principais Funcionalidades

- **Coleta Automatizada**: Integração com APIs oficiais (PNCP, Compras.gov.br, portais de transparência)
- **Análise Inteligente**: Identificação automática de lacunas em licitações
- **Dashboard Interativo**: Visualização de dados e estatísticas em tempo real
- **Filtros Avançados**: Busca e segmentação por múltiplos critérios
- **Relatórios Detalhados**: Documentação fundamentada para recursos
- **Interface Responsiva**: Acesso via web em qualquer dispositivo

## 🚀 Instalação Rápida

### Pré-requisitos

- Python 3.11 ou superior
- Sistema operacional Linux (Ubuntu 22.04 recomendado)
- 4GB RAM mínimo
- 50GB espaço em disco
- Conexão estável com internet

### Passos de Instalação

1. **Clone o repositório**
```bash
git clone <url-do-repositorio>
cd sistema-licitacoes
```

2. **Crie e ative o ambiente virtual**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Configure o banco de dados**
```bash
python -c "from src.main import app; from src.models.licitacao import db; app.app_context().push(); db.create_all()"
```

5. **Inicie o servidor**
```bash
python src/main.py
```

6. **Acesse o sistema**
Abra seu navegador e acesse: `http://localhost:5000`

## 📊 Como Usar

### 1. Primeira Coleta de Dados

1. Acesse a seção "Coleta de Dados"
2. Configure o período desejado (recomendado: 30 dias)
3. Clique em "Iniciar Coleta"
4. Aguarde a conclusão do processo

### 2. Visualizando Licitações

1. Acesse a seção "Licitações"
2. Use os filtros para segmentar por:
   - Órgão (CNPJ ou nome)
   - Modalidade (Pregão, Concorrência, etc.)
   - Situação (Aberta, Finalizada, etc.)
   - Período de publicação
3. Clique em uma licitação para ver detalhes

### 3. Analisando Lacunas

1. Na visualização de uma licitação, clique no ícone de análise (🔍)
2. O sistema identificará automaticamente possíveis lacunas
3. Revise as lacunas encontradas por categoria:
   - **Formal**: Prazos, procedimentos
   - **Técnica**: Especificações inadequadas
   - **Jurídica**: Violações legais
   - **Econômica**: Valores desproporcionais
   - **Documental**: Documentação irregular

### 4. Gerando Relatórios

1. Acesse a seção "Lacunas"
2. Filtre as lacunas de interesse
3. Selecione as lacunas para o relatório
4. Escolha o formato (PDF, Word, Excel)
5. Personalize com suas informações
6. Faça o download do relatório

## 🔧 Configuração Avançada

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Configurações do Flask
FLASK_ENV=production
SECRET_KEY=sua_chave_secreta_aqui

# Configurações do Banco
DATABASE_URL=sqlite:///database/app.db

# APIs Externas (opcional)
PNCP_API_KEY=sua_chave_pncp
COMPRAS_API_KEY=sua_chave_compras
```

### Configuração de Proxy (se necessário)

```bash
export HTTP_PROXY=http://seu-proxy:porta
export HTTPS_PROXY=https://seu-proxy:porta
```

## 📁 Estrutura do Projeto

```
sistema-licitacoes/
├── src/
│   ├── main.py                 # Aplicação principal Flask
│   ├── models/                 # Modelos de dados
│   │   ├── licitacao.py       # Modelo de licitações
│   │   └── user.py            # Modelo de usuários
│   ├── routes/                 # Rotas da API
│   │   ├── licitacao.py       # Rotas de licitações
│   │   └── analysis.py        # Rotas de análise
│   ├── services/               # Serviços de negócio
│   │   ├── api_collector.py   # Coleta de dados
│   │   └── lacuna_analyzer.py # Análise de lacunas
│   └── static/                 # Arquivos estáticos
│       ├── index.html         # Interface principal
│       └── app.js             # JavaScript da aplicação
├── database/                   # Banco de dados SQLite
├── requirements.txt           # Dependências Python
├── README.md                  # Este arquivo
└── DOCUMENTACAO_COMPLETA.md   # Documentação detalhada
```

## 🛠️ Desenvolvimento

### Executando em Modo Debug

```bash
export FLASK_ENV=development
python src/main.py
```

### Executando Testes

```bash
python -m pytest tests/
```

### Adicionando Novos Conectores

1. Crie um novo arquivo em `src/services/`
2. Implemente a interface padrão de coleta
3. Registre o conector em `api_collector.py`
4. Teste a integração

## 🔍 Tipos de Lacunas Identificadas

### Lacunas Formais
- Prazos insuficientes para modalidade
- Procedimentos inadequados
- Critérios de habilitação excessivos
- Falhas na publicidade

### Lacunas Técnicas
- Especificações muito restritivas
- Direcionamento para marcas específicas
- Requisitos técnicos inadequados
- Qualificação técnica irregular

### Lacunas Jurídicas
- Violação de princípios licitatórios
- Descumprimento da Lei 14.133/2021
- Procedimentos irregulares
- Normas não observadas

### Lacunas Econômicas
- Preços inexequíveis
- Valores desproporcionais
- Orçamentos inadequados
- Propostas desequilibradas

### Lacunas Documentais
- Documentos obrigatórios ausentes
- Certidões vencidas
- Comprovantes não anexados
- Declarações faltantes

## 📈 Métricas e Indicadores

O sistema fornece métricas importantes:

- **Total de Licitações**: Processos mapeados
- **Lacunas Identificadas**: Irregularidades encontradas
- **Oportunidades de Recurso**: Lacunas com potencial
- **Taxa de Sucesso**: Eficácia das análises

## 🆘 Solução de Problemas

### Erro de Conexão com APIs
- Verifique sua conexão com internet
- Confirme se as APIs estão funcionais
- Verifique configurações de proxy

### Banco de Dados Corrompido
```bash
rm database/app.db
python -c "from src.main import app; from src.models.licitacao import db; app.app_context().push(); db.create_all()"
```

### Performance Lenta
- Verifique recursos do sistema (RAM, CPU)
- Considere aumentar hardware
- Otimize filtros de busca

## 📞 Suporte

Para suporte técnico ou dúvidas:

1. Consulte a documentação completa em `DOCUMENTACAO_COMPLETA.md`
2. Verifique os logs do sistema em `logs/`
3. Entre em contato com o suporte técnico

## 📄 Licença

Este sistema foi desenvolvido para uso especializado em análise de licitações públicas brasileiras. Consulte os termos de uso para mais informações.

## 🤝 Contribuições

Contribuições são bem-vindas! Para contribuir:

1. Faça um fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Abra um Pull Request

---

**Desenvolvido por:** Manus AI  
**Versão:** 1.0  
**Data:** Setembro 2025

