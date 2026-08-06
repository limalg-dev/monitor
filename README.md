# 📊 Monitor Pro - Dashboard de Monitoramento de Sistemas

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

Dashboard profissional e moderno para monitoramento de sistemas em tempo real, construído com **Streamlit** e **Plotly**. Apresenta autenticação segura, métricas detalhadas e gráficos interativos.

---

## ✨ Funcionalidades

### 🔐 Autenticação e Segurança
- Tela de login com usuário e senha
- Credenciais gerenciadas via `st.secrets` (não hardcoded)
- Gerenciamento de sessão com `st.session_state`
- Botão de logout na sidebar

### 📈 Métricas em Tempo Real

| Categoria | Métricas Monitoradas |
|-----------|---------------------|
| **⚙️ CPU** | Uso percentual, frequência atual, núcleos lógicos e físicos |
| **💾 RAM** | Total, usado, disponível, percentual de uso |
| **🗄️ Disco** | Uso da partição principal, bytes lidos/escritos desde o boot |
| **🌐 Rede** | IP local, bytes enviados e recebidos (acumulado) |
| **🔥 Processos** | Top 5 por CPU e Top 5 por memória |
| **🖥️ Sistema** | Hostname, SO (nome e versão), tempo de atividade (uptime) |

### 🎨 Interface Moderna
- **Cards de Métricas**: 4 cards lado a lado com ícones, valores em destaque e legendas
- **Gráficos Interativos (Plotly)**:
  - 📊 **Velocímetro (Gauge)**: CPU e RAM com cores gradientes (verde/amarelo/vermelho)
  - 🍩 **Rosca (Donut)**: Proporção de uso do disco
  - 📈 **Linha Temporal**: Evolução das últimas 20 medições de CPU e RAM
- **CSS Customizado**: Cards com sombras, bordas arredondadas e design responsivo
- **Sidebar Informativa**: Dados do sistema, controle de atualização e logout

### ⚙️ Configurações
- Frequência de atualização configurável (2s, 5s, 10s)
- Layout responsivo que se adapta a diferentes tamanhos de tela
- Histórico deslizante dos últimos 20 pontos de dados

---

## 📁 Estrutura do Projeto

```
monitor-pro/
├── .streamlit/
│   └── secrets.toml          # Credenciais de autenticação (NÃO commitar!)
├── app.py                    # Código principal do dashboard
├── requirements.txt          # Dependências do projeto
├── README.md                 # Este arquivo
└── .gitignore                # Arquivos ignorados pelo Git
```

---

## 🚀 Instalação e Uso

### Pré-requisitos
- Python 3.9 ou superior
- pip (gerenciador de pacotes Python)

### 1. Clone o Repositório
```bash
git clone <url-do-repositorio>
cd monitor-pro
```

### 2. Instale as Dependências
```bash
pip install -r requirements.txt
```

### 3. Configure as Credenciais

Edite o arquivo `.streamlit/secrets.toml` com suas credenciais:

```toml
[auth]
username = "admin"
password = "sua_senha_segura"
```

> ⚠️ **Importante**: Nunca commit o arquivo `secrets.toml` em repositórios públicos!

### 4. Execute o Dashboard
```bash
streamlit run app.py
```

O dashboard será aberto automaticamente no seu navegador em `http://localhost:8501`.

---

## ☁️ Deploy no Streamlit Community Cloud

