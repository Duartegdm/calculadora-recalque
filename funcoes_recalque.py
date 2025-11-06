# funcoes_recalque.py
from math import pi, log10

G = 9.81  # m/s^2

def area(d):
    """Área da seção (d em m)."""
    return pi * (d / 2) ** 2

def vazao_lps_to_m3s(q_lps):
    """Converte L/s -> m³/s"""
    return q_lps / 1000.0

def vazao_m3s_to_m3h(q_m3s):
    return q_m3s * 3600.0

def velocidade(q_m3s, d):
    """Velocidade média (m/s)"""
    a = area(d)
    return q_m3s / a

def reynolds(v, d, nu):
    """Número de Reynolds (ν em m²/s)"""
    return (v * d) / nu

def swamee_jain(re, eps, d):
    """
    Equação explícita de Swamee-Jain para fator de atrito.
    eps: rugosidade absoluta (m)
    d: diâmetro (m)
    """
    if re == 0:
        return 0.0
    if re < 2000:
        return 64.0 / re
    # evitar argumentos inválidos
    try:
        A = eps / (3.7 * d)
        B = 5.74 / (re ** 0.9)
        denom = (log10(A + B)) ** 2
        f = 0.25 / denom
        return f
    except Exception:
        return 0.02  # fallback razoável

def perda_continua(f, L, D, v, g=G):
    """Perda de carga por atrito (Darcy-Weisbach). Retorna hf em m."""
    return f * (L / D) * (v ** 2) / (2 * g)

def perda_local(K_total, v, g=G):
    """Perdas localizadas (somatório K)"""
    return K_total * (v ** 2) / (2 * g)

def altura_manometrica(z_in, z_out, p_in, p_out, v_in, v_out, hf_total, rho):
    """
    Calcula altura manométrica fornecida pela bomba (m).
    p_in/p_out em Pa, v em m/s, hf_total em m, rho em kg/m3.
    Fórmula: HB = (z_out + p_out/(rho*g) + v_out^2/(2g) + hf_total)
             - (z_in + p_in/(rho*g) + v_in^2/(2g))
    """
    term_in = z_in + p_in / (rho * G) + (v_in ** 2) / (2 * G)
    term_out = z_out + p_out / (rho * G) + (v_out ** 2) / (2 * G) + hf_total
    return term_out - term_in

def potencia_util(rho, q_m3s, H):
    """Potência hidráulica útil P = γ * Q * H. gamma = rho * g. Retorna W."""
    gamma = rho * G
    return gamma * q_m3s * H

def npsh_disponivel(p_atm, rho, ha, hf_suc, p_vap):
    """
    NPSH disponível (m):
    NPSH = p_atm/(rho*g) - (ha + hf_suc + p_vap/(rho*g))
    Onde:
     - p_atm, p_vap em Pa
     - ha: altura de superfície livre até o centro da bomba (m) — entrada do usuário
     - hf_suc: perdas de sucção (m)
    """
    return p_atm / (rho * G) - (ha + hf_suc + p_vap / (rho * G))
