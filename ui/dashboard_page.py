"""
ui/dashboard_page.py
Vista principal del panel de agentes y chat interactivo.
"""

import io

import pandas as pd
import streamlit as st
from core.agent_manager import AgentManager
from core.gemini_service import GeminiService
from core.response_parser import OutputParser
from ui.components.sidebar import SidebarComponent
from ui.components.tabs_renderer import TabsRenderer


class DashboardPage:
    """Renderiza el panel de trabajo principal."""

    @staticmethod
    def _build_dataset_context(uploaded_file) -> str:
        """Convierte un dataset adjunto en contexto compacto para el agente."""
        if uploaded_file is None:
            return ""

        name = uploaded_file.name
        extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        data = uploaded_file.getvalue()

        try:
            if extension == "csv":
                try:
                    dataframe = pd.read_csv(io.BytesIO(data), sep=None, engine="python")
                except Exception:
                    dataframe = pd.read_csv(io.BytesIO(data), encoding="latin-1")
                preview = dataframe.head(20).to_csv(index=False)
                details = (
                    f"Filas: {len(dataframe)}\n"
                    f"Columnas: {len(dataframe.columns)}\n"
                    f"Tipos: {dataframe.dtypes.astype(str).to_dict()}\n"
                    "Vista previa (20 primeras filas):\n" + preview
                )
            elif extension == "xlsx" or extension == "xls":
                dataframe = pd.read_excel(io.BytesIO(data))
                preview = dataframe.head(20).to_csv(index=False)
                details = (
                    f"Filas: {len(dataframe)}\n"
                    f"Columnas: {len(dataframe.columns)}\n"
                    f"Tipos: {dataframe.dtypes.astype(str).to_dict()}\n"
                    "Vista previa (20 primeras filas):\n" + preview
                )
            elif extension == "json":
                dataframe = pd.read_json(io.BytesIO(data))
                preview = dataframe.head(20).to_json(orient="records", force_ascii=False)
                details = (
                    f"Filas: {len(dataframe)}\n"
                    f"Columnas: {len(dataframe.columns)}\n"
                    f"Tipos: {dataframe.dtypes.astype(str).to_dict()}\n"
                    "Vista previa (20 primeros registros):\n" + preview
                )
            elif extension == "parquet":
                dataframe = pd.read_parquet(io.BytesIO(data))
                preview = dataframe.head(20).to_csv(index=False)
                details = (
                    f"Filas: {len(dataframe)}\n"
                    f"Columnas: {len(dataframe.columns)}\n"
                    f"Tipos: {dataframe.dtypes.astype(str).to_dict()}\n"
                    "Vista previa (20 primeras filas):\n" + preview
                )
            else:
                text = data.decode("utf-8", errors="replace")
                details = "Vista previa del archivo:\n" + text[:10000]
        except Exception as error:
            details = f"No fue posible estructurar el archivo: {error}"

        return (
            "\n\n[ARCHIVO ADJUNTADO POR EL USUARIO]\n"
            f"Archivo físico identificado: {name}\n"
            f"Tamaño: {len(data)} bytes\n"
            f"{details}\n"
            "[/ARCHIVO ADJUNTADO]"
        )

    @staticmethod
    def _build_report_context(uploaded_file) -> str:
        """Convierte el reporte del Inspector en contexto para el Wrangler."""
        if uploaded_file is None:
            return ""

        name = uploaded_file.name
        data = uploaded_file.getvalue()
        report_text = data.decode("utf-8", errors="replace")

        return (
            "\n\n[REPORTE DEL DATA INSPECTOR ADJUNTADO POR EL USUARIO]\n"
            f"Archivo: {name}\n\n"
            f"{report_text[:50000]}\n"
            "[/REPORTE DEL DATA INSPECTOR]"
        )

    def __init__(self):
        self.agent_manager = AgentManager()

    def render(self, authenticator):
        # 1. Render de la Sidebar
        sidebar_data = SidebarComponent.render(self.agent_manager, authenticator)
        active_agent = sidebar_data["active_agent"]

        # 2. Encabezado Principal
        st.title(f"{active_agent.icon} {active_agent.name}")
        st.caption(active_agent.description)

        # 3. Control de cambio de agente en el estado de sesión
        if "current_agent_id" not in st.session_state or st.session_state.current_agent_id != active_agent.id:
            st.session_state.current_agent_id = active_agent.id
            st.session_state.messages = []

        if "messages" not in st.session_state:
            st.session_state.messages = []

        # 4. Historial de Mensajes (Renderiza dinámicamente pestañas si detecta los 3 bloques)
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                if msg["role"] == "assistant":
                    bloques = OutputParser.parse_markdown_blocks(msg["content"])
                    if len(bloques) >= 3:
                        TabsRenderer.render_agent_output(active_agent.id, bloques, sidebar_data["so_selected"])
                    else:
                        st.markdown(msg["content"])
                else:
                    st.markdown(msg["content"])

        # 5. Lógica del Botón "Iniciar Proceso" (Scaffolder)
        if sidebar_data["run_btn"]:
            prompt_ejecucion = f"""Iniciar proceso.
Sistema Operativo: {sidebar_data['so_selected']}
Nombre del Customer: {sidebar_data['customer_input'] if sidebar_data['customer_input'] else 'No especificado'}
Operador Responsable: {sidebar_data['operator_input'] if sidebar_data['operator_input'] else 'Anónimo'}"""

            st.session_state.messages.append({"role": "user", "content": prompt_ejecucion})

            with st.spinner(f"El {active_agent.name} está trabajando..."):
                try:
                    service = GeminiService()
                    response_text = service.generate_response(
                        system_instruction=active_agent.system_prompt,
                        messages_history=st.session_state.messages
                    )
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al procesar con Gemini: {e}")

        # 6. Entrada del Chat Estándar
        if user_prompt := st.chat_input(f"Consulta a {active_agent.name}..."):
            message_content = user_prompt
            uploaded_file = sidebar_data["uploaded_file"]

            if uploaded_file is not None:
                attachment_key = (
                    f"{active_agent.id}:{uploaded_file.name}:"
                    f"{uploaded_file.size}"
                )
                if st.session_state.get("attached_dataset_key") != attachment_key:
                    if active_agent.id == "wrangler":
                        message_content += self._build_report_context(uploaded_file)
                    else:
                        message_content += self._build_dataset_context(uploaded_file)
                    st.session_state["attached_dataset_key"] = attachment_key

            st.session_state.messages.append({"role": "user", "content": message_content})

            with st.spinner("Procesando..."):
                try:
                    service = GeminiService()
                    response_text = service.generate_response(
                        system_instruction=active_agent.system_prompt,
                        messages_history=st.session_state.messages
                    )
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                    st.rerun()
                except Exception as e:
                    st.error(f"Error en la consulta: {e}")