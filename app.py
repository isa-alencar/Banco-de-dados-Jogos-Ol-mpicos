import streamlit as st
from db import get_connection, listar_paises

st.set_page_config(page_title="Home")
st.title("De olho nas Olimpíadas: Olympic Dashboard")

st.header("🌍 Qual a proposta do trabalho?")
st.markdown(
    """As olimpíadas são os eventos esportivos mais aguardados pela população, em que os melhores atletas dos países se unem para representar sua respectiva nação e conquistar o mérito máximo da medalha olímpica.

O trabalho se propõe a centralizar as informações das olimpíadas de Atenas 1896 até Rio 2016, de forma a permitir a análise de vencedores, distribuição feminina e masculina, dispersão da idade dos atletas em cada esporte e participação das nações nas competições ao longo dos anos.

As informações do trabalho foram coletadas [desta](https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results) database do Kaggle disponibilizada por Randi Griffin."""
)
