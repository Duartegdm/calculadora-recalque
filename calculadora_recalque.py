# calculadora_recalque.py
import streamlit as st
from funcoes_recalque import (
    area, vazao_lps_to_m3s, vazao_m3s_to_m3h, velocidade,
    reynolds, swamee_jain, perda_continua, perda_local,
    altura_manometrica, potencia_util, npsh_disponivel
)

st.set_page_config(page_title="Recalqula • Calculadora de Recalque", layout="wide", page_icon="⚙️")

# --- Header ---
st.markdown("""
# ⚙️ Recalqula — Calculadora de Recalque (A3)
**Visual moderno** para apresentação — resultados destacados e passo-a-passo recolhíveis.  
Baseado na Documentação Técnica e no Relatório do Grupo 05.
""")

# Sidebar: inputs
st.sidebar.header("Entradas (dados do sistema)")

with st.sidebar.expander("Vazão e propriedades do fluido", expanded=True):
    q_lps = st.number_input("Vazão (L/s)", value=10.0, min_value=0.0, step=0.1, format="%.3f")
    rho = st.number_input("Densidade ρ (kg/m³)", value=1000.0, step=1.0)
    nu = st.number_input("Viscosidade cinemática ν (m²/s)", value=1.0e-6, format="%.8e")
    p_atm_kpa = st.number_input("Pressão atmosférica Patm (kPa)", value=95.0, step=0.1)
    p_vap_kpa = st.number_input("Pressão de vapor Pvap (kPa)", value=2.34, step=0.01)

with st.sidebar.expander("Geometria — Sucção", expanded=False):
    d_suc_cm = st.number_input("Diâmetro sucção (cm)", value=10.0, step=0.1)
    L_suc = st.number_input("Comprimento sucção Ls (m)", value=8.0, step=0.1)
    K_suc = st.number_input("Somatório K sucção (K_total)", value=0.78, step=0.01)

with st.sidebar.expander("Geometria — Recalque", expanded=False):
    d_rec_cm = st.number_input("Diâmetro recalque (cm)", value=6.25, step=0.1)
    L_rec = st.number_input("Comprimento recalque Lr (m)", value=61.0, step=0.1)
    K_rec = st.number_input("Somatório K recalque (K_total)", value=11.0, step=0.1)

with st.sidebar.expander("Dados adicionais", expanded=False):
    rug_mm = st.number_input("Rugosidade absoluta ε (mm)", value=0.046, step=0.001, format="%.3f")
    z_in = st.number_input("Nível de superfície (sucção) z_in (m)", value=0.0, step=0.1)
    z_out = st.number_input("Nível de saída (recipiente) z_out (m)", value=11.0, step=0.1)
    p_in_kpa = st.number_input("Pressão na sucção p_in (kPa)", value=0.0, step=0.1)
    p_out_kpa = st.number_input("Pressão na saída p_out (kPa)", value=0.0, step=0.1)
    ha = st.number_input("Ha — altura livre da superfície até centro da bomba (m)", value=2.0, step=0.1)

# Convert units quickly
q_m3s = vazao_lps_to_m3s(q_lps)
q_m3h = vazao_m3s_to_m3h(q_m3s)
d_suc = d_suc_cm / 100.0
d_rec = d_rec_cm / 100.0
eps = rug_mm / 1000.0
p_atm = p_atm_kpa * 1000.0
p_vap = p_vap_kpa * 1000.0
p_in = p_in_kpa * 1000.0
p_out = p_out_kpa * 1000.0

# --- Computations ---
v_suc = velocidade(q_m3s, d_suc)
v_rec = velocidade(q_m3s, d_rec)

Re_suc = reynolds(v_suc, d_suc, nu)
Re_rec = reynolds(v_rec, d_rec, nu)

f_suc = swamee_jain(Re_suc, eps, d_suc)
f_rec = swamee_jain(Re_rec, eps, d_rec)

hf_suc_cont = perda_continua(f_suc, L_suc, d_suc, v_suc)
hf_suc_loc = perda_local(K_suc, v_suc)
hf_suc_total = hf_suc_cont + hf_suc_loc

hf_rec_cont = perda_continua(f_rec, L_rec, d_rec, v_rec)
hf_rec_loc = perda_local(K_rec, v_rec)
hf_rec_total = hf_rec_cont + hf_rec_loc

hf_total = hf_suc_total + hf_rec_total

# velocity heads
v_head_in = (v_suc ** 2) / (2 * 9.81)
v_head_out = (v_rec ** 2) / (2 * 9.81)

