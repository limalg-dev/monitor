"""
📊 Monitor Pro - Dashboard de Monitoramento de Sistemas
Dashboard completo com autenticação, métricas em tempo real e gráficos interativos.
"""

import streamlit as st
import psutil
import socket
import platform
import time
from datetime import datetime
from collections import deque
import plotly.graph_objects as go

# =============================================================================
# CONFIGURAÇÃO INICIAL DA PÁGINA
# =============================================================================
st.set_page_config(
    page_title="📊 Monitor Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CSS CUSTOMIZADO PARA UI MODERNA
# =============================================================================
CUSTOM_CSS = """
<style>
/* Estilo geral */
.stApp {
    background-color: #f0f2f6;
}

/* Forçar cor do texto principal para escura */
.stApp, .stMarkdown, .stDataFrame, .stTable {
    color: #2c3e50 !important;
}

/* Títulos e cabeçalhos */
h1, h2, h3, h4, h5, h6 {
    color: #1f77b4 !important;
}

/* Cards de métricas */
.metric-card {
    background-color: #ffffff;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    text-align: center;
    margin-bottom: 10px;
    border: 1px solid #e0e0e0;
}

.metric-value {
    font-size: 2.5rem;
    font-weight: bold;
    color: #2c3e50;
    margin: 10px 0;
}

.metric-label {
    font-size: 1rem;
    color: #34495e;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 600;
}

.metric-icon {
    font-size: 2rem;
    margin-bottom: 5px;
}

/* Sidebar styling */
.sidebar-info {
    background-color: #ffffff;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 15px;
    border: 1px solid #e0e0e0;
}

.sidebar-info p, .sidebar-info strong {
    margin: 5px 0;
    font-size: 0.9rem;
    color: #2c3e50 !important;
}

/* Tabelas */
.dataframe {
    color: #2c3e50 !important;
}

.dataframe tbody tr {
    color: #2c3e50 !important;
}

/* Botões */
.stButton > button {
    width: 100%;
    border-radius: 10px;
    font-weight: bold;
    color: #ffffff;
    background-color: #1f77b4;
    border: none;
}

.stButton > button:hover {
    background-color: #155a8a;
    color: #ffffff !important;
}

/* Inputs de texto */
.stTextInput > div > input {
    color: #2c3e50 !important;
}

.stTextInput > div > input::placeholder {
    color: #95a5a6 !important;
}

/* Selectbox */
.stSelectbox > div > div {
    color: #2c3e50 !important;
}

/* Alertas e mensagens */
.stAlert {
    color: #2c3e50 !important;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# =============================================================================
# FUNÇÕES DE AUTENTICAÇÃO
# =============================================================================
def check_credentials(username, password):
    """Verifica as credenciais do usuário contra os segredos."""
    try:
        return (
            username == st.secrets["auth"]["username"] and
            password == st.secrets["auth"]["password"]
        )
    except Exception:
        return False

def login():
    """Exibe a tela de login."""
    st.markdown("""
    <div style="text-align: center; padding: 50px;">
        <h1 style="color: #1f77b4;">🔐 Monitor Pro - Login</h1>
        <p>Faça login para acessar o dashboard de monitoramento</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("👤 Usuário", placeholder="Digite seu usuário")
            password = st.text_input("🔑 Senha", type="password", placeholder="Digite sua senha")
            submit = st.form_submit_button("Entrar", use_container_width=True)
            
            if submit:
                if check_credentials(username, password):
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = username
                    st.rerun()
                else:
                    st.error("❌ Usuário ou senha incorretos!")

def logout():
    """Realiza o logout do usuário."""
    st.session_state["authenticated"] = False
    st.session_state["username"] = None
    st.session_state.pop("machines", None)
    st.session_state.pop("selected_machine", None)
    st.rerun()

# =============================================================================
# GERENCIAMENTO DE MÁQUINAS (CRUD)
# =============================================================================
def init_machines():
    """Inicializa a lista de máquinas no session_state se não existir."""
    if "machines" not in st.session_state:
        # Tenta carregar dos secrets se existir
        try:
            machines_from_secrets = st.secrets.get("machines", [])
            if machines_from_secrets:
                st.session_state.machines = machines_from_secrets
            else:
                st.session_state.machines = []
        except Exception:
            st.session_state.machines = []
    
    if "selected_machine" not in st.session_state:
        st.session_state.selected_machine = None

def add_machine(name, ip_address, description=""):
    """Adiciona uma nova máquina à lista."""
    machine = {
        "id": len(st.session_state.machines) + 1,
        "name": name,
        "ip_address": ip_address,
        "description": description,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    st.session_state.machines.append(machine)
    return True

def remove_machine(machine_id):
    """Remove uma máquina da lista pelo ID."""
    st.session_state.machines = [m for m in st.session_state.machines if m["id"] != machine_id]
    if st.session_state.selected_machine and st.session_state.selected_machine.get("id") == machine_id:
        st.session_state.selected_machine = None
    return True

def update_machine(machine_id, name=None, ip_address=None, description=None):
    """Atualiza os dados de uma máquina existente."""
    for i, machine in enumerate(st.session_state.machines):
        if machine["id"] == machine_id:
            if name:
                st.session_state.machines[i]["name"] = name
            if ip_address:
                st.session_state.machines[i]["ip_address"] = ip_address
            if description is not None:
                st.session_state.machines[i]["description"] = description
            st.session_state.machines[i]["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return True
    return False

def get_machine_by_id(machine_id):
    """Retorna uma máquina específica pelo ID."""
    for machine in st.session_state.machines:
        if machine["id"] == machine_id:
            return machine
    return None

# =============================================================================
# FUNÇÕES COLETORAS DE DADOS
# =============================================================================
def get_cpu_data():
    """Coleta dados da CPU."""
    try:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        cpu_freq = psutil.cpu_freq()
        cpu_count_logical = psutil.cpu_count(logical=True)
        cpu_count_physical = psutil.cpu_count(logical=False)
        
        return {
            "percent": cpu_percent,
            "freq_current": cpu_freq.current if cpu_freq else 0,
            "freq_max": cpu_freq.max if cpu_freq else 0,
            "cores_logical": cpu_count_logical,
            "cores_physical": cpu_count_physical
        }
    except Exception:
        return {"percent": 0, "freq_current": 0, "freq_max": 0, "cores_logical": 0, "cores_physical": 0}

def get_memory_data():
    """Coleta dados da memória RAM."""
    try:
        mem = psutil.virtual_memory()
        return {
            "total": mem.total,
            "used": mem.used,
            "percent": mem.percent,
            "available": mem.available
        }
    except Exception:
        return {"total": 0, "used": 0, "percent": 0, "available": 0}

def get_disk_data():
    """Coleta dados do disco."""
    try:
        # Detecta o sistema operacional para escolher a partição correta
        if platform.system() == "Windows":
            partition = "C:\\"
        else:
            partition = "/"
        
        disk = psutil.disk_usage(partition)
        disk_io = psutil.disk_io_counters()
        
        return {
            "total": disk.total,
            "used": disk.used,
            "percent": disk.percent,
            "free": disk.free,
            "bytes_read": disk_io.read_bytes if disk_io else 0,
            "bytes_written": disk_io.write_bytes if disk_io else 0
        }
    except Exception:
        return {"total": 0, "used": 0, "percent": 0, "free": 0, "bytes_read": 0, "bytes_written": 0}

def get_network_data():
    """Coleta dados de rede."""
    try:
        net_io = psutil.net_io_counters()
        
        # Tenta obter o IP local
        hostname = socket.gethostname()
        try:
            ip_address = socket.gethostbyname(hostname)
        except Exception:
            ip_address = "N/A"
        
        return {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "ip_address": ip_address
        }
    except Exception:
        return {"bytes_sent": 0, "bytes_recv": 0, "ip_address": "N/A"}

def get_process_data():
    """Coleta dados dos processos (Top 5 por CPU e Memória)."""
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Ordena por uso de CPU
        top_cpu = sorted(processes, key=lambda x: x['cpu_percent'] or 0, reverse=True)[:5]
        
        # Ordena por uso de memória
        top_memory = sorted(processes, key=lambda x: x['memory_percent'] or 0, reverse=True)[:5]
        
        return {"top_cpu": top_cpu, "top_memory": top_memory}
    except Exception:
        return {"top_cpu": [], "top_memory": []}

def get_system_data():
    """Coleta dados do sistema."""
    try:
        boot_time = psutil.boot_time()
        boot_datetime = datetime.fromtimestamp(boot_time)
        uptime = datetime.now() - boot_datetime
        
        return {
            "hostname": socket.gethostname(),
            "os_name": platform.system(),
            "os_version": platform.version(),
            "boot_time": boot_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            "uptime": str(uptime).split('.')[0]  # Remove microssegundos
        }
    except Exception:
        return {"hostname": "N/A", "os_name": "N/A", "os_version": "N/A", "boot_time": "N/A", "uptime": "N/A"}

# =============================================================================
# FUNÇÕES DE VISUALIZAÇÃO (GRÁFICOS PLOTLY)
# =============================================================================
def create_gauge_chart(value, title, min_val=0, max_val=100):
    """Cria um gráfico de velocímetro (gauge) para CPU/RAM."""
    # Define cores baseadas no valor
    if value < 50:
        color = "#2ecc71"  # Verde
    elif value < 75:
        color = "#f39c12"  # Amarelo
    else:
        color = "#e74c3c"  # Vermelho
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 16}},
        number={'font': {'size': 30, 'color': color}},
        gauge={
            'axis': {'range': [min_val, max_val], 'tickwidth': 1},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [min_val, 50], 'color': '#e8f8f0'},
                {'range': [50, 75], 'color': '#fef9e7'},
                {'range': [75, max_val], 'color': '#fdedec'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=250, margin={'l': 20, 'r': 20, 't': 40, 'b': 20})
    return fig

def create_donut_chart(used_percent, title):
    """Cria um gráfico de rosca (donut) para uso de disco."""
    free_percent = 100 - used_percent
    
    # Define cores
    if used_percent < 50:
        used_color = "#2ecc71"
    elif used_percent < 75:
        used_color = "#f39c12"
    else:
        used_color = "#e74c3c"
    
    fig = go.Figure(data=[go.Pie(
        labels=['Usado', 'Livre'],
        values=[used_percent, free_percent],
        hole=0.6,
        marker_colors=[used_color, '#3498db'],
        textinfo='label+percent',
        textposition='outside'
    )])
    
    fig.update_layout(
        title={'text': title, 'x': 0.5, 'font': {'size': 16}},
        height=250,
        margin={'l': 20, 'r': 20, 't': 40, 'b': 20},
        showlegend=True,
        legend={'orientation': 'h', 'yanchor': 'bottom', 'y': -0.2, 'xanchor': 'center', 'x': 0.5}
    )
    
    return fig

def create_line_chart(cpu_history, ram_history, time_labels):
    """Cria um gráfico de linhas para histórico de CPU e RAM."""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=list(time_labels),
        y=list(cpu_history),
        mode='lines+markers',
        name='CPU %',
        line={'color': '#3498db', 'width': 2},
        marker={'size': 6}
    ))
    
    fig.add_trace(go.Scatter(
        x=list(time_labels),
        y=list(ram_history),
        mode='lines+markers',
        name='RAM %',
        line={'color': '#e74c3c', 'width': 2},
        marker={'size': 6}
    ))
    
    fig.update_layout(
        title={'text': '📈 Tendência de Uso (Últimos 20 pontos)', 'x': 0.5},
        xaxis_title='Tempo',
        yaxis_title='Uso (%)',
        yaxis_range=[0, 100],
        height=300,
        hovermode='x unified',
        legend={'orientation': 'h', 'yanchor': 'bottom', 'y': 1.02, 'xanchor': 'right', 'x': 1}
    )
    
    return fig

