import streamlit as st
import pandas as pd
import json

def carregar_dados():
    try:
        with open("Turmas.json", "r", encoding='utf-8') as arquivo:
            st.session_state.turmas = json.load(arquivo)
    except FileNotFoundError:
        st.session_state.turmas = []

    try:
        with open("Alunos.json", "r", encoding='utf-8') as arquivo:
            st.session_state.alunos = json.load(arquivo)
    except FileNotFoundError:
        st.session_state.alunos = {}

def salvar_dados():
    with open("Turmas.json", "w", encoding='utf-8') as arquivo:
        json.dump(st.session_state.turmas, arquivo, indent=4, ensure_ascii=False)

    with open("Alunos.json", "w", encoding='utf-8') as arquivo:
        json.dump(st.session_state.alunos, arquivo, indent=4, ensure_ascii=False)

def inicializar_session_state():
    if 'page' not in st.session_state:
        st.session_state.page = 'principal'

    if 'turmas' not in st.session_state:
        st.session_state.turmas = []

    if 'alunos' not in st.session_state:
        st.session_state.alunos = {}

    # Lista fixa de matérias disponíveis
    if 'materias' not in st.session_state:
        st.session_state.materias = [
            "Matemática", "Português", "História", "Geografia",
            "Ciências", "Física", "Química", "Biologia",
            "Inglês", "Educação Física"
        ]

def principal():
    st.title("Gerenciamento de Alunos e Notas")
    st.header("Página Inicial")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total de Turmas", len(st.session_state.turmas))
        st.metric("Total de Alunos", len(st.session_state.alunos))

    with col2:
        if st.session_state.turmas:
            st.subheader("Turmas Cadastradas:")
            for turma in st.session_state.turmas:
                alunos_turma = sum(1 for aluno in st.session_state.alunos.values()
                                if aluno["turma"] == turma)
                st.write(f"📚 {turma} ({alunos_turma} alunos)")

def cadastrar_aluno():
    st.title("Cadastro de Alunos")

    if not st.session_state.turmas:
        st.warning("⚠️ Você precisa cadastrar pelo menos uma turma antes de adicionar alunos.")
        if st.button("Cadastrar Turma"):
            st.session_state.page = 'cadastrar_turma'
            st.rerun()
        return

    with st.form("adicionar_aluno", clear_on_submit=True):
        nome_aluno = st.text_input("Nome do aluno:")
        idade_aluno = st.number_input("Idade:", min_value=1, max_value=100, value=18)
        email_aluno = st.text_input("E-mail:")
        telefone_aluno = st.text_input("Telefone:")
        turma_aluno = st.selectbox("Turma:", st.session_state.turmas)
        materia_aluno = st.selectbox("Matéria:", st.session_state.materias)
        nota_aluno = st.number_input("Nota:", min_value=0.0, max_value=10.0, step=0.1, value=0.0)

        adicionar_aluno = st.form_submit_button("Adicionar Aluno")

        if adicionar_aluno:
            if nome_aluno and email_aluno and telefone_aluno and turma_aluno and materia_aluno:
                if nome_aluno in st.session_state.alunos:
                    # Se aluno já existe, adiciona nova matéria
                    if materia_aluno in st.session_state.alunos[nome_aluno]["materias"]:
                        st.warning(f"O aluno '{nome_aluno}' já possui nota em '{materia_aluno}'.")
                    else:
                        st.session_state.alunos[nome_aluno]["materias"][materia_aluno] = {"nota": nota_aluno}
                        salvar_dados()
                        st.success(f"Nota de '{materia_aluno}' adicionada para '{nome_aluno}'!")
                else:
                    # Novo aluno
                    st.session_state.alunos[nome_aluno] = {
                        "idade": idade_aluno,
                        "email": email_aluno,
                        "telefone": telefone_aluno,
                        "turma": turma_aluno,
                        "materias": {materia_aluno: {"nota": nota_aluno}}
                    }
                    salvar_dados()
                    st.success(f"Aluno '{nome_aluno}' cadastrado com sucesso!")
            else:
                st.warning("Preencha todos os campos obrigatórios.")

