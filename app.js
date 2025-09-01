// Sistema de Mapeamento de Licitações - Frontend JavaScript

class LicitacaoSystem {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.charts = {};
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadDashboardData();
        this.loadLicitacoes();
    }

    setupEventListeners() {
        // Menu toggle
        document.getElementById('menuToggle').addEventListener('click', () => {
            const mobileMenu = document.getElementById('mobileMenu');
            mobileMenu.classList.toggle('hidden');
        });

        // Navigation
        document.querySelectorAll('nav a').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const target = e.target.getAttribute('href').substring(1);
                this.showSection(target);
            });
        });

        // Filtros
        document.getElementById('aplicarFiltros').addEventListener('click', () => {
            this.applyFilters();
        });

        document.getElementById('limparFiltros').addEventListener('click', () => {
            this.clearFilters();
        });

        // Refresh
        document.getElementById('refreshLicitacoes').addEventListener('click', () => {
            this.loadLicitacoes();
        });

        // Coleta de dados
        document.getElementById('iniciarColeta').addEventListener('click', () => {
            this.startDataCollection();
        });

        // Modal
        document.getElementById('fecharModal').addEventListener('click', () => {
            this.closeModal();
        });
    }

    showSection(sectionId) {
        // Hide all sections
        document.querySelectorAll('main section').forEach(section => {
            section.style.display = 'none';
        });

        // Show target section
        const targetSection = document.getElementById(sectionId);
        if (targetSection) {
            targetSection.style.display = 'block';
        }

        // Hide mobile menu
        document.getElementById('mobileMenu').classList.add('hidden');
    }

    async loadDashboardData() {
        try {
            this.showLoading();
            const response = await fetch('/api/dashboard/stats');
            const result = await response.json();

            if (result.success) {
                this.updateDashboardStats(result.data);
                this.createCharts(result.data);
            } else {
                console.error('Erro ao carregar dados do dashboard:', result.error);
            }
        } catch (error) {
            console.error('Erro ao carregar dashboard:', error);
        } finally {
            this.hideLoading();
        }
    }

    updateDashboardStats(data) {
        document.getElementById('totalLicitacoes').textContent = data.totais.licitacoes || 0;
        document.getElementById('totalLacunas').textContent = data.totais.lacunas || 0;
        document.getElementById('oportunidadesRecurso').textContent = data.totais.oportunidades_recurso || 0;
        
        // Calcular taxa de sucesso (exemplo)
        const taxaSucesso = data.totais.licitacoes > 0 ? 
            Math.round((data.totais.oportunidades_recurso / data.totais.lacunas) * 100) : 0;
        document.getElementById('taxaSucesso').textContent = `${taxaSucesso}%`;
    }

    createCharts(data) {
        // Chart de modalidades
        const modalidadesCtx = document.getElementById('modalidadesChart').getContext('2d');
        if (this.charts.modalidades) {
            this.charts.modalidades.destroy();
        }
        
        this.charts.modalidades = new Chart(modalidadesCtx, {
            type: 'doughnut',
            data: {
                labels: data.modalidades.map(m => m.modalidade),
                datasets: [{
                    data: data.modalidades.map(m => m.count),
                    backgroundColor: [
                        '#3B82F6', '#EF4444', '#10B981', '#F59E0B', '#8B5CF6'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });

        // Chart de gravidades
        const gravidadesCtx = document.getElementById('gravidadesChart').getContext('2d');
        if (this.charts.gravidades) {
            this.charts.gravidades.destroy();
        }

        this.charts.gravidades = new Chart(gravidadesCtx, {
            type: 'bar',
            data: {
                labels: data.gravidades.map(g => g.gravidade),
                datasets: [{
                    label: 'Quantidade',
                    data: data.gravidades.map(g => g.count),
                    backgroundColor: ['#10B981', '#F59E0B', '#EF4444']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    async loadLicitacoes(page = 1) {
        try {
            this.showLoading();
            
            const params = new URLSearchParams({
                page: page,
                per_page: 20,
                ...this.currentFilters
            });

            const response = await fetch(`/api/licitacoes?${params}`);
            const result = await response.json();

            if (result.success) {
                this.renderLicitacoesTable(result.data);
                this.renderPagination(result.pagination);
                this.currentPage = page;
            } else {
                console.error('Erro ao carregar licitações:', result.error);
                this.showError('Erro ao carregar licitações');
            }
        } catch (error) {
            console.error('Erro ao carregar licitações:', error);
            this.showError('Erro de conexão');
        } finally {
            this.hideLoading();
        }
    }

    renderLicitacoesTable(licitacoes) {
        const tbody = document.getElementById('licitacoesTableBody');
        tbody.innerHTML = '';

        if (licitacoes.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="px-6 py-4 text-center text-gray-500">
                        Nenhuma licitação encontrada
                    </td>
                </tr>
            `;
            return;
        }

        licitacoes.forEach(licitacao => {
            const row = document.createElement('tr');
            row.className = 'hover:bg-gray-50';
            
            const valor = licitacao.valor_estimado ? 
                new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(licitacao.valor_estimado) : 
                'N/A';

            const dataPublicacao = licitacao.data_publicacao ? 
                new Date(licitacao.data_publicacao).toLocaleDateString('pt-BR') : 
                'N/A';

            row.innerHTML = `
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    ${licitacao.numero_processo}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    <div>
                        <div class="font-medium">${licitacao.orgao_nome}</div>
                        <div class="text-gray-500">${licitacao.orgao_cnpj}</div>
                    </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    ${licitacao.modalidade}
                </td>
                <td class="px-6 py-4 text-sm text-gray-900 max-w-xs truncate">
                    ${licitacao.objeto}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    ${valor}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                    <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${this.getStatusColor(licitacao.situacao)}">
                        ${licitacao.situacao}
                    </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button onclick="licitacaoSystem.viewLicitacao(${licitacao.id})" 
                            class="text-blue-600 hover:text-blue-900 mr-2">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button onclick="licitacaoSystem.analyzeLacunas(${licitacao.id})" 
                            class="text-green-600 hover:text-green-900">
                        <i class="fas fa-search"></i>
                    </button>
                </td>
            `;
            
            tbody.appendChild(row);
        });
    }

    getStatusColor(status) {
        const colors = {
            'Aberta': 'bg-green-100 text-green-800',
            'Em andamento': 'bg-yellow-100 text-yellow-800',
            'Finalizada': 'bg-gray-100 text-gray-800',
            'Cancelada': 'bg-red-100 text-red-800'
        };
        return colors[status] || 'bg-gray-100 text-gray-800';
    }

    renderPagination(pagination) {
        const paginationDiv = document.getElementById('pagination');
        
        if (pagination.pages <= 1) {
            paginationDiv.innerHTML = '';
            return;
        }

        let paginationHTML = `
            <div class="flex items-center justify-between">
                <div class="text-sm text-gray-700">
                    Mostrando ${((pagination.page - 1) * pagination.per_page) + 1} a 
                    ${Math.min(pagination.page * pagination.per_page, pagination.total)} de 
                    ${pagination.total} resultados
                </div>
                <div class="flex space-x-2">
        `;

        // Previous button
        if (pagination.has_prev) {
            paginationHTML += `
                <button onclick="licitacaoSystem.loadLicitacoes(${pagination.page - 1})" 
                        class="px-3 py-2 text-sm bg-white border border-gray-300 rounded-md hover:bg-gray-50">
                    Anterior
                </button>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            const isActive = i === pagination.page;
            paginationHTML += `
                <button onclick="licitacaoSystem.loadLicitacoes(${i})" 
                        class="px-3 py-2 text-sm ${isActive ? 'bg-blue-600 text-white' : 'bg-white text-gray-700'} border border-gray-300 rounded-md hover:bg-gray-50">
                    ${i}
                </button>
            `;
        }

        // Next button
        if (pagination.has_next) {
            paginationHTML += `
                <button onclick="licitacaoSystem.loadLicitacoes(${pagination.page + 1})" 
                        class="px-3 py-2 text-sm bg-white border border-gray-300 rounded-md hover:bg-gray-50">
                    Próximo
                </button>
            `;
        }

        paginationHTML += `
                </div>
            </div>
        `;

        paginationDiv.innerHTML = paginationHTML;
    }

    applyFilters() {
        this.currentFilters = {};
        
        const orgao = document.getElementById('filtroOrgao').value;
        const modalidade = document.getElementById('filtroModalidade').value;
        const situacao = document.getElementById('filtroSituacao').value;
        const dataInicio = document.getElementById('filtroDataInicio').value;
        const dataFim = document.getElementById('filtroDataFim').value;

        if (orgao) this.currentFilters.orgao_cnpj = orgao;
        if (modalidade) this.currentFilters.modalidade = modalidade;
        if (situacao) this.currentFilters.situacao = situacao;
        if (dataInicio) this.currentFilters.data_inicio = dataInicio;
        if (dataFim) this.currentFilters.data_fim = dataFim;

        this.loadLicitacoes(1);
    }

    clearFilters() {
        document.getElementById('filtroOrgao').value = '';
        document.getElementById('filtroModalidade').value = '';
        document.getElementById('filtroSituacao').value = '';
        document.getElementById('filtroDataInicio').value = '';
        document.getElementById('filtroDataFim').value = '';
        
        this.currentFilters = {};
        this.loadLicitacoes(1);
    }

    async startDataCollection() {
        try {
            const diasColeta = document.getElementById('diasColeta').value;
            const statusDiv = document.getElementById('coletaStatus');
            const resultadoDiv = document.getElementById('coletaResultado');
            const botao = document.getElementById('iniciarColeta');

            // Mostrar status de carregamento
            statusDiv.classList.remove('hidden');
            resultadoDiv.classList.add('hidden');
            botao.disabled = true;

            const response = await fetch('/api/licitacoes/collect', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    days_back: parseInt(diasColeta)
                })
            });

            const result = await response.json();

            // Esconder status de carregamento
            statusDiv.classList.add('hidden');
            botao.disabled = false;

            // Mostrar resultado
            resultadoDiv.classList.remove('hidden');
            
            if (result.success) {
                resultadoDiv.className = 'mt-4 p-4 rounded-lg bg-green-100 border border-green-300';
                resultadoDiv.innerHTML = `
                    <div class="flex items-center space-x-2 text-green-800">
                        <i class="fas fa-check-circle"></i>
                        <span class="font-semibold">Coleta concluída com sucesso!</span>
                    </div>
                    <div class="mt-2 text-sm text-green-700">
                        <p>${result.message}</p>
                        <ul class="mt-2 list-disc list-inside">
                            <li>Novos registros: ${result.stats.saved}</li>
                            <li>Registros atualizados: ${result.stats.updated}</li>
                            <li>Total coletado: ${result.stats.total_collected}</li>
                        </ul>
                    </div>
                `;
                
                // Atualizar dados
                this.loadDashboardData();
                this.loadLicitacoes();
            } else {
                resultadoDiv.className = 'mt-4 p-4 rounded-lg bg-red-100 border border-red-300';
                resultadoDiv.innerHTML = `
                    <div class="flex items-center space-x-2 text-red-800">
                        <i class="fas fa-exclamation-circle"></i>
                        <span class="font-semibold">Erro na coleta de dados</span>
                    </div>
                    <div class="mt-2 text-sm text-red-700">
                        ${result.error}
                    </div>
                `;
            }
        } catch (error) {
            console.error('Erro na coleta:', error);
            this.showError('Erro de conexão durante a coleta');
        }
    }

    async viewLicitacao(id) {
        try {
            this.showLoading();
            const response = await fetch(`/api/licitacoes/${id}`);
            const result = await response.json();

            if (result.success) {
                this.showLicitacaoModal(result.data);
            } else {
                this.showError('Erro ao carregar detalhes da licitação');
            }
        } catch (error) {
            console.error('Erro ao visualizar licitação:', error);
            this.showError('Erro de conexão');
        } finally {
            this.hideLoading();
        }
    }

    showLicitacaoModal(licitacao) {
        const modal = document.getElementById('licitacaoModal');
        const detalhes = document.getElementById('licitacaoDetalhes');

        const valor = licitacao.valor_estimado ? 
            new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(licitacao.valor_estimado) : 
            'N/A';

        detalhes.innerHTML = `
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                    <h4 class="font-semibold text-gray-800 mb-2">Informações Básicas</h4>
                    <div class="space-y-2 text-sm">
                        <p><strong>Processo:</strong> ${licitacao.numero_processo}</p>
                        <p><strong>Modalidade:</strong> ${licitacao.modalidade}</p>
                        <p><strong>Situação:</strong> ${licitacao.situacao}</p>
                        <p><strong>Valor Estimado:</strong> ${valor}</p>
                        <p><strong>Fonte:</strong> ${licitacao.fonte_dados}</p>
                    </div>
                </div>
                <div>
                    <h4 class="font-semibold text-gray-800 mb-2">Órgão</h4>
                    <div class="space-y-2 text-sm">
                        <p><strong>Nome:</strong> ${licitacao.orgao_nome}</p>
                        <p><strong>CNPJ:</strong> ${licitacao.orgao_cnpj}</p>
                    </div>
                </div>
            </div>
            <div class="mt-6">
                <h4 class="font-semibold text-gray-800 mb-2">Objeto</h4>
                <p class="text-sm text-gray-700">${licitacao.objeto}</p>
            </div>
            ${licitacao.lacunas && licitacao.lacunas.length > 0 ? `
                <div class="mt-6">
                    <h4 class="font-semibold text-gray-800 mb-2">Lacunas Identificadas</h4>
                    <div class="space-y-2">
                        ${licitacao.lacunas.map(lacuna => `
                            <div class="p-3 bg-gray-50 rounded-lg">
                                <div class="flex justify-between items-start">
                                    <div>
                                        <span class="font-medium">${lacuna.tipo_lacuna}</span>
                                        <span class="ml-2 px-2 py-1 text-xs rounded-full ${this.getGravidadeColor(lacuna.gravidade)}">
                                            ${lacuna.gravidade}
                                        </span>
                                    </div>
                                    ${lacuna.oportunidade_recurso ? '<i class="fas fa-balance-scale text-green-600" title="Oportunidade de Recurso"></i>' : ''}
                                </div>
                                <p class="text-sm text-gray-600 mt-1">${lacuna.descricao}</p>
                            </div>
                        `).join('')}
                    </div>
                </div>
            ` : ''}
        `;

        modal.classList.remove('hidden');
    }

    getGravidadeColor(gravidade) {
        const colors = {
            'baixa': 'bg-green-100 text-green-800',
            'media': 'bg-yellow-100 text-yellow-800',
            'alta': 'bg-red-100 text-red-800'
        };
        return colors[gravidade] || 'bg-gray-100 text-gray-800';
    }

    closeModal() {
        document.getElementById('licitacaoModal').classList.add('hidden');
    }

    async analyzeLacunas(id) {
        try {
            this.showLoading();
            
            const response = await fetch(`/api/analyze/licitacao/${id}`, {
                method: 'POST'
            });
            
            const result = await response.json();
            
            if (result.success) {
                alert(`Análise concluída! ${result.data.length} lacunas identificadas.`);
                // Recarregar dados se estivermos na visualização de detalhes
                this.viewLicitacao(id);
            } else {
                this.showError('Erro na análise de lacunas: ' + result.error);
            }
        } catch (error) {
            console.error('Erro ao analisar lacunas:', error);
            this.showError('Erro de conexão durante a análise');
        } finally {
            this.hideLoading();
        }
    }

    showLoading() {
        document.getElementById('loadingOverlay').classList.add('active');
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('active');
    }

    showError(message) {
        // Implementar notificação de erro
        console.error(message);
        alert(message);
    }
}

// Inicializar o sistema quando a página carregar
let licitacaoSystem;
document.addEventListener('DOMContentLoaded', () => {
    licitacaoSystem = new LicitacaoSystem();
});

