# GUIA — Acessar o Projeto pelo Celular via Tailscale

Este guia mostra como acessar a API e a interface do Business Automation no seu celular, usando o Tailscale para criar uma rede privada segura (sem expor nada na internet pública).

---

## O que é o Tailscale?

O Tailscale cria uma rede privada virtual (VPN) entre seus dispositivos. Seu PC e seu celular ficam na mesma rede privada, como se estivessem no mesmo Wi-Fi, mesmo estando em lugares diferentes. Nada fica exposto na internet pública.

---

## Passo a passo

### 1. Instalar o Tailscale no PC (servidor)

No terminal do seu PC (onde o projeto está rodando):

```bash
curl -fsSL https://tailscale.com/install.sh | sh
```

Depois:

```bash
sudo tailscale up
```

Irá abrir um link no navegador para você fazer login (use sua conta Google, Microsoft, Apple ou GitHub).

Após o login, o Tailscale vai mostrar um IP parecido com este:
```
100.x.y.z
```

Anote esse IP — é o IP da sua máquina na rede privada do Tailscale.

### 2. Instalar o Tailscale no celular

- **Android**: Baixe o Tailscale na Google Play Store
- **iPhone**: Baixe o Tailscale na App Store

Abra o app, faça login com a **mesma conta** que usou no PC.

O Tailscale vai pedir permissão para configurar uma VPN local. Aceite.

### 3. Verificar que os dispositivos se enxergam

No PC, rode:

```bash
tailscale status
```

Você deve ver seu celular listado com um IP tailscale (ex: 100.a.b.c).

No celular, o app do Tailscale deve mostrar o PC como um dispositivo na rede.

### 4. Acessar a API pelo celular

No navegador do celular, acesse:

```
http://<IP-TAILSCALE-DO-PC>:8000/
```

Exemplo:
```
http://100.64.0.1:8000/
```

Para a interface simplificada:
```
http://<IP-TAILSCALE-DO-PC>:8000/simple/
```

Para a documentação interativa:
```
http://<IP-TAILSCALE-DO-PC>:8000/docs
```

---

## O que você vai ver no celular

| URL | O que é |
|-----|---------|
| `http://<IP>:8000/` | Status da API (está no ar?) |
| `http://<IP>:8000/health` | Saúde da API |
| `http://<IP>:8000/docs` | Documentação interativa (Swagger) — teste todos os endpoints |
| `http://<IP>:8000/simple/` | **Interface simplificada** — login, dashboard, leads, conversas, vendas, IA, configurações |

---

## Testando com o buffet Euzébio Lima Churrasqueiro

No celular, acesse `http://<IP-TAILSCALE>:8000/simple/` e faça login:

| Usuário | Senha | O que pode fazer |
|---------|-------|------------------|
| `admin@exemplo.com` | `admin123` | Criar empresas, acessar todas as empresas |
| `operador@exemplo.com` | `operador123` | Operador da Client 0 (company 1) |
| `operator-euzebio-123` | *(senha do token)* | Operador do Euzébio Lima Churrasqueiro (company 3) |

> O token `operator-euzebio-123` é usado via header `Authorization: Bearer`. Na interface simples, use o login com email/senha que está configurado na tela de login.

---

## Solução de problemas

| Problema | Solução |
|----------|---------|
| Não consegue acessar `http://<IP>:8000/simple/` | Verifique se o Tailscale está conectado em ambos os dispositivos (`tailscale status` no PC, app aberto no celular) |
| Página não carrega | Verifique se a API está rodando no PC: `curl http://localhost:8000/health` |
| Celular não enxerga o PC | Certifique-se de que ambos estão logados na mesma conta Tailscale |
| Tailscale não conecta | Pode ser necessário abrir a porta 41641 (UDP) no roteador, ou usar o modo "derivado" do Tailscale |

---

## Próximos passos

1. Teste a interface simples no celular
2. Cadastre o buffet Euzébio Lima Churrasqueiro (já está configurado no banco)
3. Mostre para o tio da companheira no celular dele
4. Quando estiver confiante, prossiga para a etapa de vendas e cobrança

---

**Importante:** O Tailscale é apenas para acesso privado. Para expor a API na internet pública (para o cliente acessar de qualquer lugar), você precisará de um domínio, SSL e configurações de segurança adicionais — isso vem na etapa final, não agora.