def cadastrar_turma():
    st.title("Gerenciar Turmas")

    # Seção para adicionar nova turma
    st.subheader("Cadastrar Nova Turma")
    with st.form("adicionar_turma", clear_on_submit=True):
        nova_turma = st.text_input("Nome da nova turma:")
        adicionar_turma = st.form_submit_button("Adicionar Turma")

        if adicionar_turma:
            if nova_turma:
                if nova_turma not in st.session_state.turmas:
                    st.session_state.turmas.append(nova_turma)
                    st.success(f"Turma '{nova_turma}' adicionada!")
                    salvar_dados()
                    st.rerun()
                else:
                    st.warning(f"A turma '{nova_turma}' já existe.")
            else:
                st.warning("Preencha o nome da turma.")

    # Seção para listar e excluir turmas
    if st.session_state.turmas:
        st.subheader("Turmas Existentes")

        col1, col2 = st.columns(2)

        with col1:
            # Lista das turmas com contagem de alunos
            for turma in st.session_state.turmas:
                alunos_count = sum(1 for aluno in st.session_state.alunos.values() if aluno["turma"] == turma)
                st.write(f"📚 **{turma}** - {alunos_count} alunos")

        with col2:
            # Excluir turma
            turma_para_excluir = st.selectbox(
                "Selecione uma turma para excluir:",
                ["Selecione uma turma..."] + st.session_state.turmas,
                key="selectbox_turmas_excluir"
            )

            if st.button("🗑️ Excluir Turma"):
                # Verifica se há alunos na turma
                alunos_na_turma = [nome for nome, dados in st.session_state.alunos.items() if dados["turma"] == turma_para_excluir]

                if alunos_na_turma:
                    st.error(f"Não é possível excluir a turma '{turma_para_excluir}'. Há aluno(s) matriculado(s) nesta turma.")
                else:
                    st.session_state.turmas.remove(turma_para_excluir)
                    salvar_dados()
                    st.success(f"Turma '{turma_para_excluir}' excluída com sucesso!")
                    st.rerun()
    else:
        st.info("Nenhuma turma cadastrada ainda.")

def visualizar_turma(turma_nome):
    st.title(turma_nome.capitalize())

    # Filtra alunos da turma
    alunos_da_turma = {
        nome: detalhes
        for nome, detalhes in st.session_state.alunos.items() if detalhes["turma"] == turma_nome
    }

    if not alunos_da_turma:
        st.info("Nenhum aluno cadastrado nesta turma.")
        return

    # Exibe lista de alunos
    st.subheader("Alunos Cadastrados")

    # Criar DataFrame para exibição
    dados_exibicao = []
    for nome, dados in alunos_da_turma.items():
        materias_str = ", ".join([f"{mat}: {info['nota']}" for mat, info in dados['materias'].items()])
        dados_exibicao.append({
            "Nome": nome,
            "Idade": dados["idade"],
            "Email": dados["email"],
            "Telefone": dados["telefone"],
            "Matérias e Notas": materias_str
        })

    df_alunos = pd.DataFrame(dados_exibicao)
    st.dataframe(df_alunos, use_container_width=True)

    # Calcular médias por matéria
    st.subheader("Média de Notas por Matéria")
    materias_notas = {}

    for aluno in alunos_da_turma.values():
        for materia, info in aluno["materias"].items():
            if materia not in materias_notas:
                materias_notas[materia] = []
            materias_notas[materia].append(info["nota"])

    if materias_notas:
        medias_finais = {
            materia: round(sum(notas) / len(notas), 2)
            for materia, notas in materias_notas.items()
        }
        df_medias = pd.DataFrame.from_dict(
            medias_finais,
            orient='index',
            columns=['Média']
        )
        st.dataframe(df_medias, use_container_width=True)

