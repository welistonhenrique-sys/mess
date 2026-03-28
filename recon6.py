#!/usr/bin/env python3

import socket
import requests
import threading
from queue import Queue
import os
import time
import re

# ================= CONFIG =================
THREADS = 30
TIMEOUT = 3
HOME = os.path.expanduser("~")
PASTA = os.path.join(HOME, "relatorios")
os.makedirs(PASTA, exist_ok=True)

# ================= CORES =================
verde = "\033[92m"
vermelho = "\033[91m"
amarelo = "\033[93m"
azul = "\033[94m"
reset = "\033[0m"

# ================= RESULTADOS =================
portas_abertas = []
urls_encontradas = set()
parametros = set()
vulnerabilidades = []
headers_info = []

# ================= BANNER =================
def banner():
    print(verde + r"""
███╗   ███╗███████╗███████╗███████╗
████╗ ████║██╔════╝██╔════╝██╔════╝
██╔████╔██║█████╗  ███████╗███████╗
██║╚██╔╝██║██╔══╝  ╚════██║╚════██║
██║ ╚═╝ ██║███████╗███████║███████║
╚═╝     ╚═╝╚══════╝╚══════╝╚══════╝

        DEV - MESS
====================================
""" + reset)

# ================= RESOLVER =================
def resolver(alvo):
    try:
        ip = socket.gethostbyname(alvo)
        print(verde + f"[+] IP: {ip}" + reset)
        return ip
    except:
        print(vermelho + "Erro ao resolver domínio" + reset)
        return None

# ================= PORT SCAN =================
def scan_portas(alvo):
    print(amarelo + "\n[PORT SCAN]" + reset)
    portas = [21,22,80,443,3306,8080]
    for p in portas:
        s = socket.socket()
        s.settimeout(1)
        try:
            s.connect((alvo, p))
            print(verde + f"[+] Porta aberta: {p}" + reset)
            portas_abertas.append(p)
        except:
            pass

# ================= CRAWLER =================
def crawler(alvo):
    print(amarelo + "\n[CRAWLER]" + reset)

    try:
        r = requests.get(f"http://{alvo}", timeout=TIMEOUT)
        links = re.findall(r'href=["\'](.*?)["\']', r.text)

        for link in links:
            if "http" not in link:
                full = f"http://{alvo}/{link}"
                urls_encontradas.add(full)
                print(verde + f"[+] {full}" + reset)

                if "?" in full:
                    param = full.split("?")[1]
                    parametros.add(param)

    except:
        print(vermelho + "Erro no crawler" + reset)

# ================= HEADERS =================
def check_headers(alvo):
    print(amarelo + "\n[HEADERS]" + reset)
    try:
        r = requests.get(f"http://{alvo}", timeout=TIMEOUT)
        h = r.headers

        if "X-Frame-Options" not in h:
            vulnerabilidades.append("Falta X-Frame-Options")
        if "Content-Security-Policy" not in h:
            vulnerabilidades.append("Sem CSP")
        if "X-XSS-Protection" not in h:
            vulnerabilidades.append("Sem proteção XSS")

        for k in h:
            print(f"{k}: {h[k]}")

    except:
        pass

# ================= ADMIN =================
def admin_paths(alvo):
    print(amarelo + "\n[ADMIN]" + reset)
    paths = ["admin", "login", "dashboard", "cpanel"]

    for p in paths:
        url = f"http://{alvo}/{p}"
        try:
            r = requests.get(url, timeout=TIMEOUT)
            if r.status_code == 200:
                print(verde + f"[+] {url}" + reset)
                urls_encontradas.add(url)
        except:
            pass

# ================= XSS =================
def testar_xss(alvo):
    print(amarelo + "\n[XSS]" + reset)

    payloads = [
        "<script>alert(1)</script>",
        "'><script>alert(1)</script>",
        "\" onmouseover=alert(1) x=\""
    ]

    for param in parametros:
        base = f"http://{alvo}/?{param.split('=')[0]}="

        for p in payloads:
            try:
                r = requests.get(base + p, timeout=TIMEOUT)
                if p in r.text:
                    msg = f"XSS -> {base}"
                    print(vermelho + "[!!!] " + msg + reset)
                    vulnerabilidades.append(msg)
            except:
                pass

# ================= SQLI =================
def testar_sqli(alvo):
    print(amarelo + "\n[SQLi]" + reset)

    payload = "' OR '1'='1"

    for param in parametros:
        base = f"http://{alvo}/?{param.split('=')[0]}="
        try:
            r = requests.get(base + payload, timeout=TIMEOUT)

            if any(e in r.text.lower() for e in ["sql", "mysql", "syntax"]):
                msg = f"SQLi -> {base}"
                print(vermelho + "[!!!] " + msg + reset)
                vulnerabilidades.append(msg)
        except:
            pass

# ================= FILES =================
def arquivos(alvo):
    print(amarelo + "\n[FILES]" + reset)
    files = ["robots.txt", ".env", "backup.zip"]

    for f in files:
        url = f"http://{alvo}/{f}"
        try:
            r = requests.get(url, timeout=TIMEOUT)
            if r.status_code == 200:
                msg = f"Arquivo exposto -> {url}"
                print(verde + "[+] " + msg + reset)
                vulnerabilidades.append(msg)
        except:
            pass

# ================= RELATORIO =================
def relatorio(alvo):
    print("\n" + "="*50)
    print(azul + "RELATÓRIO FINAL" + reset)
    print("="*50)

    print(verde + "\n[PORTAS]" + reset)
    print(portas_abertas if portas_abertas else "Nenhuma")

    print(verde + "\n[URLS]" + reset)
    print(list(urls_encontradas) if urls_encontradas else "Nenhuma")

    print(vermelho + "\n[VULNERABILIDADES]" + reset)
    if not vulnerabilidades:
        print("[+] Nenhuma encontrada")
    else:
        for v in vulnerabilidades:
            print("[!!!]", v)

    caminho = os.path.join(PASTA, f"relatorio_{alvo}.txt")
    with open(caminho, "w") as f:
        for v in vulnerabilidades:
            f.write(v + "\n")

    print(verde + f"\nRelatório salvo em: {caminho}" + reset)

# ================= MAIN =================
def main():
    banner()
    alvo = input("Alvo: ").strip()

    ip = resolver(alvo)
    if not ip:
        return

    inicio = time.time()

    scan_portas(ip)
    crawler(alvo)
    admin_paths(alvo)
    check_headers(alvo)
    testar_xss(alvo)
    testar_sqli(alvo)
    arquivos(alvo)

    relatorio(alvo)

    print(azul + f"\nTempo: {round(time.time()-inicio,2)}s" + reset)

if __name__ == "__main__":
    main()
