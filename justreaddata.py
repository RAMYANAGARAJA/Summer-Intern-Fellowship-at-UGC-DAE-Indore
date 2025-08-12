import streamlit as st
import pandas as pd
st.title("Distance and pressure viewer")
uploaded_file=st.file_uploader("input CSV file",type=['csv'])
if uploaded_file is not None:
    dataset=pd.read_csv(uploaded_file)
    if{'time','distance','pressure'}