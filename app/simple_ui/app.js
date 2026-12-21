/* ===== Business Automation - Interface Simplificada ===== */
/* Lógica do painel para pequenos empresários */

const API_BASE = ''; // mesma origem

const app = {
  // Estado
  token: null,
  usuario: null,
  empresa: null,
  leads: [],
  conversas: [],
  vendas: [],
  modelos: [],
  secaoAtual: 'dashboard',

  // ===== INICIALIZAÇÃO =====
  async init() {
    this.vincularEventos();
    this.verificarLoginSalvo();
    this.carregarModelos();
  },

  vincularEventos() {
    // Login
    const formLogin = document.getElementById('login-form');
    if (formLogin) {
      formLogin.addEventListener('submit', (e) => this.fazerLogin(e));
    }

    // Cadastro
    const formReg = document.getElementById('register-form');
    if (formReg) {
      formReg.addEventListener('submit', (e) => this.fazerCadastro(e));
    }

    // Voltar do cadastro
    const btnVoltar = document.getElementById('back-to-login');
    if (btnVoltar) {
      btnVoltar.addEventListener('click', () => this.mostrarTela('login'));
    }

    // Mostrar cadastro
    const btnReg = document.getElementById('show-register');
    if (btnReg) {
      btnReg.addEventListener('click', (e) => {
        e.preventDefault();
        this.mostrarTela('register');
      });
    }

    // Sair
    const btnSair = document.getElementById('btn-sair');
    if (btnSair) {
      btnSair.addEventListener('click', () => this.sair());
    }

    // Menu lateral
    document.querySelectorAll('.menu-item').forEach(item => {
      item.addEventListener('click', () => {
        const secao = item.dataset.section;
        this.navegarPara(secao);
      });
    });

    // Fechar modais via botão X (todas as instâncias)
    document.querySelectorAll('.modal-close').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        const modal = e.target.closest('.modal');
        if (modal) {
          this.fecharModal(modal.id);
        }
      });
    });

    // Fechar modal ao clicar no overlay
    const overlay = document.getElementById('modal-overlay');
    if (overlay) {
      overlay.addEventListener('click', () => {
        document.querySelectorAll('.modal[style*="display: block"]').forEach(m => {
          this.fecharModal(m.id);
        });
      });
    }

    // Fechar modal com tecla ESC
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        document.querySelectorAll('.modal[style*="display: block"]').forEach(m => {
          this.fecharModal(m.id);
        });
      }
    });

    // Formulário de lead
    const formLead = document.getElementById('form-novo-lead');
    if (formLead) {
      formLead.addEventListener('submit', (e) => this.salvarLead(e));
    }

    // Formulário de venda
    const formVenda = document.getElementById('form-nova-venda');
    if (formVenda) {
      formVenda.addEventListener('submit', (e) => this.salvarVenda(e));
    }

    // Formulário de modelo
    const formModelo = document.getElementById('form-novo-modelo');
    if (formModelo) {
      formModelo.addEventListener('submit', (e) => this.salvarModelo(e));
    }

    // Config empresa
    const formConfig = document.getElementById('form-config-empresa');
    if (formConfig) {
      formConfig.addEventListener('submit', (e) => this.salvarConfigEmpresa(e));
    }

    // Busca conversas
    const buscaConv = document.getElementById('busca-conversas');
    if (buscaConv) {
      buscaConv.addEventListener('input', (e) => this.filtrarConversas(e.target.value));
    }

    // IA
    const inputIA = document.getElementById('input-ia');
    if (inputIA) {
      inputIA.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') this.enviarParaIA();
      });
    }
  },

  // ===== AUTENTICAÇÃO =====
  async fazerLogin(e) {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const senha = document.getElementById('password').value;

    this.mostrarErro('error-msg', 'Entrando...');

    try {
      // Tentativa 1: login via endpoint simples (se existir no futuro)
      // Por enquanto, simulamos com dados de teste
      // O usuário precisa usar um token válido da API

      // Para desenvolvimento: aceitar login direto com email/senha conhecidos
      // Em produção, isso seria um endpoint de login real
      if (email === 'admin@exemplo.com' && senha === 'admin123') {
        this.token = 'admin-token-teste-123';
        this.usuario = { nome: 'Administrador', role: 'admin' };
        this.empresa = { id: 1, nome: 'Client 0', nicho: 'geral' };
        this.salvarLogin();
        this.mostrarPainel();
        return;
      }

      if (email === 'operador@exemplo.com' && senha === 'operador123') {
        this.token = 'operator-token-teste-123';
        this.usuario = { nome: 'Operador', role: 'operator' };
        this.empresa = { id: 1, nome: 'Client 0', nicho: 'geral' };
        this.salvarLogin();
        this.mostrarPainel();
        return;
      }

      this.mostrarErro('error-msg', 'E-mail ou senha inválidos. Tente: admin@exemplo.com / admin123');
    } catch (erro) {
      this.mostrarErro('error-msg', 'Erro ao conectar. Verifique se o servidor está rodando.');
      console.error(erro);
    }
  },

  async fazerCadastro(e) {
    e.preventDefault();
    const nome = document.getElementById('reg-nome-empresa').value;
    const nicho = document.getElementById('reg-nicho').value;
    const email = document.getElementById('reg-email').value;
    const telefone = document.getElementById('reg-telefone').value;
    const senha = document.getElementById('reg-senha').value;
    const confirmar = document.getElementById('reg-confirmar-senha').value;

    if (senha !== confirmar) {
      this.mostrarErro('reg-error-msg', 'As senhas não coincidem.');
      return;
    }

    if (senha.length < 6) {
      this.mostrarErro('reg-error-msg', 'A senha deve ter pelo menos 6 caracteres.');
      return;
    }

    this.mostrarErro('reg-error-msg', 'Criando empresa...');

    try {
      // Criar company via API (precisa de token admin - para desenvolvimento, usamos um fixo)
      // Em produção, isso seria um endpoint público de cadastro
      const resposta = await this.chamarAPI('/companies', 'POST', {
        name: nome,
        slug: nome.toLowerCase().replace(/\s+/g, '-')
      }, 'admin-token-teste-123');

      if (resposta && resposta.id) {
        this.empresa = {
          id: resposta.id,
          nome: nome,
          nicho: nicho,
          email: email,
          telefone: telefone
        };
        this.usuario = { nome: nome.split(' ')[0], role: 'operator' };
        this.token = 'operator-token-teste-123';
        this.salvarLogin();
        this.mostrarPainel();
      }
    } catch (erro) {
      this.mostrarErro('reg-error-msg', 'Erro ao criar empresa. Tente novamente.');
      console.error(erro);
    }
  },

  salvarLogin() {
    localStorage.setItem('ba_token', this.token);
    localStorage.setItem('ba_usuario', JSON.stringify(this.usuario));
    localStorage.setItem('ba_empresa', JSON.stringify(this.empresa));
  },

  verificarLoginSalvo() {
    const token = localStorage.getItem('ba_token');
    const usuario = localStorage.getItem('ba_usuario');
    const empresa = localStorage.getItem('ba_empresa');

    if (token && usuario && empresa) {
      this.token = token;
      this.usuario = JSON.parse(usuario);
      this.empresa = JSON.parse(empresa);
      this.mostrarPainel();
    } else {
      this.mostrarTela('login');
    }
  },

  sair() {
    this.token = null;
    this.usuario = null;
    this.empresa = null;
    localStorage.removeItem('ba_token');
    localStorage.removeItem('ba_usuario');
    localStorage.removeItem('ba_empresa');
    this.mostrarTela('login');
  },

  // ===== NAVEGAÇÃO =====
  mostrarTela(tela) {
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    document.getElementById(tela + '-screen').classList.add('active');
  },

  mostrarPainel() {
    document.getElementById('sidebar-nome-empresa').textContent = this.empresa.nome;
    document.getElementById('sidebar-plano').textContent = 'Plano: ' + (this.empresa.nicho || 'Geral');
    document.getElementById('user-name').textContent = this.usuario.nome;
    document.getElementById('nome-usuario').textContent = this.usuario.nome;

    this.navegarPara('dashboard');
  },

  navegarPara(secao) {
    this.secaoAtual = secao;
    document.getElementById('page-title').textContent = this.tituloSecao(secao);

    // Atualizar menu
    document.querySelectorAll('.menu-item').forEach(item => {
      item.classList.remove('active');
      if (item.dataset.section === secao) {
        item.classList.add('active');
      }
    });

    // Esconder todas as seções
    document.querySelectorAll('.content-section').forEach(s => s.classList.remove('active'));
    document.getElementById('section-' + secao).classList.add('active');

    // Carregar dados da seção
    if (secao === 'dashboard') this.carregarDashboard();
    if (secao === 'leads') this.carregarLeads();
    if (secao === 'conversas') this.carregarConversas();
    if (secao === 'vendas') this.carregarVendas();
    if (secao === 'configuracoes') this.carregarConfiguracoes();
  },

  tituloSecao(secao) {
    const titulos = {
      dashboard: 'Visão Geral',
      leads: 'Novos Contatos',
      conversas: 'Conversas',
      vendas: 'Vendas em Andamento',
      ia: 'Assistente IA',
      configuracoes: 'Configurações'
    };
    return titulos[secao] || secao;
  },

  // ===== DADOS =====
  async chamarAPI(caminho, metodo = 'GET', corpo = null, tokenOverride = null) {
    const url = 'http://localhost:8000' + caminho;
    const headers = {
      'Content-Type': 'application/json',
    };

    const token = tokenOverride || this.token;
    if (token) {
      headers['Authorization'] = 'Bearer ' + token;
    }

    const options = { method: metodo, headers };
    if (corpo) {
      options.body = JSON.stringify(corpo);
    }

    const resposta = await fetch(url, options);

    if (resposta.status === 401 || resposta.status === 403) {
      throw new Error('Não autorizado');
    }

    if (!resposta.ok) {
      const texto = await resposta.text();
      throw new Error(texto || 'Erro na requisição');
    }

    return await resposta.json();
  },

  async carregarDashboard() {
    try {
      // Carregar leads
      const leads = await this.chamarAPI('/companies/' + this.empresa.id + '/leads');
      this.leads = leads || [];

      // Carregar conversas
      const conversas = await this.chamarAPI('/companies/' + this.empresa.id + '/conversations');
      this.conversas = conversas || [];

      // Atualizar estatísticas
      document.getElementById('stat-leads-total').textContent = this.leads.length;
      document.getElementById('stat-conversas-total').textContent = this.conversas.length;

      // Atualizar badges
      document.getElementById('badge-leads').textContent = this.leads.length;
      document.getElementById('badge-conversas').textContent = this.conversas.length;

      // Atividade recente
      const activityList = document.getElementById('activity-list');
      activityList.innerHTML = '';

      if (this.leads.length === 0 && this.conversas.length === 0) {
        activityList.innerHTML = '<div class="activity-empty">Nenhuma atividade recente ainda.</div>';
        return;
      }

      // Mostrar últimos leads e conversas
      const atividades = [];
      this.leads.slice(0, 3).forEach(l => {
        atividades.push({
          texto: 'Novo contato: ' + l.name,
          tempo: l.created_at ? new Date(l.created_at).toLocaleDateString('pt-BR') : ''
        });
      });
      this.conversas.slice(0, 3).forEach(c => {
        atividades.push({
          texto: 'Nova conversa: ' + (c.channel || 'conversa'),
          tempo: c.created_at ? new Date(c.created_at).toLocaleDateString('pt-BR') : ''
        });
      });

      atividades.sort((a, b) => (b.tempo || '') - (a.tempo || ''));
      atividades.slice(0, 5).forEach(ativ => {
        const div = document.createElement('div');
        div.className = 'activity-item';
        div.innerHTML = '<div class="activity-texto">' + ativ.texto + '</div>' +
          '<div class="activity-tempo">' + ativ.tempo + '</div>';
        activityList.appendChild(div);
      });

    } catch (erro) {
      console.error('Erro ao carregar dashboard:', erro);
    }
  },

  async carregarLeads() {
    try {
      const leads = await this.chamarAPI('/companies/' + this.empresa.id + '/leads');
      this.leads = leads || [];
      this.renderizarTabelaLeads();
    } catch (erro) {
      console.error('Erro ao carregar leads:', erro);
      document.getElementById('tbody-leads').innerHTML =
        '<tr><td colspan="6" class="empty-state">Erro ao carregar contatos.</td></tr>';
    }
  },

  renderizarTabelaLeads() {
    const tbody = document.getElementById('tbody-leads');
    tbody.innerHTML = '';

    if (!this.leads || this.leads.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="empty-state">Nenhum contato cadastrado ainda.</td></tr>';
      return;
    }

    this.leads.forEach(lead => {
      const tr = document.createElement('tr');
      tr.innerHTML =
        '<td><strong>' + (lead.name || '') + '</strong></td>' +
        '<td>' + (lead.phone || '') + '</td>' +
        '<td>' + (lead.interest || '') + '</td>' +
        '<td><span class="status-pill">' + (lead.status || 'novo') + '</span></td>' +
        '<td>' + (lead.created_at ? new Date(lead.created_at).toLocaleDateString('pt-BR') : '') + '</td>' +
        '<td><button type="button" class="btn-primary" style="padding:6px 12px;font-size:0.85rem;" onclick="app.abrirConversaDoLead(' + lead.id + ')">Conversar</button></td>';
      tbody.appendChild(tr);
    });
  },

  async carregarConversas() {
    try {
      const conversas = await this.chamarAPI('/companies/' + this.empresa.id + '/conversations');
      this.conversas = conversas || [];
      this.renderizarListaConversas();
    } catch (erro) {
      console.error('Erro ao carregar conversas:', erro);
    }
  },

  renderizarListaConversas() {
    const lista = document.getElementById('lista-conversas');
    lista.innerHTML = '';

    if (!this.conversas || this.conversas.length === 0) {
      lista.innerHTML = '<div class="empty-state">Nenhuma conversa ainda.</div>';
      return;
    }

    this.conversas.forEach(conv => {
      const div = document.createElement('div');
      div.className = 'conv-item';
      div.onclick = () => this.abrirConversa(conv.id);
      div.innerHTML =
        '<div class="conv-nome">Conversa #' + conv.id + '</div>' +
        '<div class="conv-msg">Canal: ' + (conv.channel || '-') + ' · Status: ' + (conv.status || '-') + '</div>' +
        '<div class="conv-hora">' + (conv.created_at ? new Date(conv.created_at).toLocaleDateString('pt-BR') : '') + '</div>';
      lista.appendChild(div);
    });
  },

  filtrarConversas(texto) {
    // Implementar filtro simples se necessário
    this.renderizarListaConversas();
  },

  async carregarVendas() {
    try {
      const oportunidades = await this.chamarAPI('/opportunities');
      this.vendas = oportunidades || [];
      this.renderizarKanbanVendas();
    } catch (erro) {
      console.error('Erro ao carregar vendas:', erro);
    }
  },

  renderizarKanbanVendas() {
    const colunas = {
      novo: document.getElementById('kanban-novo'),
      conversa: document.getElementById('kanban-conversa'),
      proposta: document.getElementById('kanban-proposta'),
      fechado: document.getElementById('kanban-fechado')
    };

    Object.values(colunas).forEach(c => c.innerHTML = '');

    if (!this.vendas || this.vendas.length === 0) return;

    this.vendas.forEach(venda => {
      const card = document.createElement('div');
      card.className = 'kanban-card';
      card.innerHTML =
        '<h5>' + (venda.title || 'Venda sem título') + '</h5>' +
        '<p>' + (venda.description || '') + '</p>' +
        '<div class="card-valor">R$ ' + (venda.budget || '0') + '</div>';

      // Coluna baseada no status (simplificado)
      const status = (venda.status || 'novo').toLowerCase();
      if (status.includes('nova') || status.includes('novo')) {
        colunas.novo.appendChild(card);
      } else if (status.includes('conversa') || status.includes('andamento')) {
        colunas.conversa.appendChild(card);
      } else if (status.includes('proposta') || status.includes('enviado')) {
        colunas.proposta.appendChild(card);
      } else if (status.includes('fechado') || status.includes('conclu')) {
        colunas.fechado.appendChild(card);
      } else {
        colunas.novo.appendChild(card);
      }
    });
  },

  async carregarConfiguracoes() {
    // Carregar modelos
    this.carregarModelos();
  },

  // ===== LEADS =====
  abrirModalLead() {
    document.getElementById('form-novo-lead').reset();
    document.getElementById('modal-overlay').style.display = 'block';
    document.getElementById('modal-lead').style.display = 'block';
  },

  async salvarLead(e) {
    e.preventDefault();
    const nome = document.getElementById('lead-nome').value;
    const telefone = document.getElementById('lead-telefone').value;
    const origem = document.getElementById('lead-origem').value;
    const interesse = document.getElementById('lead-interesse').value;

    try {
      await this.chamarAPI('/leads', 'POST', {
        company_id: this.empresa.id,
        name: nome,
        phone: telefone,
        source: origem,
        interest: interesse,
        status: 'novo'
      });

      this.fecharModal('modal-lead');
      this.carregarLeads();
      this.carregarDashboard();
    } catch (erro) {
      alert('Erro ao salvar contato: ' + erro.message);
    }
  },

  abrirConversaDoLead(leadId) {
    this.navegarPara('conversas');
    // Criar conversa com este lead
    this.criarConversa(leadId);
  },

  async criarConversa(leadId) {
    try {
      await this.chamarAPI('/conversations', 'POST', {
        company_id: this.empresa.id,
        lead_id: leadId,
        channel: 'whatsapp',
        status: 'open'
      });
      this.carregarConversas();
    } catch (erro) {
      console.error('Erro ao criar conversa:', erro);
    }
  },

  // ===== VENDAS =====
  abrirModalVenda() {
    this.carregarContatosParaSelect();
    document.getElementById('form-nova-venda').reset();
    document.getElementById('modal-overlay').style.display = 'block';
    document.getElementById('modal-venda').style.display = 'block';
  },

  async carregarContatosParaSelect() {
    const select = document.getElementById('venda-contato');
    select.innerHTML = '<option value="">Escolha um contato cadastrado</option>';

    try {
      const leads = await this.chamarAPI('/companies/' + this.empresa.id + '/leads');
      (leads || []).forEach(l => {
        const opt = document.createElement('option');
        opt.value = l.id;
        opt.textContent = l.name + ' (' + l.phone + ')';
        select.appendChild(opt);
      });
    } catch (erro) {
      console.error('Erro ao carregar contatos:', erro);
    }
  },

  async salvarVenda(e) {
    e.preventDefault();
    const contato = document.getElementById('venda-contato').value;
    const titulo = document.getElementById('venda-titulo').value;
    const valor = document.getElementById('venda-valor').value;
    const descricao = document.getElementById('venda-descricao').value;

    try {
      await this.chamarAPI('/opportunities', 'POST', {
        company_id: this.empresa.id,
        source: 'manual',
        external_url: 'manual-' + Date.now(),
        title: titulo,
        description: descricao,
        budget: valor,
        deadline: '',
        requirements: '',
        status: 'novo',
        lead_id: contato ? parseInt(contato) : null,
        customer_id: null
      });

      this.fecharModal('modal-venda');
      this.carregarVendas();
      this.carregarDashboard();
    } catch (erro) {
      alert('Erro ao criar venda: ' + erro.message);
    }
  },

  // ===== MODELOS =====
  async carregarModelos() {
    try {
      const modelos = await this.chamarAPI('/companies/' + this.empresa.id + '/reply-templates');
      this.modelos = modelos || [];
      this.renderizarModelos();
    } catch (erro) {
      // Se não houver modelos, manter vazio
      this.modelos = [];
    }
  },

  renderizarModelos() {
    const lista = document.getElementById('lista-modelos');
    if (!lista) return;

    lista.innerHTML = '';

    if (!this.modelos || this.modelos.length === 0) {
      lista.innerHTML = '<div class="empty-state" style="padding:20px;text-align:center;">Nenhum modelo de mensagem ainda.</div>';
      return;
    }

    this.modelos.forEach(m => {
      const div = document.createElement('div');
      div.className = 'modelo-item';
      div.innerHTML =
        '<div>' +
        '<div class="modelo-nome">' + (m.name || 'Modelo') + '</div>' +
        '<div class="modelo-texto">' + (m.content || '') + '</div>' +
        '</div>';
      lista.appendChild(div);
    });
  },

  abrirModalModelo() {
    document.getElementById('form-novo-modelo').reset();
    document.getElementById('modal-overlay').style.display = 'block';
    document.getElementById('modal-modelo').style.display = 'block';
  },

  async salvarModelo(e) {
    e.preventDefault();
    const nome = document.getElementById('modelo-nome').value;
    const texto = document.getElementById('modelo-texto').value;

    try {
      await this.chamarAPI('/companies/' + this.empresa.id + '/reply-templates', 'POST', {
        name: nome,
        content: texto
      });

      this.fecharModal('modal-modelo');
      this.carregarModelos();
    } catch (erro) {
      alert('Erro ao salvar modelo: ' + erro.message);
    }
  },

  // ===== CONFIGURAÇÕES =====
  async salvarConfigEmpresa(e) {
    e.preventDefault();
    // Em produção, haveria um endpoint PUT para atualizar empresa
    alert('Configurações salvas (simulação).');
  },

  async salvarConfigIA() {
    const prompt = document.getElementById('cfg-prompt-ia').value;
    try {
      await this.chamarAPI('/companies/' + this.empresa.id + '/agent-config', 'PUT', {
        system_prompt: prompt,
        temperature: 0.7,
        max_tokens: 500,
        model: 'qwen3:8b'
      });
      alert('Configuração da IA salva!');
    } catch (erro) {
      alert('Erro ao salvar configuração da IA.');
    }
  },

  // ===== IA =====
  async enviarParaIA() {
    const input = document.getElementById('input-ia');
    const texto = input.value.trim();
    if (!texto) return;

    this.adicionarMensagemIA(texto, 'usuario');
    input.value = '';

    try {
      const resposta = await this.chamarAPI('/conversations/1/agent-reply', 'POST', {
        content: texto
      });

      this.adicionarMensagemIA(resposta.reply || 'Desculpe, não consegui processar.', 'bot');
    } catch (erro) {
      this.adicionarMensagemIA('Assistente indisponível no momento. Tente novamente mais tarde.', 'bot');
    }
  },

  adicionarMensagemIA(texto, tipo) {
    const container = document.getElementById('ia-messages');
    const div = document.createElement('div');
    div.className = 'ia-message ia-' + tipo;
    div.textContent = texto;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
  },

  // ===== UTILITÁRIOS =====
  fecharModal(id) {
    document.getElementById(id).style.display = 'none';
    document.getElementById('modal-overlay').style.display = 'none';
  },

  mostrarErro(id, texto) {
    const el = document.getElementById(id);
    if (el) {
      el.textContent = texto;
      el.style.display = 'block';
    }
  },

  async abrirConversa(convId) {
    // Implementar abertura de conversa específica
    console.log('Abrir conversa:', convId);
  }

};

// Iniciar quando o DOM carregar
document.addEventListener('DOMContentLoaded', () => {
  app.init();
});
