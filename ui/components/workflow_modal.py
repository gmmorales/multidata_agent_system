"""
ui/components/workflow_modal.py
Componente modal para visualizar el flujo de trabajo del ecosistema MDAS.
"""

import streamlit as st

from config.settings import AppConfig


@st.dialog("Multidata agent  suite")
def render_workflow():
    """Muestra el esquema del flujo operativo de los agentes."""
    st.markdown("## Flujo de trabajo")
    st.caption(
        "Esquema de visualización del ciclo de valor del dato en el ecosistema MDAS."
    )

    st.code(AppConfig.WORKFLOW_FLOW, language="text")

    st.markdown("---")
    st.caption(
        "Cada agente opera en una fase secuencial. La salida de cada agente es el "
        "insumo obligatorio del siguiente (log.md y quality gates)."
    )

    if st.button("Cerrar", key="close_workflow", type="primary"):
        st.rerun()
