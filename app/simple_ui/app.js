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
  conversaAtivaId: null,

  // ===== INICIALIZAÇÃO =====
  async init() {
    this.vincularEventos();
    this.carregarTemaSalvo();
    this.verificarLoginSalvo();
    this.carregarModelos();
  },

  vincularEventos() {
    // Sair
    const btnSair = document.getElementById('btn-sair');
    if (btnSair) {
      btnSair.addEventListener('click', () => this.sair());
    }

    // Alternar tema (cabeçalho)
    const btnTemaHeader = document.getElementById('btn-tema-header');
    if (btnTemaHeader) {
      btnTemaHeader.addEventListener('click', () => this.alternarTema());
    }

    // Menu hamburguer (mobile)
    const btnMenu = document.getElementById('btn-menu');
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebar-overlay');

    if (btnMenu) {
      btnMenu.addEventListener('click', () => {
        sidebar.classList.toggle('open');
        overlay.classList.toggle('open');
      });
    }

    if (overlay) {
      overlay.addEventListener('click', () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('open');
      });
    }

    // Menu lateral
    document.querySelectorAll('.menu-item').forEach(item => {
      item.addEventListener('click', () => {
        const secao = item.dataset.section;
        this.navegarPara(secao);
        sidebar.classList.remove('open');
        overlay.classList.remove('open');
      });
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

    // IA - formulário de envio
    const formIA = document.getElementById('form-ia');
    if (formIA) {
      formIA.addEventListener('submit', (e) => this.enviarParaIA(e));
    }

    // IA - Enter no input
    const inputIA = document.getElementById('input-ia');
    if (inputIA) {
      inputIA.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          this.enviarParaIA(e);
        }
      });
    }

    // Conversa ativa - formulário de envio
    const formConversa = document.getElementById('form-conversa');
    if (formConversa) {
      formConversa.addEventListener('submit', (e) => this.enviarMensagemConversa(e));
    }

    // Conversa ativa - Enter no input
    const inputConversa = document.getElementById('input-conversa');
    if (inputConversa) {
      inputConversa.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          this.enviarMensagemConversa(e);
        }
      });
    }
  },

  // ===== TEMA =====
  alternarTema() {
    const body = document.body;
    const btnTema = document.getElementById('btn-tema-header');
    const isDark = body.classList.contains('theme-dark');

    if (isDark) {
      body.classList.remove('theme-dark');
      body.classList.add('theme-light');
      btnTema.textContent = '🌙';
      localStorage.setItem('ba_tema', 'light');
    } else {
      body.classList.remove('theme-light');
      body.classList.add('theme-dark');
      btnTema.textContent = '☀️';
      localStorage.setItem('ba_tema', 'dark');
    }
  },

  carregarTemaSalvo() {
    const temaSalvo = localStorage.getItem('ba_tema');
    const body = document.body;
    const btnTema = document.getElementById('btn-tema-header');

    if (temaSalvo === 'dark') {
      body.classList.remove('theme-light');
      body.classList.add('theme-dark');
      btnTema.textContent = '☀️';
    } else {
      body.classList.remove('theme-dark');
      body.classList.add('theme-light');
      btnTema.textContent = '🌙';
    }
  },

  // ===== AUTENTICAÇÃO =====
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
      window.location.href = '/simple/login.html';
    }
  },

  salvarLogin() {
    localStorage.setItem('ba_token', this.token);
    localStorage.setItem('ba_usuario', JSON.stringify(this.usuario));
    localStorage.setItem('ba_empresa', JSON.stringify(this.empresa));
  },

  sair() {
    this.token = null;
    this.usuario = null;
    this.empresa = null;
    localStorage.removeItem('ba_token');
    localStorage.removeItem('ba_usuario');
    localStorage.removeItem('ba_empresa');
    localStorage.removeItem('ba_tema');
    window.location.href = '/simple/login.html';
  },

  // ===== NAVEGAÇÃO =====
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

    document.querySelectorAll('.menu-item').forEach(item => {
      item.classList.remove('active');
      if (item.dataset.section === secao) {
        item.classList.add('active');
      }
    });

    document.querySelectorAll('.content-section').forEach(s => s.classList.remove('active'));
    document.getElementById('section-' + secao).classList.add('active');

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
      const leads = await this.chamarAPI('/companies/' + this.empresa.id + '/leads');
      this.leads = leads || [];

      const conversas = await this.chamarAPI('/companies/' + this.empresa.id + '/conversations');
      this.conversas = conversas || [];

      document.getElementById('stat-leads-total').textContent = this.leads.length;
      document.getElementById('stat-conversas-total').textContent = this.conversas.length;

      document.getElementById('badge-leads').textContent = this.leads.length;
      document.getElementById('badge-conversas').textContent = this.conversas.length;

      const activityList = document.getElementById('activity-list');
      activityList.innerHTML = '';

      if (this.leads.length === 0 && this.conversas.length === 0) {
        activityList.innerHTML = '<div class="activity-empty">Nenhuma atividade recente ainda.</div>';
        return;
      }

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
    this.criarConversa(leadId);
    // Após criar, recarrega conversas e abre a última criada
    setTimeout(() => {
      this.carregarConversas();
      if (this.conversas && this.conversas.length > 0) {
        const ultimaConversa = this.conversas[this.conversas.length - 1];
        this.abrirConversa(ultimaConversa.id);
      }
    }, 500);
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
    alert('Configurações salvas (simulação).');
  },

  async salvarConfigIA() {
    const prompt = document.getElementById('cfg-prompt-ia').value;
    try {
      await this.chamarAPI('/companies/' + this.empresa.id + '/agent-config', 'PUT', {
        system_prompt: prompt,
        temperature: 0.7,
        max_tokens: 500,
        model: 'qwen3.5-9b'
      });
      alert('Configuração da IA salva!');
    } catch (erro) {
      alert('Erro ao salvar configuração da IA.');
    }
  },

  // ===== IA =====
  async enviarParaIA(evento) {
    if (evento) {
      evento.preventDefault();
    }
    const input = document.getElementById('input-ia');
    const texto = input.value.trim();
    if (!texto) return;

    this.adicionarMensagemIA(texto, 'usuario');
    input.value = '';

    try {
      // Obter ou criar conversa ativa para a empresa
      let convId = this.conversaAtivaId;
      if (!convId) {
        // Criar nova conversa para a empresa
        const novaConversa = await this.chamarAPI('/conversations', 'POST', {
          company_id: this.empresa.id,
          channel: 'whatsapp',
          status: 'open'
        });
        convId = novaConversa.id;
        this.conversaAtivaId = convId;
      }

      const resposta = await this.chamarAPI(`/conversations/${convId}/agent-reply`, 'POST', {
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

  async abrirConversa(convId) {
    try {
      const messages = await this.chamarAPI(`/conversations/${convId}/messages`);
      this.conversaAtivaId = convId;
      this.carregarConversas();
      this.renderizarConversa(convId, messages);
      // Mostrar o chat ativo na seção de conversas
      const chatCol = document.getElementById('conversa-chat-col');
      const chatEmpty = document.querySelector('.chat-empty');
      const chatActive = document.getElementById('conv-active-chat');
      const convNome = document.getElementById('conv-active-nome');
      if (chatCol && chatEmpty && chatActive && convNome) {
        chatEmpty.style.display = 'none';
        chatActive.style.display = 'flex';
        convNome.textContent = 'Conversa #' + convId;
      }
    } catch (erro) {
      console.error('Erro ao abrir conversa:', erro);
    }
  },

  async enviarMensagemConversa(e) {
    e.preventDefault();
    if (!this.conversaAtivaId) return;
    const input = document.getElementById('input-conversa');
    const texto = input.value.trim();
    if (!texto) return;

    try {
      // Adicionar mensagem do usuário localmente
      const container = document.getElementById('conv-messages');
      const div = document.createElement('div');
      div.className = 'ia-message ia-usuario';
      div.textContent = texto;
      container.appendChild(div);
      container.scrollTop = container.scrollHeight;
      input.value = '';

      // Chamar a IA para responder
      const resposta = await this.chamarAPI(`/conversations/${this.conversaAtivaId}/agent-reply`, 'POST', {
        content: texto
      });

      const divBot = document.createElement('div');
      divBot.className = 'ia-message ia-bot';
      divBot.textContent = resposta.reply || 'Desculpe, não consegui processar.';
      container.appendChild(divBot);
      container.scrollTop = container.scrollHeight;
    } catch (erro) {
      console.error('Erro ao enviar mensagem:', erro);
      const container = document.getElementById('conv-messages');
      const divBot = document.createElement('div');
      divBot.className = 'ia-message ia-bot';
      divBot.textContent = 'Assistente indisponível no momento. Tente novamente mais tarde.';
      container.appendChild(divBot);
      container.scrollTop = container.scrollHeight;
    }
  },

  renderizarConversa(convId, messages) {
    const container = document.getElementById('ia-messages');
    container.innerHTML = '';

    if (!messages || messages.length === 0) {
      container.innerHTML = '<div class="ia-message ia-bot">Nenhuma mensagem nesta conversa ainda.</div>';
      return;
    }

    messages.forEach(msg => {
      const tipo = msg.sender_type === 'agent' ? 'bot' : 'usuario';
      this.adicionarMensagemIA(msg.content, tipo);
    });
  },

};

// Iniciar quando o DOM carregar
document.addEventListener('DOMContentLoaded', () => {
  app.init();
});
