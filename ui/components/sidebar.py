"""
ui/components/sidebar.py
Componente de barra lateral para selección de agente y parámetros.
"""

import streamlit as st
from core.agent_manager import AgentManager
from ui.components.workflow_modal import render_workflow


class SidebarComponent:
    """Renderiza y gestiona el contenido de la barra lateral."""

    @staticmethod
    def render(agent_manager: AgentManager, authenticator):
        st.sidebar.title("🛠️ Configuración MDAS")

        # Muestrario de usuario actual y botón de Logout
        user = authenticator.get_current_user()
        st.sidebar.caption(f"👤 Usuario: **{user}**")
        if st.sidebar.button("🚪 Cerrar Sesión", use_container_width=True):
            authenticator.logout()

        st.sidebar.markdown("---")

        # Botón para visualizar el flujo de trabajo del ecosistema (disponible siempre)
        if st.sidebar.button("🧭 Ver Flujo de Trabajo", use_container_width=True, type="secondary"):
            render_workflow()

        st.sidebar.markdown("---")

        # 1. Selección dinámica del agente registrado
        st.sidebar.subheader("🤖 Agente Activo")
        agents = agent_manager.list_agents()
        agent_options = {f"{a.icon} {a.name}": a.id for a in agents}
        
        selected_label = st.sidebar.selectbox(
            "Seleccionar Agente:",
            options=list(agent_options.keys())
        )
        selected_agent_id = agent_options[selected_label]
        active_agent = agent_manager.get_agent(selected_agent_id)

        st.sidebar.info(active_agent.description)

        st.sidebar.markdown("---")

        # 2. Carga opcional de insumos
        uploaded_file = None
        if active_agent.id == "inspector":
            uploaded_file = st.sidebar.file_uploader(
                "Subir dataset",
                type=["csv", "json", "txt", "xlsx", "xls", "parquet"],
                help="El archivo se adjunta al siguiente mensaje enviado al agente.",
                key=f"dataset_{selected_agent_id}",
            )
        elif active_agent.id == "wrangler":
            uploaded_file = st.sidebar.file_uploader(
                "Subir reporte del Inspector",
                type=["md", "markdown", "txt"],
                help="Carga el reporte generado por el Data Inspector Agent.",
                key=f"inspector_report_{selected_agent_id}",
            )
        elif active_agent.id == "explorer":
            uploaded_file = st.sidebar.file_uploader(
                "Subir dataset limpio",
                type=["csv", "json", "txt", "xlsx", "xls", "parquet"],
                help="El dataset limpio se adjunta al siguiente mensaje enviado al agente.",
                key=f"dataset_clean_{selected_agent_id}",
            )

        if uploaded_file is not None:
            st.sidebar.caption(
                f"📎 {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)"
            )

        st.sidebar.markdown("---")

        # 3. Parámetros específicos para la ejecución
        so_selected = "Windows"
        customer_input = ""
        operator_input = ""
        run_btn = False

        if active_agent.id == "scaffolder":
            st.sidebar.subheader("📋 Parámetros de Scaffolding")
            so_selected = st.sidebar.selectbox("Sistema Operativo Target", ["Windows", "Linux"])
            customer_input = st.sidebar.text_input("Nombre Customer / Proyecto", placeholder="ej: acme_corp")
            operator_input = st.sidebar.text_input("Operador Responsable", value=user)
            run_btn = st.sidebar.button("🚀 Iniciar Proceso", type="primary", use_container_width=True)

        return {
            "active_agent": active_agent,
            "uploaded_file": uploaded_file,
            "so_selected": so_selected,
            "customer_input": customer_input,
            "operator_input": operator_input,
            "run_btn": run_btn
        }