/* ===== Business Automation - Auth (Login/Cadastro) ===== */

const API_BASE = 'http://localhost:8000';

const auth = {
  init() {
    this.vincularEventos();
  },

  vincularEventos() {
    const formLogin = document.getElementById('login-form');
    if (formLogin) {
      formLogin.addEventListener('submit', (e) => this.fazerLogin(e));
    }

    const formReg = document.getElementById('register-form');
    if (formReg) {
      formReg.addEventListener('submit', (e) => this.fazerCadastro(e));
    }

    const btnReg = document.getElementById('show-register');
    if (btnReg) {
      btnReg.addEventListener('click', (e) => {
        e.preventDefault();
        window.location.href = '/simple/register.html';
      });
    }

    const btnLogin = document.getElementById('go-login');
    if (btnLogin) {
      btnLogin.addEventListener('click', (e) => {
        e.preventDefault();
        window.location.href = '/simple/login.html';
      });
    }

    const btnVoltar = document.getElementById('back-to-login');
    if (btnVoltar) {
      btnVoltar.addEventListener('click', (e) => {
        e.preventDefault();
        window.location.href = '/simple/login.html';
      });
    }
  },

  async fazerLogin(e) {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const senha = document.getElementById('password').value;

    this.mostrarErro('error-msg', 'Entrando...');

    // Login simulado para desenvolvimento
    // Em produção, isso seria um endpoint de login real na API
    if (email === 'admin@exemplo.com' && senha === 'admin123') {
      this.salvarSessao(
        'admin-token-teste-123',
        { nome: 'Administrador', role: 'admin' },
        { id: 1, nome: 'Client 0', nicho: 'geral' }
      );
      return;
    }

    if (email === 'operador@exemplo.com' && senha === 'operador123') {
      this.salvarSessao(
        'operator-token-teste-123',
        { nome: 'Operador', role: 'operator' },
        { id: 1, nome: 'Client 0', nicho: 'geral' }
      );
      return;
    }

    if (email === 'operador@euzebio.com' && senha === 'euzebio123') {
      this.salvarSessao(
        'operator-euzebio-123',
        { nome: 'Operador', role: 'operator' },
        { id: 3, nome: 'Euzébio Lima Churrasqueiro', nicho: 'buffet' }
      );
      return;
    }

    this.mostrarErro('error-msg', 'E-mail ou senha inválidos.');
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
      const resposta = await fetch(API_BASE + '/companies', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer admin-token-teste-123'
        },
        body: JSON.stringify({
          name: nome,
          slug: nome.toLowerCase().replace(/\s+/g, '-')
        })
      });

      if (!resposta.ok) {
        throw new Error('Erro ao criar empresa');
      }

      const data = await resposta.json();

      this.salvarSessao(
        'operator-token-teste-123',
        { nome: nome.split(' ')[0], role: 'operator' },
        { id: data.id, nome: nome, nicho: nicho, email: email, telefone: telefone }
      );
    } catch (erro) {
      console.error(erro);
      this.mostrarErro('reg-error-msg', 'Erro ao criar empresa. Tente novamente.');
    }
  },

  salvarSessao(token, usuario, empresa) {
    localStorage.setItem('ba_token', token);
    localStorage.setItem('ba_usuario', JSON.stringify(usuario));
    localStorage.setItem('ba_empresa', JSON.stringify(empresa));
    window.location.href = '/simple/';
  },

  mostrarErro(id, texto) {
    const el = document.getElementById(id);
    if (el) {
      el.textContent = texto;
      el.style.display = 'block';
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  auth.init();
});