# =============================================================================
# FUNÇÕES DE RENDERIZAÇÃO DE CARDS
# =============================================================================
def render_metric_card(icon, label, value, subtext=""):
    """Renderiza um card de métrica estilizado."""
    return f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div style="font-size: 0.85rem; color: #888;">{subtext}</div>
    </div>
    """

def format_bytes(bytes_value):
    """Formata bytes para KB, MB, GB, etc."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} PB"

# =============================================================================
# APLICAÇÃO PRINCIPAL
# =============================================================================
def main():
    # Verifica autenticação
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    
    if not st.session_state["authenticated"]:
        login()
        return
    
    # Inicializa histórico no session_state
    if "cpu_history" not in st.session_state:
        st.session_state.cpu_history = deque(maxlen=20)
    if "ram_history" not in st.session_state:
        st.session_state.ram_history = deque(maxlen=20)
    if "time_labels" not in st.session_state:
        st.session_state.time_labels = deque(maxlen=20)
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align: center; margin-bottom: 20px;">
            <h2 style="color: #1f77b4;">👤 {st.session_state.get('username', 'Usuário')}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # Informações do sistema na sidebar
        system_data = get_system_data()
        st.markdown("### 🖥️ Informações do Sistema")
        st.markdown(f"**Hostname:** {system_data['hostname']}")
        st.markdown(f"**SO:** {system_data['os_name']} {system_data['os_version']}")
        st.markdown(f"**Boot:** {system_data['boot_time']}")
        st.markdown(f"**Uptime:** {system_data['uptime']}")
        
        st.divider()
        
        # Controle de atualização
        update_delay = st.selectbox(
            "⏱️ Frequência de Atualização",
            options=[2, 5, 10],
            format_func=lambda x: f"{x} segundos",
            index=1
        )
        
        st.divider()
        
        # Botão de logout
        if st.button("🚪 Logout", use_container_width=True):
            logout()
    
    # Cabeçalho principal
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1 style="color: #1f77b4; font-size: 3rem;">📊 Monitor Pro</h1>
        <p style="color: #666; font-size: 1.2rem;">Dashboard de Monitoramento de Sistemas em Tempo Real</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Placeholders para atualização dinâmica
    metrics_placeholder = st.empty()
    charts_placeholder = st.empty()
    history_placeholder = st.empty()
    processes_placeholder = st.empty()
    
    # Coleta todos os dados
    cpu_data = get_cpu_data()
    memory_data = get_memory_data()
    disk_data = get_disk_data()
    network_data = get_network_data()
    process_data = get_process_data()
    
    # Atualiza histórico
    current_time = datetime.now().strftime("%H:%M:%S")
    st.session_state.cpu_history.append(cpu_data["percent"])
    st.session_state.ram_history.append(memory_data["percent"])
    st.session_state.time_labels.append(current_time)
    
    # Renderiza cards de métricas
    with metrics_placeholder.container():
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(
                render_metric_card(
                    "⚙️",
                    "CPU",
                    f"{cpu_data['percent']:.1f}%",
                    f"{cpu_data['cores_logical']} núcleos | {cpu_data['freq_current']:.0f} MHz"
                ),
                unsafe_allow_html=True
            )
        
        with col2:
            st.markdown(
                render_metric_card(
                    "💾",
                    "RAM",
                    f"{memory_data['percent']:.1f}%",
                    f"{format_bytes(memory_data['used'])} / {format_bytes(memory_data['total'])}"
                ),
                unsafe_allow_html=True
            )
        
        with col3:
            st.markdown(
                render_metric_card(
                    "🗄️",
                    "DISCO",
                    f"{disk_data['percent']:.1f}%",
                    f"{format_bytes(disk_data['used'])} / {format_bytes(disk_data['total'])}"
                ),
                unsafe_allow_html=True
            )
        
        with col4:
            st.markdown(
                render_metric_card(
                    "🌐",
                    "REDE",
                    network_data["ip_address"],
                    f"↑ {format_bytes(network_data['bytes_sent'])} ↓ {format_bytes(network_data['bytes_recv'])}"
                ),
                unsafe_allow_html=True
            )
    
    # Renderiza gráficos (Gauge e Donut)
    with charts_placeholder.container():
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.plotly_chart(
                create_gauge_chart(cpu_data["percent"], "⚙️ Uso de CPU"),
                use_container_width=True,
                key=f"gauge_cpu_{current_time}"
            )
        
        with col2:
            st.plotly_chart(
                create_gauge_chart(memory_data["percent"], "💾 Uso de RAM"),
                use_container_width=True,
                key=f"gauge_ram_{current_time}"
            )
        
        with col3:
            st.plotly_chart(
                create_donut_chart(disk_data["percent"], "🗄️ Uso de Disco"),
                use_container_width=True,
                key=f"donut_disk_{current_time}"
            )
    
    # Renderiza gráfico de histórico
    with history_placeholder.container():
        if len(st.session_state.cpu_history) > 1:
            st.plotly_chart(
                create_line_chart(
                    st.session_state.cpu_history,
                    st.session_state.ram_history,
                    st.session_state.time_labels
                ),
                use_container_width=True,
                key=f"line_history_{current_time}"
            )
    
    # Renderiza Top 5 Processos
    with processes_placeholder.container():
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🔥 Top 5 Processos por CPU")
            if process_data["top_cpu"]:
                process_df = []
                for i, proc in enumerate(process_data["top_cpu"], 1):
                    process_df.append({
                        "#": i,
                        "PID": proc['pid'],
                        "Processo": proc['name'][:25] if proc['name'] else "N/A",
                        "CPU %": f"{proc['cpu_percent']:.1f}" if proc['cpu_percent'] else "0.0"
                    })
                st.table(process_df)
            else:
                st.info("Dados indisponíveis no momento")
        
        with col2:
            st.markdown("### 💾 Top 5 Processos por Memória")
            if process_data["top_memory"]:
                process_df = []
                for i, proc in enumerate(process_data["top_memory"], 1):
                    process_df.append({
                        "#": i,
                        "PID": proc['pid'],
                        "Processo": proc['name'][:25] if proc['name'] else "N/A",
                        "Mem %": f"{proc['memory_percent']:.1f}" if proc['memory_percent'] else "0.0"
                    })
                st.table(process_df)
            else:
                st.info("Dados indisponíveis no momento")
    
    # Aguarda antes da próxima atualização e reexecuta
    time.sleep(update_delay)
    st.rerun()

if __name__ == "__main__":
    main()