def listar_alunos():
    st.title("Todos os Alunos")

    if not st.session_state.alunos:
        st.info("Nenhum aluno cadastrado.")
        return

    # Criar DataFrame com todos os alunos
    dados_alunos = []
    for nome, dados in st.session_state.alunos.items():
        media_geral = 0
        total_materias = len(dados['materias'])

        if total_materias > 0:
            soma_notas = sum(info['nota'] for info in dados['materias'].values())
            media_geral = round(soma_notas / total_materias, 2)

        dados_alunos.append({
            "Nome": nome,
            "Idade": dados["idade"],
            "Turma": dados["turma"],
            "Qtd. Matérias": total_materias,
            "Média Geral": media_geral
        })

    df_todos_alunos = pd.DataFrame(dados_alunos)
    st.dataframe(df_todos_alunos, use_container_width=True)

    # Seção para excluir alunos
    st.subheader("Gerenciar Alunos")
    col1, col2 = st.columns(2)

    with col1:
        aluno_para_excluir = st.selectbox(
            "Selecione um aluno para excluir:",
            list(st.session_state.alunos.keys())
        )

        if st.button("🗑️ Excluir Aluno") and aluno_para_excluir != "Selecione...":
            del st.session_state.alunos[aluno_para_excluir]
            salvar_dados()
            st.success(f"Aluno '{aluno_para_excluir}' excluído com sucesso!")
            st.rerun()

    with col2:
        # Estatísticas gerais
        if dados_alunos:
            media_notas_geral = round(sum(aluno["Média Geral"] for aluno in dados_alunos if aluno["Média Geral"] > 0) /
                                    len([a for a in dados_alunos if a["Média Geral"] > 0]), 2) if any(a["Média Geral"] > 0 for a in dados_alunos) else 0
            st.metric("Média Geral dos alunos", media_notas_geral)

# Configuração da página
st.set_page_config(page_title="Portal Aura", page_icon="✍️", layout="wide")

# Inicializar dados
inicializar_session_state()
carregar_dados()

# Sidebar - Navegação
st.sidebar.title("📚 Portal Aura")
st.sidebar.markdown("---")

# Botões de navegação
if st.sidebar.button("🏠 Página Inicial"):
    st.session_state.page = 'principal'
    st.rerun()

if st.sidebar.button("👥 Cadastrar Aluno"):
    st.session_state.page = 'cadastrar_aluno'
    st.rerun()

if st.sidebar.button("🏫 Cadastrar Turma"):
    st.session_state.page = 'cadastrar_turma'
    st.rerun()

if st.sidebar.button("📊 Todos os Alunos"):
    st.session_state.page = 'listar_alunos'
    st.rerun()

# Seção das turmas
st.sidebar.markdown("---")
st.sidebar.header("Minhas Turmas")

if st.session_state.turmas:
    turma_selecionada = st.sidebar.selectbox(
        "Selecione uma turma:",
        ["Selecione uma turma..."] + st.session_state.turmas,
        key="selectbox_turmas"
    )

    if turma_selecionada != "Selecione uma turma...":
        st.session_state.page = 'visualizar_turma'
        st.session_state.turma_selecionada = turma_selecionada
else:
    st.sidebar.info("Nenhuma turma cadastrada.")

# Renderizar página baseada no estado
if st.session_state.page == 'principal':
    principal()
elif st.session_state.page == 'cadastrar_aluno':
    cadastrar_aluno()
elif st.session_state.page == 'cadastrar_turma':
    cadastrar_turma()
elif st.session_state.page == 'listar_alunos':
    listar_alunos()
elif st.session_state.page == 'visualizar_turma':
    if 'turma_selecionada' in st.session_state:
        visualizar_turma(st.session_state.turma_selecionada)
    else:
        principal()