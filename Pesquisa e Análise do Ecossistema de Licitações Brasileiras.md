# Pesquisa e Análise do Ecossistema de Licitações Brasileiras

## Leis Principais:

*   **Lei nº 14.133/2021 (Nova Lei de Licitações e Contratos Administrativos):** Estabelece normas gerais de licitação e contratação para as Administrações Públicas diretas, autárquicas e fundacionais. É a legislação mais recente e abrangente.
*   **Lei nº 8.666/1993:** Embora a Lei nº 14.133/2021 esteja em vigor, a Lei nº 8.666/1993 foi a principal legislação por muitos anos e ainda pode ser referenciada em alguns contextos de transição.

## Portais e Plataformas Relevantes:

*   **Portal Nacional de Contratações Públicas (PNCP):** Sítio eletrônico oficial destinado à divulgação centralizada e obrigatória de informações sobre as contratações públicas. Criado pela Lei nº 14.133/21, é uma fonte primária de dados sobre editais e licitações.
    *   URL: `https://www.gov.br/pncp/pt-br`
    *   Editais: `https://pncp.gov.br/app/editais`
*   **Portal da Transparência do Governo Federal:** Oferece informações consolidadas sobre licitações públicas que resultaram em contratos, incluindo modalidades, valores e principais participantes.
    *   URL: `https://portaldatransparencia.gov.br/licitacoes`
*   **Portal de Compras do Governo Federal:** Plataforma digital centralizada para licitações e compras públicas, alinhada com a Nova Lei de Licitações.
    *   URL: `https://www.gov.br/compras/pt-br`
*   **Compras BR:** Sistema para disputa de licitações eletrônicas, focado em Pregões Eletrônicos.
    *   URL: `https://comprasbr.com.br/`
*   **Portal de Compras Públicas:** Marketplace de compras públicas que conecta empresas a negócios públicos.
    *   URL: `https://www.portaldecompraspublicas.com.br/`

## Funcionamento Geral das Licitações:

Licitação é um procedimento administrativo formal utilizado pela administração pública para contratar serviços, adquirir produtos, realizar obras, alienações e locações. O objetivo é garantir a isonomia, a economicidade e a eficiência na aplicação dos recursos públicos. O processo envolve a publicação de editais, apresentação de propostas pelas empresas, julgamento e homologação, culminando na contratação do vencedor.



## APIs e Fontes de Dados:

*   **Portal Nacional de Contratações Públicas (PNCP) - API:**
    *   Documentação Swagger UI: `https://pncp.gov.br/api/consulta/swagger-ui/index.html`
    *   Endpoint relevante: `GET /v1/contratacoes/publicacao` - Permite consultar contratações por data de publicação. Parâmetros incluem `dataInicial`, `dataFinal`, `pagina` e `tamanhoPagina`.
*   **Portal da Transparência do Governo Federal - API:**
    *   Documentação: `https://portaldatransparencia.gov.br/api-de-dados`
    *   Swagger UI: `https://api-d.portaldatransparencia.gov.br/swagger-ui.html`
    *   Oferece endpoints para consultar licitações do Poder Executivo Federal.
*   **Dados Abertos - Compras Governamentais:**
    *   Documentação: `https://compras.dados.gov.br/docs/licitacoes/v1/licitacoes.html`
    *   URL: `http://compras.dados.gov.br/licitacoes/v1/licitacoes`
    *   Fornece uma lista de informações relacionadas às licitações.

Estas APIs serão cruciais para a coleta de dados sobre licitações realizadas, permitindo o mapeamento e a posterior análise para identificação de lacunas.

