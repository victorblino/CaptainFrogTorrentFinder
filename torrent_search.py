from urllib.parse import quote, quote_plus, unquote_plus
from urllib.request import Request, urlopen
import json
import time
import os

# Configurações iniciais

provedores = []

provedores.append(["tpb", "https://apibay.org/q.php?q=REPLACEPORCENTAGEM"])

lista_provedores = ["tpb"]

# Recebe um termo e um provedor, e devolve o link desse provedor
def get_link(provedor, termo):
    termo_mais = quote_plus(termo)
    termo_porcentagem = quote(termo, safe="")

    for i in provedores:

        if i[0] == provedor:
            devolver = i[1].replace("REPLACEMAIS", termo_mais)
            devolver = devolver.replace("REPLACEPORCENTAGEM", termo_porcentagem)

            return devolver

    return "erro!"


# Recebe os torrents do Pirate Bay e devolve tuplas [hash, magnet], com mais seeders primeiro
# Só aceita quem tem selo VIP ou Trusted, porque os outros não são verificados
def get_magnets(torrents):
    torrents = [t for t in torrents if t["id"] != "0" and t["status"] in ("vip", "trusted")]
    torrents.sort(key=lambda t: int(t["seeders"]), reverse=True)
    return [[t["info_hash"], "magnet:?xt=urn:btih:" + t["info_hash"] + "&dn=" + quote(t["name"], safe="")] for t in torrents]


# Recebe um termo e uma lista de provedores, e devolve uma tupla
# [magnet, magnet, rating]
# * significa top n - provável melhor saúde
# # significa bottom n - provável pior saúde
def get_list_of_torrents(provedores, termo):
    lista_magnets_main = []
    lista_magnets_second = []
    vistos = set()

    for prov in provedores:
        try:
            contador = 0

            link = get_link(prov, termo)

            req = Request(link, headers={'User-Agent': 'Sapo'})
            resposta = json.loads(urlopen(req, timeout=10).read())

            for hash_torrent, i in get_magnets(resposta):
                if hash_torrent not in vistos:
                    vistos.add(hash_torrent)
                    if contador <= 4:
                        lista_magnets_main.append([i, i, "M"])
                        contador = contador + 1
                    else:
                        lista_magnets_second.append([i, i, "S"])
        except Exception as erro:
            print("Erro no provedor " + prov + ": " + str(erro))

    return lista_magnets_main + lista_magnets_second


# Recebe uma tupla [magnet, magnet, rating] e devolve uma tupla [nome, magnet, rating]
# É uma função de enbelezamento, removendo deixando o nome da tupla amigável
def get_torrent_metadata(lista_magnets):
    lista_metadata = []
    for j in lista_magnets:
        try:
            name = j[0]
            name = name.split('dn=')[1]
            name = name.split('&')[0]

            name = name.replace("Bitsearch.to", "")
            name = name.replace("%5D", "")
            name = name.replace("%5B", "")

            name = unquote_plus(name)
            name = name.replace(".", " ")

            lista_metadata.append([name, j[1], j[2]])

        except:
            lista_metadata.append([j[0], j[1], j[2]])

    return lista_metadata

# Obtém o tamanho da linha para desenhar
def get_size_linha(handlers):
    a = 0
    for i in handlers:
        if a < len(i[0]):
            a = len(i[0])
    return a + 15 # uma aposta generosa de caracteres não contados pelo len() por alguma razão


# Imprime uma linha de pontos do tamanho necessário
def print_linha(size_linha):
    to_print = "+"
    for i in range(size_linha - 2):
        to_print = to_print + "-"
    to_print = to_print + "+"
    print(to_print)


# Imprime uma linha com nome e número do tamanho necessário
def print_linha_nome(nome, num, size_linha):
    offset = size_linha - len(nome) - 7
    offset_num = len(str(num))
    for i in range(offset - offset_num):
        nome = nome + " "
    print("| " + str(num) + " | " + nome + " |")

def listar_torrents(buscar):
    torrents = get_list_of_torrents(lista_provedores, buscar.strip())
    handlers = get_torrent_metadata(torrents)

    counter = 0

    size_linha = get_size_linha(handlers)

    return handlers


    #print_linha(size_linha)
    #for i in range(len(handlers)):
        #current_torrent = handlers[i]

        #current_nome = current_torrent[0]
        #current_magnet = current_torrent[1]
        #current_grade = current_torrent[2]

        #print_linha_nome(current_nome, i, size_linha)
        #print_linha(size_linha)

    #entrada = int(input("Qual valor deseja buscar? "))
    #magnet_ok = handlers[entrada][1]
    #os.startfile(magnet_ok)