1. Faça upload do seu código para um repositório GitHub **público**
2. Acesse [share.streamlit.io](https://share.streamlit.io)
3. Conecte seu repositório e selecione o branch principal
4. Defina o caminho do arquivo como `app.py`
5. **Configure os Segredos**:
   - Na plataforma do Streamlit, vá em "Settings" → "Secrets"
   - Adicione o seguinte conteúdo:
   ```toml
   [auth]
   username = "admin"
   password = "sua_senha_segura"
   ```
6. Clique em "Deploy"

🎉 Seu dashboard estará online e acessível publicamente!

---

## 📦 Dependências

| Pacote | Versão | Descrição |
|--------|--------|-----------|
| `streamlit` | Latest | Framework para aplicações web de dados |
| `psutil` | Latest | Monitoramento de processos e sistema |
| `plotly` | Latest | Biblioteca de gráficos interativos |
| `pandas` | Latest | Manipulação e análise de dados |

Todas as dependências estão listadas no arquivo [`requirements.txt`](requirements.txt).

---

## 🎯 Como Usar

1. **Login**: Insira seu usuário e senha configurados no `secrets.toml`
2. **Dashboard Principal**: Visualize as métricas em tempo real
3. **Sidebar**:
   - Veja informações do sistema (hostname, SO, uptime)
   - Altere a frequência de atualização (2s, 5s, 10s)
   - Faça logout quando terminar
4. **Gráficos**:
   - Passe o mouse para ver detalhes
   - Use o zoom e pan para explorar os dados
   - O gráfico de linhas mostra a tendência temporal

---

## 🖼️ Preview

```
┌─────────────────────────────────────────────────────────────┐
│                    📊 Monitor Pro                           │
│         Dashboard de Monitoramento em Tempo Real            │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │  ⚙️     │  │  💾     │  │  🗄️     │  │  🌐     │        │
│  │  CPU    │  │  RAM    │  │  DISCO  │  │  REDE   │        │
│  │  45.2%  │  │  62.8%  │  │  78.1%  │  │192.168.1│        │
│  │  8 núcleos│ │4GB/8GB  │  │200GB/256│  │ ↑↓ GB   │        │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘        │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ Gauge CPU   │ │ Gauge RAM   │ │ Donut Disco │           │
│  │   [====|]   │ │   [======|] │ │   (|||| )   │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
├─────────────────────────────────────────────────────────────┤
│              📈 Tendência (Últimos 20 pontos)               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │   ╱╲    ╱╲╱╲                                          │   │
│  │  ╱  ╲╱╲╱     ╲╱╲                                      │   │
│  └─────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│  🔥 Top 5 CPU              💾 Top 5 Memória                │
│  #  PID  Processo  CPU%    #  PID  Processo  Mem%          │
│  1  1234  chrome    12.5    1  5678  java      8.2         │
│  ...                        ...                            │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔒 Segurança

- As credenciais são armazenadas em `st.secrets`, nunca no código fonte
- O arquivo `.streamlit/secrets.toml` está listado no `.gitignore`
- Para produção, use variáveis de ambiente ou o gerenciador de segredos da plataforma de deploy
- Recomenda-se usar senhas fortes e trocá-las periodicamente

---

## 🛠️ Personalização

### Alterar Cores dos Cards
Edite a seção `CUSTOM_CSS` no início do arquivo `app.py`:

```python
CUSTOM_CSS = """
<style>
.metric-card {
    background-color: #ffffff;  /* Mude a cor de fundo */
    border-radius: 15px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}
</style>
"""
```

### Adicionar Novas Métricas
Crie uma nova função coletora seguindo o padrão das existentes:

```python
def get_nova_metrica():
    try:
        # Sua lógica aqui
        return {"dado": valor}
    except Exception:
        return {"dado": 0}
```

### Alterar Limiares de Cores
No arquivo `app.py`, modifique as funções `create_gauge_chart` e `create_donut_chart` para ajustar os thresholds de cor.

---

## 🐛 Solução de Problemas

| Problema | Solução |
|----------|---------|
| Erro de autenticação | Verifique se `secrets.toml` está correto |
| Gráficos não carregam | Instale plotly: `pip install plotly` |
| Dados de disco indisponíveis | Execute como administrador/root |
| Dashboard lento | Aumente o intervalo de atualização na sidebar |
| Erro no deploy | Configure os segredos na plataforma do Streamlit |

---

## 📝 Licença

Este projeto está licenciado sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Siga os passos abaixo:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 👨‍💻 Autor

Desenvolvido como parte de um projeto de dashboard de monitoramento com Streamlit.

---

## 📞 Suporte

Para dúvidas ou problemas, abra uma issue neste repositório ou entre em contato com o mantenedor.

---

<div align="center">

**Feito com ❤️ usando Python e Streamlit**

[⬆️ Voltar ao topo](#-monitor-pro---dashboard-de-monitoramento-de-sistemas)

</div>