HB = altura_manometrica(z_in, z_out, p_in, p_out, v_suc, v_rec, hf_total, rho)
P_util = potencia_util(rho, q_m3s, HB)
P_util_kw = P_util / 1000.0

NPSH_disp = npsh_disponivel(p_atm, rho, ha, hf_suc_total, p_vap)

# --- UI: layout moderno ---
st.markdown("## ✨ Resultados Principais")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Vazão (L/s)", f"{q_lps:.3f}")
c2.metric("Vazão (m³/s)", f"{q_m3s:.5f}")
c3.metric("Altura manométrica HB (m)", f"{HB:.2f}")
c4.metric("Potência útil (kW)", f"{P_util_kw:.2f}")

st.markdown("---")
st.markdown("### 🔎 Detalhes do escoamento e perdas")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Seção de Sucção")
    st.write(f"- Diâmetro: **{d_suc:.3f} m**")
    st.write(f"- Velocidade v_suc: **{v_suc:.3f} m/s**")
    st.write(f"- Número de Reynolds: **{Re_suc:.2e}**")
    st.write(f"- Fator de atrito f_suc: **{f_suc:.5f}**")
    st.write(f"- Perda contínua hf_suc_cont: **{hf_suc_cont:.3f} m**")
    st.write(f"- Perda localizada hf_suc_loc: **{hf_suc_loc:.3f} m**")
    st.write(f"- Perda total sucção: **{hf_suc_total:.3f} m**")

with col2:
    st.subheader("Seção de Recalque")
    st.write(f"- Diâmetro: **{d_rec:.3f} m**")
    st.write(f"- Velocidade v_rec: **{v_rec:.3f} m/s**")
    st.write(f"- Número de Reynolds: **{Re_rec:.2e}**")
    st.write(f"- Fator de atrito f_rec: **{f_rec:.5f}**")
    st.write(f"- Perda contínua hf_rec_cont: **{hf_rec_cont:.3f} m**")
    st.write(f"- Perda localizada hf_rec_loc: **{hf_rec_loc:.3f} m**")
    st.write(f"- Perda total recalque: **{hf_rec_total:.3f} m**")

st.markdown("---")
st.markdown("### 📚 Cálculo do NPSH e Cavitação")
st.write(f"- Patm: **{p_atm/1000:.2f} kPa**, Pvap: **{p_vap/1000:.2f} kPa**")
st.write(f"- NPSH disponível: **{NPSH_disp:.2f} m**")
if NPSH_disp < 1.0:
    st.warning("⚠️ NPSH disponível baixo — risco de cavitação.")
else:
    st.success("✅ NPSH disponível aparentemente suficiente (verifique curva da bomba).")

st.markdown("---")
st.markdown("### 🧾 Passo a passo (clicável)")

with st.expander("1) Conversões e áreas"):
    st.write(f"- Q = {q_lps:.3f} L/s = {q_m3s:.5f} m³/s = {q_m3h:.2f} m³/h")
    st.write(f"- Área sucção = {area(d_suc):.6f} m²")
    st.write(f"- Área recalque = {area(d_rec):.6f} m²")

with st.expander("2) Reynolds e fator de atrito (Swamee-Jain)"):
    st.write(f"- Re_suc = {Re_suc:.2e}")
    st.write(f"- f_suc (Swamee-Jain) = {f_suc:.6f}")
    st.write(f"- Re_rec = {Re_rec:.2e}")
    st.write(f"- f_rec (Swamee-Jain) = {f_rec:.6f}")

with st.expander("3) Perdas de carga (detalhadas)"):
    st.write("Sucção:")
    st.write(f" - hf contínua = f * (L/D) * v²/(2g) = {hf_suc_cont:.4f} m")
    st.write(f" - hf localizada = K_total * v²/(2g) = {hf_suc_loc:.4f} m")
    st.write("Recalque:")
    st.write(f" - hf contínua = {hf_rec_cont:.4f} m")
    st.write(f" - hf localizada = {hf_rec_loc:.4f} m")
    st.write(f" - hf total do sistema = {hf_total:.4f} m")

with st.expander("4) Altura manométrica e potência"):
    st.write(f"- HB calculada = {HB:.4f} m")
    st.write(f"- Potência útil = γ * Q * H = {P_util:.2f} W = {P_util_kw:.2f} kW")

st.markdown("---")
st.caption("Feito para apresentação A3 • Base: Documentação técnica e relatório do Grupo Recalqula. Ajuste entradas conforme o enunciado do exercício modelo.")

# Footer: botão para atualizar (apenas UX)
st.button("🧮 Recalcular")
